#!/usr/bin/env python3
"""
Baseline Reinforcement Learning Agent for Trading
Clean implementation using PPO algorithm without sentiment analysis
"""

import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, optimizers, Model
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
import json
import warnings
warnings.filterwarnings('ignore')

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from utils.logger import get_logger

@dataclass
class BaselineRLConfig:
    """Configuration for Baseline RL Agent"""
    # RL parameters
    state_dim: int = 25  # Market features only
    action_dim: int = 5  # Strong Buy, Buy, Hold, Sell, Strong Sell
    learning_rate: float = 0.0003
    gamma: float = 0.99
    epsilon: float = 0.1
    epsilon_decay: float = 0.995
    epsilon_min: float = 0.01
    memory_size: int = 10000
    batch_size: int = 64
    clip_ratio: float = 0.2
    
    # Model architecture
    hidden_layers: List[int] = None
    dropout_rate: float = 0.3
    
    def __post_init__(self):
        if self.hidden_layers is None:
            self.hidden_layers = [256, 128, 64]

class BaselineRLAgent:
    """Clean RL Agent using PPO algorithm for trading decisions"""
    
    def __init__(self, config: BaselineRLConfig = None):
        self.config = config or BaselineRLConfig()
        self.logger = get_logger(f"{__name__}.baseline_rl")
        
        # Build actor-critic network
        self.actor_critic = self._build_actor_critic_network()
        self.optimizer = optimizers.Adam(learning_rate=self.config.learning_rate)
        
        # Experience replay buffer
        self.memory = []
        
        # Training metrics
        self.training_history = {
            'rewards': [],
            'losses': [],
            'accuracy': []
        }
        
        self.action_mapping = {
            0: 'strong_buy',
            1: 'buy', 
            2: 'hold',
            3: 'sell',
            4: 'strong_sell'
        }
        
        self.logger.info("Baseline RL Agent initialized")
    
    def _build_actor_critic_network(self) -> Model:
        """Build actor-critic network for trading decisions"""
        
        # Market data input (technical indicators, price data, etc.)
        market_input = layers.Input(shape=(self.config.state_dim,), name='market_features')
        
        # Process market features
        x = market_input
        for i, units in enumerate(self.config.hidden_layers):
            x = layers.Dense(units, activation='relu', name=f'dense_{i+1}')(x)
            if i < len(self.config.hidden_layers) - 1:  # Don't add dropout to last hidden layer
                x = layers.Dropout(self.config.dropout_rate)(x)
        
        # Actor head (policy)
        policy_logits = layers.Dense(self.config.action_dim, activation='linear', name='policy')(x)
        policy_probs = layers.Softmax(name='policy_probs')(policy_logits)
        
        # Critic head (value estimation)
        value = layers.Dense(1, activation='linear', name='value')(x)
        
        model = Model(
            inputs=[market_input],
            outputs=[policy_probs, value],
            name='BaselineActorCritic'
        )
        
        return model
    
    def prepare_state(self, market_data: Dict, technical_indicators: Dict) -> np.ndarray:
        """Prepare state vector from market data and technical indicators"""
        
        # Extract market features
        market_features = self._extract_market_features(market_data, technical_indicators)
        
        return market_features
    
    def _extract_market_features(self, market_data: Dict, technical_indicators: Dict) -> np.ndarray:
        """Extract market-based features for RL state"""
        features = []
        
        # Price features
        current_price = market_data.get('current_price', 0)
        features.extend([
            current_price / 100 if current_price > 0 else 0,  # Normalized price
            market_data.get('volume', 0) / 1e6,  # Normalized volume (millions)
            market_data.get('market_cap', 0) / 1e9,  # Normalized market cap (billions)
            market_data.get('pe_ratio', 0) / 100,  # Normalized P/E ratio
            market_data.get('dividend_yield', 0),
        ])
        
        # Technical indicators
        features.extend([
            technical_indicators.get('rsi', 50) / 100,  # Normalize RSI to 0-1
            technical_indicators.get('macd', 0) / 10,  # Normalize MACD
            technical_indicators.get('macd_signal', 0) / 10,  # Normalize MACD signal
            technical_indicators.get('bb_upper', current_price) / current_price if current_price > 0 else 1,
            technical_indicators.get('bb_lower', current_price) / current_price if current_price > 0 else 1,
            technical_indicators.get('sma_20', current_price) / current_price if current_price > 0 else 1,
            technical_indicators.get('sma_50', current_price) / current_price if current_price > 0 else 1,
            technical_indicators.get('ema_12', current_price) / current_price if current_price > 0 else 1,
            technical_indicators.get('ema_26', current_price) / current_price if current_price > 0 else 1,
            technical_indicators.get('volume_sma', 1) / 1e6,  # Normalized volume SMA
        ])
        
        # Market indicators
        features.extend([
            market_data.get('volatility', 0.2),  # Already normalized (0-1 range typically)
            market_data.get('beta', 1.0),
            market_data.get('returns_1d', 0),
            market_data.get('returns_5d', 0),
            market_data.get('returns_20d', 0),
        ])
        
        # Additional technical features
        features.extend([
            technical_indicators.get('stoch_k', 50) / 100,  # Stochastic %K
            technical_indicators.get('stoch_d', 50) / 100,  # Stochastic %D
            technical_indicators.get('williams_r', -50) / 100,  # Williams %R
            technical_indicators.get('momentum', 0) / 10,  # Price momentum
            technical_indicators.get('rate_of_change', 0) / 10,  # Rate of change
        ])
        
        # Ensure we have exactly the right number of features
        while len(features) < self.config.state_dim:
            features.append(0.0)
        
        # Clip to exactly state_dim features
        features = features[:self.config.state_dim]
        
        return np.array(features, dtype=np.float32)
    
    def get_action(self, market_data: Dict, technical_indicators: Dict, training: bool = True) -> Tuple[int, float, float, Dict]:
        """Get trading action from RL agent"""
        
        # Prepare state
        market_features = self.prepare_state(market_data, technical_indicators)
        
        # Expand dimensions for batch processing
        market_features_batch = np.expand_dims(market_features, axis=0)
        
        # Get model predictions
        policy_probs, value = self.actor_critic([market_features_batch], training=False)
        
        policy_probs = policy_probs.numpy()[0]
        value = value.numpy()[0, 0]

        # NaN/Inf check for policy_probs
        if np.any(np.isnan(policy_probs)) or np.any(np.isinf(policy_probs)):
            self.logger.error("RL agent produced NaN or Inf probabilities, returning uniform distribution.")
            policy_probs = np.ones(self.config.action_dim) / self.config.action_dim
            confidence = 1.0 / self.config.action_dim
        else:
            confidence = np.max(policy_probs)

        # NaN/Inf check for value
        if np.isnan(value) or np.isinf(value):
            self.logger.error("RL agent produced NaN or Inf value estimate, setting value to 0.0.")
            value = 0.0
        
        # Sample action with robust error handling
        try:
            if training and np.random.random() < self.config.epsilon:
                action = np.random.choice(self.config.action_dim)
            else:
                action = np.random.choice(self.config.action_dim, p=policy_probs)
        except Exception as e:
            self.logger.error(f"Error sampling action with policy_probs: {policy_probs}, error: {str(e)}. Returning default action 'hold'.")
            action = 2  # Default to 'hold'
            confidence = 1.0 / self.config.action_dim
            policy_probs = np.ones(self.config.action_dim) / self.config.action_dim
        
        action_info = {
            'action_name': self.action_mapping[action],
            'all_probabilities': {
                self.action_mapping[i]: float(prob) 
                for i, prob in enumerate(policy_probs)
            },
            'value_prediction': float(value),
            'market_features': market_features.tolist()
        }
        
        return action, confidence, value, action_info
    
    def store_transition(self, market_features: np.ndarray, action: int, reward: float, 
                        next_market_features: np.ndarray, done: bool, action_prob: float):
        """Store transition in memory for training"""
        self.memory.append({
            'market_features': market_features,
            'action': action,
            'reward': reward,
            'next_market_features': next_market_features,
            'done': done,
            'action_prob': action_prob,
            'timestamp': pd.Timestamp.now()
        })
        
        # Keep memory size manageable
        if len(self.memory) > self.config.memory_size:
            self.memory.pop(0)
    
    def update_model(self) -> Dict[str, float]:
        """Update the model using stored experiences (PPO algorithm)"""
        if len(self.memory) < self.config.batch_size:
            return {'loss': 0.0, 'policy_loss': 0.0, 'value_loss': 0.0}
        
        # Sample batch
        batch_indices = np.random.choice(len(self.memory), self.config.batch_size, replace=False)
        batch_data = [self.memory[i] for i in batch_indices]
        
        # Prepare batch tensors
        market_features = np.array([d['market_features'] for d in batch_data])
        actions = np.array([d['action'] for d in batch_data])
        rewards = np.array([d['reward'] for d in batch_data])
        next_market_features = np.array([d['next_market_features'] for d in batch_data])
        dones = np.array([d['done'] for d in batch_data])
        old_action_probs = np.array([d['action_prob'] for d in batch_data])
        
        # Calculate advantages and returns
        _, values, = self.actor_critic([market_features])
        _, next_values = self.actor_critic([next_market_features])
        
        values = values.numpy().flatten()
        next_values = next_values.numpy().flatten()
        
        # Calculate returns and advantages
        returns = rewards + self.config.gamma * next_values * (1 - dones)
        advantages = returns - values
        
        # Update model
        with tf.GradientTape() as tape:
            policy_probs, pred_values = self.actor_critic([market_features], training=True)
            
            # Policy loss (PPO)
            action_probs = tf.gather(policy_probs, actions, batch_dims=1)
            ratio = action_probs / (old_action_probs + 1e-8)
            surr1 = ratio * advantages
            surr2 = tf.clip_by_value(ratio, 1 - self.config.clip_ratio, 1 + self.config.clip_ratio) * advantages
            policy_loss = -tf.reduce_mean(tf.minimum(surr1, surr2))
            
            # Value loss
            value_loss = tf.reduce_mean(tf.square(returns - tf.squeeze(pred_values)))
            
            # Total loss
            total_loss = policy_loss + 0.5 * value_loss
        
        # Apply gradients
        gradients = tape.gradient(total_loss, self.actor_critic.trainable_variables)
        self.optimizer.apply_gradients(zip(gradients, self.actor_critic.trainable_variables))
        
        # Decay epsilon
        if self.config.epsilon > self.config.epsilon_min:
            self.config.epsilon *= self.config.epsilon_decay
        
        # Store training metrics
        loss_dict = {
            'total_loss': float(total_loss.numpy()),
            'policy_loss': float(policy_loss.numpy()),
            'value_loss': float(value_loss.numpy())
        }
        
        self.training_history['losses'].append(loss_dict)
        
        return loss_dict
    
    def save_model(self, filepath: str):
        """Save the trained model"""
        self.actor_critic.save_weights(filepath)
        self.logger.info(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """Load a trained model"""
        try:
            self.actor_critic.load_weights(filepath)
            self.logger.info(f"Model loaded from {filepath}")
        except Exception as e:
            self.logger.warning(f"Could not load model from {filepath}: {str(e)}")
    
    async def analyze(self, ticker: str, market_data: Dict, technical_indicators: Dict) -> Dict:
        """Analyze market data and provide trading recommendation"""
        
        try:
            # Get action and confidence
            action, confidence, value, action_info = self.get_action(
                market_data, technical_indicators, training=False
            )
            
            # Create analysis result
            analysis = {
                'ticker': ticker,
                'timestamp': pd.Timestamp.now().isoformat(),
                'recommendation': action_info['action_name'],
                'confidence': float(confidence),
                'value_prediction': float(value),
                'action_probabilities': action_info['all_probabilities'],
                'reasoning': self._generate_reasoning(action_info, market_data, technical_indicators),
                'risk_level': self._assess_risk_level(action_info, market_data, technical_indicators),
                'model_type': 'Baseline RL (PPO)',
                'features_used': len(action_info['market_features'])
            }
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Error in RL analysis for {ticker}: {str(e)}")
            return {
                'ticker': ticker,
                'error': str(e),
                'recommendation': 'hold',
                'confidence': 0.5,
                'model_type': 'Baseline RL (PPO)'
            }
    
    def _generate_reasoning(self, action_info: Dict, market_data: Dict, technical_indicators: Dict) -> List[str]:
        """Generate reasoning for the trading decision"""
        reasoning = []
        
        action_name = action_info['action_name']
        probabilities = action_info['all_probabilities']
        
        # Action-specific reasoning
        if action_name in ['strong_buy', 'buy']:
            reasoning.append(f"Model suggests {action_name.replace('_', ' ')} with {probabilities[action_name]:.1%} probability")
            if technical_indicators.get('rsi', 50) < 30:
                reasoning.append("RSI indicates oversold conditions")
            if technical_indicators.get('macd', 0) > technical_indicators.get('macd_signal', 0):
                reasoning.append("MACD shows bullish momentum")
                
        elif action_name in ['strong_sell', 'sell']:
            reasoning.append(f"Model suggests {action_name.replace('_', ' ')} with {probabilities[action_name]:.1%} probability")
            if technical_indicators.get('rsi', 50) > 70:
                reasoning.append("RSI indicates overbought conditions")
            if technical_indicators.get('macd', 0) < technical_indicators.get('macd_signal', 0):
                reasoning.append("MACD shows bearish momentum")
                
        else:  # hold
            reasoning.append(f"Model suggests holding with {probabilities[action_name]:.1%} probability")
            reasoning.append("Market conditions suggest maintaining current position")
        
        # Add technical analysis insights
        current_price = market_data.get('current_price', 0)
        sma_20 = technical_indicators.get('sma_20', current_price)
        sma_50 = technical_indicators.get('sma_50', current_price)
        
        if current_price > sma_20 > sma_50:
            reasoning.append("Price is above short and long-term moving averages (bullish)")
        elif current_price < sma_20 < sma_50:
            reasoning.append("Price is below short and long-term moving averages (bearish)")
        
        return reasoning
    
    def _assess_risk_level(self, action_info: Dict, market_data: Dict, technical_indicators: Dict) -> str:
        """Assess risk level of the recommendation"""
        confidence = max(action_info['all_probabilities'].values())
        volatility = market_data.get('volatility', 0.2)
        action_name = action_info['action_name']
        
        # Base risk on action type and confidence
        if action_name in ['strong_buy', 'strong_sell']:
            if confidence > 0.8 and volatility < 0.3:
                return 'medium'
            else:
                return 'high'
        elif action_name in ['buy', 'sell']:
            if confidence > 0.7:
                return 'medium'
            else:
                return 'high'
        else:  # hold
            return 'low'
    
    def get_model_summary(self) -> Dict:
        """Get model architecture summary"""
        return {
            'model_type': 'Baseline RL Agent (PPO)',
            'total_parameters': self.actor_critic.count_params(),
            'architecture': 'Actor-Critic',
            'state_dimension': self.config.state_dim,
            'action_space': self.config.action_dim,
            'hidden_layers': self.config.hidden_layers,
            'algorithm': 'Proximal Policy Optimization (PPO)',
            'features': 'Technical indicators and market data only'
        }

def initialize_baseline_rl_agent(config: Optional[BaselineRLConfig] = None) -> BaselineRLAgent:
    """Initialize baseline RL agent"""
    if config is None:
        config = BaselineRLConfig()
    
    return BaselineRLAgent(config) 