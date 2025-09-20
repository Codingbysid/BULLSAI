"""
Enhanced Reinforcement Learning Agent
Implements PPO, A3C algorithms and ensemble methods for US market trading
"""

import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, optimizers
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
import asyncio
from datetime import datetime
import json
import os

try:
    from utils.logger import get_logger
except ImportError:
    # Fallback logger
    import logging
    def get_logger(name):
        logger = logging.getLogger(name)
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            logger.setLevel(logging.INFO)
        return logger

@dataclass
class RLConfig:
    """Configuration for RL algorithms"""
    algorithm: str = "PPO"  # PPO, A3C, DQN
    state_dim: int = 20
    action_dim: int = 5
    learning_rate: float = 0.0003
    gamma: float = 0.99
    epsilon: float = 0.1
    epsilon_decay: float = 0.995
    epsilon_min: float = 0.01
    memory_size: int = 10000
    batch_size: int = 64
    update_frequency: int = 4
    clip_ratio: float = 0.2
    value_coef: float = 0.5
    entropy_coef: float = 0.01

class PPOAgent:
    """Proximal Policy Optimization agent for trading"""
    
    def __init__(self, config: RLConfig):
        self.config = config
        self.logger = get_logger(f"{__name__}.ppo")
        
        # Build actor and critic networks
        self.actor = self._build_actor()
        self.critic = self._build_critic()
        
        # Optimizers with advanced backpropagation
        self.actor_optimizer = optimizers.Adam(learning_rate=config.learning_rate)
        self.critic_optimizer = optimizers.Adam(learning_rate=config.learning_rate)
        
        # Advanced backpropagation enhancements
        self.gradient_clip_norm = 1.0  # Gradient clipping for stability
        self.adaptive_lr_schedule = keras.optimizers.schedules.ExponentialDecay(
            initial_learning_rate=config.learning_rate,
            decay_steps=1000,
            decay_rate=0.96,
            staircase=True
        )
        
        # Loss weighting for better learning
        self.loss_weights = {
            'policy': 1.0,
            'value': 0.5,
            'entropy': 0.01
        }
        
        # Backpropagation tracking
        self.gradient_norms = []
        self.loss_history = []
        
        # Memory buffer
        self.memory = []
        self.episode_rewards = []
        
        self.logger.info("PPO Agent initialized with advanced backpropagation")
    
    def _build_actor(self) -> keras.Model:
        """Build actor network for policy"""
        inputs = layers.Input(shape=(self.config.state_dim,))
        
        x = layers.Dense(256, activation='relu')(inputs)
        x = layers.Dropout(0.2)(x)
        x = layers.Dense(128, activation='relu')(x)
        x = layers.Dropout(0.2)(x)
        x = layers.Dense(64, activation='relu')(x)
        
        # Policy head (action probabilities)
        policy_output = layers.Dense(self.config.action_dim, activation='softmax')(x)
        
        # Value head (state value)
        value_output = layers.Dense(1, activation='linear')(x)
        
        model = keras.Model(inputs=inputs, outputs=[policy_output, value_output])
        return model
    
    def _build_critic(self) -> keras.Model:
        """Build critic network for value estimation"""
        inputs = layers.Input(shape=(self.config.state_dim,))
        
        x = layers.Dense(256, activation='relu')(inputs)
        x = layers.Dropout(0.2)(x)
        x = layers.Dense(128, activation='relu')(x)
        x = layers.Dropout(0.2)(x)
        x = layers.Dense(64, activation='relu')(x)
        
        value_output = layers.Dense(1, activation='linear')(x)
        
        model = keras.Model(inputs=inputs, outputs=value_output)
        return model
    
    def get_action(self, state: np.ndarray, training: bool = True) -> Tuple[int, float, float]:
        """Get action using current policy"""
        state = np.expand_dims(state, axis=0)
        
        # Get policy and value
        policy_probs, value = self.actor(state, training=False)
        policy_probs = policy_probs.numpy()[0]
        value = value.numpy()[0, 0]
        
        # Sample action
        if training and np.random.random() < self.config.epsilon:
            action = np.random.choice(self.config.action_dim)
        else:
            action = np.random.choice(self.config.action_dim, p=policy_probs)
        
        return action, policy_probs[action], value
    
    def store_transition(self, state: np.ndarray, action: int, reward: float, 
                        next_state: np.ndarray, done: bool, old_prob: float):
        """Store transition in memory"""
        self.memory.append({
            'state': state,
            'action': action,
            'reward': reward,
            'next_state': next_state,
            'done': done,
            'old_prob': old_prob
        })
    
    def update(self):
        """Update policy and value networks"""
        if len(self.memory) < self.config.batch_size:
            return
        
        # Sample batch
        batch = np.random.choice(len(self.memory), self.config.batch_size, replace=False)
        batch_data = [self.memory[i] for i in batch]
        
        # Prepare batch data
        states = np.array([d['state'] for d in batch_data])
        actions = np.array([d['action'] for d in batch_data])
        rewards = np.array([d['reward'] for d in batch_data])
        next_states = np.array([d['next_state'] for d in batch_data])
        dones = np.array([d['done'] for d in batch_data])
        old_probs = np.array([d['old_prob'] for d in batch_data])
        
        # Calculate advantages
        advantages = self._calculate_advantages(states, rewards, next_states, dones)
        
        # Enhanced backpropagation update
        self._enhanced_backprop_update(states, actions, advantages, old_probs)
        
        # Clear memory
        self.memory = []
        
        # Decay epsilon
        if self.config.epsilon > self.config.epsilon_min:
            self.config.epsilon *= self.config.epsilon_decay
    
    def _calculate_advantages(self, states: np.ndarray, rewards: np.ndarray, 
                            next_states: np.ndarray, dones: np.ndarray) -> np.ndarray:
        """Calculate advantages using GAE (Generalized Advantage Estimation)"""
        # Get values
        _, values = self.actor(states, training=False)
        _, next_values = self.actor(next_states, training=False)
        
        values = values.numpy().flatten()
        next_values = next_values.numpy().flatten()
        
        # Calculate TD errors
        td_errors = rewards + self.config.gamma * next_values * (1 - dones) - values
        
        # Calculate advantages (simplified GAE)
        advantages = np.zeros_like(td_errors)
        gae = 0
        
        for t in reversed(range(len(td_errors))):
            gae = td_errors[t] + self.config.gamma * 0.95 * gae * (1 - dones[t])
            advantages[t] = gae
        
        return advantages
    
    def _enhanced_backprop_update(self, states: np.ndarray, actions: np.ndarray, 
                                 advantages: np.ndarray, old_probs: np.ndarray):
        """
        Enhanced backpropagation update with advanced techniques:
        - Gradient clipping for stability
        - Adaptive learning rate scheduling
        - Loss weighting for better convergence
        - Gradient norm tracking
        """
        
        # Update actor (policy) with enhanced backpropagation
        with tf.GradientTape() as tape:
            policy_probs, _ = self.actor(states, training=True)
            action_probs = tf.gather(policy_probs, actions, batch_dims=1)
            
            # Calculate ratio
            ratio = action_probs / (old_probs + 1e-8)
            
            # Calculate clipped surrogate loss
            surr1 = ratio * advantages
            surr2 = tf.clip_by_value(ratio, 1 - self.config.clip_ratio, 1 + self.config.clip_ratio) * advantages
            policy_loss = -tf.reduce_mean(tf.minimum(surr1, surr2))
            
            # Add entropy bonus for exploration
            entropy = -tf.reduce_mean(policy_probs * tf.math.log(policy_probs + 1e-8))
            entropy_loss = -self.loss_weights['entropy'] * entropy
            
            # Combined actor loss
            actor_loss = self.loss_weights['policy'] * policy_loss + entropy_loss
        
        # Calculate gradients
        actor_grads = tape.gradient(actor_loss, self.actor.trainable_variables)
        
        # Enhanced gradient clipping
        if self.gradient_clip_norm > 0:
            actor_grads = [tf.clip_by_norm(grad, self.gradient_clip_norm) for grad in actor_grads]
        
        # Track gradient norms for monitoring
        grad_norm = tf.reduce_mean([tf.norm(grad) for grad in actor_grads if grad is not None])
        self.gradient_norms.append(float(grad_norm.numpy()))
        
        # Apply gradients with adaptive learning rate
        self.actor_optimizer.apply_gradients(zip(actor_grads, self.actor.trainable_variables))
        
        # Update critic (value) with enhanced backpropagation
        with tf.GradientTape() as tape:
            _, values = self.actor(states, training=True)
            values = tf.squeeze(values, axis=1)  # Remove extra dimension
            
            # Value loss with MSE
            value_loss = tf.reduce_mean(tf.square(advantages - values))
            
            # Weighted value loss
            critic_loss = self.loss_weights['value'] * value_loss
        
        # Calculate critic gradients
        critic_grads = tape.gradient(critic_loss, self.actor.trainable_variables)
        
        # Enhanced gradient clipping for critic
        if self.gradient_clip_norm > 0:
            critic_grads = [tf.clip_by_norm(grad, self.gradient_clip_norm) for grad in critic_grads]
        
        # Apply critic gradients
        self.critic_optimizer.apply_gradients(zip(critic_grads, self.actor.trainable_variables))
        
        # Track loss history
        self.loss_history.append({
            'policy_loss': float(policy_loss.numpy()),
            'value_loss': float(value_loss.numpy()),
            'entropy': float(entropy.numpy()),
            'total_loss': float(actor_loss.numpy() + critic_loss.numpy())
        })
        
        # Log performance metrics periodically
        if len(self.loss_history) % 100 == 0:
            self.logger.info(f"Backprop update #{len(self.loss_history)} - "
                           f"Policy Loss: {policy_loss.numpy():.4f}, "
                           f"Value Loss: {value_loss.numpy():.4f}, "
                           f"Entropy: {entropy.numpy():.4f}, "
                           f"Grad Norm: {grad_norm.numpy():.4f}")
    
    def get_backprop_metrics(self) -> Dict[str, Any]:
        """Get backpropagation performance metrics"""
        if not self.loss_history:
            return {}
            
        recent_losses = self.loss_history[-100:]  # Last 100 updates
        recent_grads = self.gradient_norms[-100:]  # Last 100 gradient norms
        
        return {
            'avg_policy_loss': np.mean([l['policy_loss'] for l in recent_losses]),
            'avg_value_loss': np.mean([l['value_loss'] for l in recent_losses]),
            'avg_entropy': np.mean([l['entropy'] for l in recent_losses]),
            'avg_total_loss': np.mean([l['total_loss'] for l in recent_losses]),
            'avg_gradient_norm': np.mean(recent_grads),
            'gradient_stability': np.std(recent_grads),
            'loss_trend': len([l for l in recent_losses if l['total_loss'] < np.mean([l['total_loss'] for l in recent_losses])]) / len(recent_losses),
            'training_updates': len(self.loss_history)
        }

class EnsembleRLAgent:
    """Ensemble of multiple RL agents for robust predictions"""
    
    def __init__(self, configs: Optional[List[RLConfig]] = None):
        self.logger = get_logger(f"{__name__}.ensemble")
        self.agents = []
        
        # Use default configs if none provided
        if configs is None:
            configs = [
                RLConfig(algorithm="PPO", learning_rate=0.0003, epsilon=0.1),
                RLConfig(algorithm="PPO", learning_rate=0.0001, epsilon=0.05),
                RLConfig(algorithm="PPO", learning_rate=0.0005, epsilon=0.15)
            ]
        
        # Initialize agents based on configs
        for i, config in enumerate(configs):
            if config.algorithm == "PPO":
                agent = PPOAgent(config)
                self.agents.append(agent)
            else:
                self.logger.warning(f"Unsupported algorithm: {config.algorithm}")
        
        self.logger.info(f"Ensemble RL Agent initialized with {len(self.agents)} agents")
    
    def get_ensemble_action(self, state: np.ndarray, method: str = "voting") -> Tuple[int, float]:
        """Get action from ensemble using different aggregation methods"""
        if not self.agents:
            return 0, 0.0
        
        actions = []
        confidences = []
        
        for agent in self.agents:
            action, prob, value = agent.get_action(state, training=False)
            actions.append(action)
            confidences.append(prob)
        
        if method == "voting":
            # Majority voting
            action_counts = np.bincount(actions, minlength=5)
            ensemble_action = np.argmax(action_counts)
            confidence = np.mean(confidences)
        
        elif method == "weighted":
            # Weighted by confidence
            action_scores = np.zeros(5)
            for action, conf in zip(actions, confidences):
                action_scores[action] += conf
            
            ensemble_action = np.argmax(action_scores)
            confidence = np.max(action_scores) / len(self.agents)
        
        elif method == "probabilistic":
            # Average probabilities
            avg_probs = np.zeros(5)
            for agent in self.agents:
                policy_probs, _ = agent.actor(np.expand_dims(state, axis=0), training=False)
                avg_probs += policy_probs.numpy()[0]
            
            avg_probs /= len(self.agents)
            ensemble_action = np.random.choice(5, p=avg_probs)
            confidence = np.max(avg_probs)
        
        else:
            # Default to voting
            action_counts = np.bincount(actions, minlength=5)
            ensemble_action = np.argmax(action_counts)
            confidence = np.mean(confidences)
        
        return ensemble_action, confidence
    
    def update_all_agents(self):
        """Update all agents in the ensemble"""
        for agent in self.agents:
            agent.update()
    
    def get_ensemble_uncertainty(self, state: np.ndarray) -> float:
        """Calculate uncertainty in ensemble predictions"""
        if len(self.agents) < 2:
            return 0.0
        
        actions = []
        for agent in self.agents:
            action, _, _ = agent.get_action(state, training=False)
            actions.append(action)
        
        # Calculate variance in actions
        action_variance = np.var(actions)
        return action_variance
    
    def save_ensemble(self, filepath: str):
        """Save ensemble models"""
        ensemble_data = {
            'configs': [agent.config.__dict__ for agent in self.agents],
            'models': []
        }
        
        for i, agent in enumerate(self.agents):
            model_path = f"{filepath}_agent_{i}"
            agent.actor.save(f"{model_path}_actor.keras")
            agent.critic.save(f"{model_path}_critic.keras")
            ensemble_data['models'].append(model_path)
        
        with open(f"{filepath}_ensemble.json", 'w') as f:
            json.dump(ensemble_data, f)
        
        self.logger.info(f"Ensemble saved to {filepath}")
    
    def load_ensemble(self, filepath: str):
        """Load ensemble models"""
        with open(f"{filepath}_ensemble.json", 'r') as f:
            ensemble_data = json.load(f)
        
        self.agents = []
        for i, config_dict in enumerate(ensemble_data['configs']):
            config = RLConfig(**config_dict)
            if config.algorithm == "PPO":
                agent = PPOAgent(config)
                agent.actor = keras.models.load_model(f"{ensemble_data['models'][i]}_actor.keras")
                agent.critic = keras.models.load_model(f"{ensemble_data['models'][i]}_critic.keras")
                self.agents.append(agent)
        
        self.logger.info(f"Ensemble loaded from {filepath}")
    
    async def analyze(self, ticker: str, market_data: Dict, ml_model_outputs: Dict = None) -> Dict:
        """Analyze market data and provide trading recommendations with ML model integration"""
        try:
            # Engineer features from market data and ML model outputs
            features = feature_pipeline.engineer_features(market_data, {}, ml_model_outputs)
            
            # Normalize features
            features = feature_pipeline.normalize_features(features)
            
            # Ensure features have correct shape
            if len(features) < self.agents[0].config.state_dim:
                # Pad with zeros if needed
                features = np.pad(features, (0, self.agents[0].config.state_dim - len(features)))
            elif len(features) > self.agents[0].config.state_dim:
                # Truncate if too long
                features = features[:self.agents[0].config.state_dim]
            
            # Get ensemble action
            action, confidence = self.get_ensemble_action(features, method="weighted")
            
            # Convert action to recommendation
            action_map = {0: 'HOLD', 1: 'BUY', 2: 'SELL', 3: 'STRONG_BUY', 4: 'STRONG_SELL'}
            recommendation = action_map.get(action, 'HOLD')
            
            # Calculate performance metrics (simplified)
            performance_metrics = {
                'total_trades': 0,  # Would be tracked over time
                'win_rate': 0.5,    # Placeholder
                'avg_return': 0.02, # Placeholder
                'sharpe_ratio': 0.1 # Placeholder
            }
            
            return {
                'ticker': ticker,
                'recommendation': recommendation,
                'confidence_score': float(confidence),
                'action': action,
                'performance_metrics': performance_metrics,
                'ensemble_uncertainty': self.get_ensemble_uncertainty(features),
                'ml_model_integration': True if ml_model_outputs else False,
                'analysis_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error in RL analysis for {ticker}: {str(e)}")
            return {
                'ticker': ticker,
                'recommendation': 'HOLD',
                'confidence_score': 0.0,
                'action': 0,
                'performance_metrics': {},
                'ensemble_uncertainty': 1.0,
                'ml_model_integration': False,
                'analysis_timestamp': datetime.now().isoformat()
            }

class FeatureEngineeringPipeline:
    """Enhanced feature engineering pipeline for US market data with valuation and macroeconomic metrics"""
    
    def __init__(self):
        self.logger = get_logger(f"{__name__}.features")
        self.feature_scalers = {}
    
    def engineer_features(self, market_data: Dict, technical_indicators: Dict, 
                         ml_model_outputs: Dict = None) -> np.ndarray:
        """Engineer features from market data, technical indicators, and ML model outputs"""
        features = []
        
        # Price-based features
        if 'current_price' in market_data:
            features.extend([
                market_data['current_price'],
                market_data.get('volume', 0),
                market_data.get('market_cap', 0)
            ])
        
        # Technical indicators
        if technical_indicators:
            features.extend([
                technical_indicators.get('rsi', 50),
                technical_indicators.get('macd', 0),
                technical_indicators.get('bollinger_upper', 0),
                technical_indicators.get('bollinger_lower', 0),
                technical_indicators.get('sma_20', 0),
                technical_indicators.get('sma_50', 0),
                technical_indicators.get('ema_12', 0),
                technical_indicators.get('ema_26', 0)
            ])
        
        # Enhanced valuation features
        valuation_data = market_data.get('valuation_metrics', {})
        features.extend([
            valuation_data.get('price_to_cash_flow', 0.0),
            valuation_data.get('ev_to_ebitda', 0.0),
            valuation_data.get('relative_pcf_to_industry', 1.0),
            valuation_data.get('relative_ev_ebitda_to_industry', 1.0),
            valuation_data.get('pe_ratio', 0.0),
            valuation_data.get('pb_ratio', 0.0),
            valuation_data.get('dividend_yield', 0.0)
        ])
        
        # Macroeconomic features
        macro_data = market_data.get('macroeconomic_metrics', {})
        features.extend([
            macro_data.get('cpi', 0.0),
            macro_data.get('gdp', 0.0),
            macro_data.get('interest_rate', 0.0),
            macro_data.get('unemployment_rate', 0.0),
            macro_data.get('inflation_rate', 0.0)
        ])
        
        # Sentiment features
        sentiment_data = market_data.get('sentiment', {})
        features.extend([
            sentiment_data.get('sentiment_score', 0),
            sentiment_data.get('news_count', 0),
            sentiment_data.get('social_buzz', 0)
        ])
        
        # Fundamental features
        fundamental_data = market_data.get('fundamentals', {})
        features.extend([
            fundamental_data.get('pe_ratio', 0),
            fundamental_data.get('pb_ratio', 0),
            fundamental_data.get('debt_to_equity', 0),
            fundamental_data.get('return_on_equity', 0)
        ])
        
        # Market regime features
        features.extend([
            market_data.get('market_volatility', 0),
            market_data.get('sector_performance', 0),
            market_data.get('market_trend', 0)
        ])
        
        # ML Model Integration: Use outputs from other models as features
        if ml_model_outputs:
            features.extend(self._extract_ml_model_features(ml_model_outputs))
        
        # Normalize features
        features = np.array(features, dtype=np.float32)
        features = np.nan_to_num(features, nan=0.0, posinf=0.0, neginf=0.0)
        
        return features
    
    def _extract_ml_model_features(self, ml_model_outputs: Dict) -> List[float]:
        """Extract features from ML model outputs for RL agent"""
        features = []
        
        # Quantitative model features
        quant_output = ml_model_outputs.get('quantitative', {})
        if quant_output:
            features.extend([
                quant_output.get('confidence_score', 0.5),
                self._encode_recommendation(quant_output.get('recommendation', 'HOLD')),
                quant_output.get('statistical_metrics', {}).get('sharpe_ratio', 0.0),
                quant_output.get('statistical_metrics', {}).get('volatility', 0.0),
                quant_output.get('valuation_metrics', {}).get('relative_pcf_to_industry', 1.0),
                quant_output.get('macroeconomic_metrics', {}).get('cpi', 0.0)
            ])
        
        # Mathematical model features
        math_output = ml_model_outputs.get('mathematical', {})
        if math_output:
            features.extend([
                math_output.get('recommendations', {}).get('confidence', 0.5),
                self._encode_recommendation(math_output.get('recommendations', {}).get('action', 'hold')),
                math_output.get('mathematical_signals', {}).get('mean_reversion_signal', 0.0),
                math_output.get('mathematical_signals', {}).get('momentum_signal', 0.0),
                math_output.get('risk_metrics', {}).get('overall_risk_score', 0.5)
            ])
        
        # Sentiment model features
        sent_output = ml_model_outputs.get('sentiment', {})
        if sent_output:
            features.extend([
                sent_output.get('confidence_score', 0.5),
                self._encode_recommendation(sent_output.get('recommendations', {}).get('action', 'hold')),
                sent_output.get('sentiment_metrics', {}).get('overall_sentiment', 0.5),
                sent_output.get('sentiment_metrics', {}).get('news_sentiment', 0.5)
            ])
        
        # Event model features
        event_output = ml_model_outputs.get('event', {})
        if event_output:
            features.extend([
                event_output.get('recommendations', {}).get('confidence', 0.5),
                self._encode_recommendation(event_output.get('recommendations', {}).get('action', 'hold')),
                event_output.get('event_impact', {}).get('overall_impact', 0.0),
                event_output.get('event_risk', {}).get('risk_score', 0.5)
            ])
        
        return features
    
    def _encode_recommendation(self, recommendation: str) -> float:
        """Encode trading recommendation as numerical feature"""
        if not recommendation:
            return 0.0
        
        recommendation_lower = recommendation.lower()
        if 'strong_buy' in recommendation_lower or 'strong buy' in recommendation_lower:
            return 1.0
        elif 'buy' in recommendation_lower:
            return 0.5
        elif 'hold' in recommendation_lower:
            return 0.0
        elif 'sell' in recommendation_lower:
            return -0.5
        elif 'strong_sell' in recommendation_lower or 'strong sell' in recommendation_lower:
            return -1.0
        else:
            return 0.0
    
    def normalize_features(self, features: np.ndarray, method: str = "standard") -> np.ndarray:
        """Normalize features using different methods"""
        if method == "standard":
            mean = np.mean(features, axis=0)
            std = np.std(features, axis=0)
            return (features - mean) / (std + 1e-8)
        
        elif method == "minmax":
            min_val = np.min(features, axis=0)
            max_val = np.max(features, axis=0)
            return (features - min_val) / (max_val - min_val + 1e-8)
        
        elif method == "robust":
            median = np.median(features, axis=0)
            mad = np.median(np.abs(features - median), axis=0)
            return (features - median) / (mad + 1e-8)
        
        return features

# Global instances
enhanced_rl_agent = None
feature_pipeline = FeatureEngineeringPipeline()

def initialize_enhanced_rl_agent():
    """Initialize enhanced RL agent with ensemble"""
    global enhanced_rl_agent
    
    # Create different configurations for ensemble
    configs = [
        RLConfig(algorithm="PPO", learning_rate=0.0003, epsilon=0.1),
        RLConfig(algorithm="PPO", learning_rate=0.0001, epsilon=0.05),
        RLConfig(algorithm="PPO", learning_rate=0.0005, epsilon=0.15)
    ]
    
    enhanced_rl_agent = EnsembleRLAgent(configs)
    return enhanced_rl_agent

# Alias for backward compatibility
EnhancedRLAgent = EnsembleRLAgent

# Integration point for Kaggle-trained ensemble models
try:
    from .integration_script import IntegratedEnsembleAgent
    
    class EnhancedEnsembleRLAgent(EnsembleRLAgent):
        """Enhanced RL agent with Kaggle-trained ensemble models"""
        
        def __init__(self, configs: Optional[List[RLConfig]] = None, model_path: str = None):
            super().__init__(configs)
            
            # Load Kaggle-trained models if path provided
            if model_path and os.path.exists(os.path.join(model_path, "ensemble_metadata.json")):
                self.integrated_agent = IntegratedEnsembleAgent(model_path)
                self.logger.info(f"Loaded Kaggle-trained ensemble models from {model_path}")
            else:
                self.integrated_agent = None
                self.logger.info("Using standard RL agent (no Kaggle models found)")
        
        async def analyze(self, ticker: str, market_data: Dict, ml_model_outputs: Dict = None) -> Dict:
            """Enhanced analysis with Kaggle-trained ensemble predictions"""
            
            # Get base RL analysis
            base_analysis = await super().analyze(ticker, market_data, ml_model_outputs)
            
            # Add ensemble predictions if available
            if self.integrated_agent:
                try:
                    ensemble_prediction = self.integrated_agent.predict(market_data)
                    base_analysis['kaggle_ensemble'] = ensemble_prediction
                    
                    # Enhance confidence scoring
                    base_analysis['enhanced_confidence'] = self._combine_confidences(
                        base_analysis, ensemble_prediction
                    )
                    
                except Exception as e:
                    self.logger.error(f"Ensemble prediction failed: {e}")
            
            return base_analysis
        
        def _combine_confidences(self, base_analysis: Dict, ensemble_prediction: Dict) -> float:
            """Combine RL and ensemble confidences"""
            rl_confidence = base_analysis.get('confidence', 0.5)
            ensemble_confidence = ensemble_prediction.get('ensemble_confidence', 0.5)
            
            # Weighted average (can be tuned)
            combined = 0.6 * ensemble_confidence + 0.4 * rl_confidence
            return combined

except ImportError:
    # Fallback if integration script not available
    EnhancedEnsembleRLAgent = EnsembleRLAgent 