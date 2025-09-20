#!/usr/bin/env python3
"""
Enhanced RL Agent Training Pipeline
Comprehensive training system for Apple stock data with feature engineering and ensemble methods
"""

import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow import keras
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple, Any, Optional
from datetime import datetime, timedelta
import json
import pickle
import warnings
warnings.filterwarnings('ignore')

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from models.enhanced_rl_agent import EnsembleRLAgent, RLConfig, FeatureEngineeringPipeline

try:
    from utils.logger import get_logger
except ImportError:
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
# from enhanced_data_pipeline import EnhancedDataPipeline  # Not needed for basic training

class EnhancedRLTrainingPipeline:
    """Comprehensive training pipeline for Enhanced RL Agent"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        
        # Training configuration
        self.config = {
            'train_split': 0.8,
            'validation_split': 0.1,
            'test_split': 0.1,
            'lookback_window': 30,  # 30 days of history
            'prediction_horizon': 5,  # Predict 5 days ahead
            'batch_size': 64,
            'episodes': 50,
            'save_frequency': 50,
            'early_stopping_patience': 25
        }
        
        # Initialize ensemble RL agent with optimized configs
        self.rl_configs = [
            RLConfig(algorithm="PPO", state_dim=30, learning_rate=0.0003, epsilon=0.1),
            RLConfig(algorithm="PPO", state_dim=30, learning_rate=0.0001, epsilon=0.05), 
            RLConfig(algorithm="PPO", state_dim=30, learning_rate=0.0005, epsilon=0.15)
        ]
        
        self.rl_agent = EnsembleRLAgent(self.rl_configs)
        self.feature_pipeline = FeatureEngineeringPipeline()
        
        # Training metrics
        self.training_history = {
            'episode_rewards': [],
            'validation_accuracy': [],
            'portfolio_values': []
        }
        
        self.logger.info("Enhanced RL Training Pipeline initialized")
    
    def load_and_prepare_apple_data(self) -> pd.DataFrame:
        """Load and prepare Apple stock data"""
        
        print("📊 Loading Apple stock data...")
        
        # Load Apple data
        df = pd.read_csv('AAPL.csv')
        df['Date'] = pd.to_datetime(df['Date'])
        df = df.sort_values('Date').reset_index(drop=True)
        
        print(f"✅ Loaded {len(df)} data points from {df['Date'].min()} to {df['Date'].max()}")
        
        # Calculate basic features
        df['Price_Change'] = df['Close'].pct_change()
        df['Price_Change_5d'] = df['Close'].pct_change(5)
        df['Price_Change_20d'] = df['Close'].pct_change(20)
        
        # Moving averages
        df['SMA_5'] = df['Close'].rolling(window=5).mean()
        df['SMA_20'] = df['Close'].rolling(window=20).mean()
        df['SMA_50'] = df['Close'].rolling(window=50).mean()
        
        # Volume features
        df['Volume_MA'] = df['Volume'].rolling(window=20).mean()
        df['Volume_Ratio'] = df['Volume'] / df['Volume_MA']
        
        # Volatility
        df['Volatility_20'] = df['Price_Change'].rolling(window=20).std()
        
        # Technical indicators
        df['RSI'] = self._calculate_rsi(df['Close'])
        df['MACD'], df['MACD_Signal'] = self._calculate_macd(df['Close'])
        
        # Calculate targets
        df['Future_Return_5d'] = df['Close'].shift(-5) / df['Close'] - 1
        df['Target'] = np.where(df['Future_Return_5d'] > 0.02, 1, 0)  # Binary target
        
        # Remove NaN values
        df = df.dropna().reset_index(drop=True)
        print(f"✅ Final dataset: {len(df)} samples")
        
        return df
    
    def _calculate_rsi(self, prices: pd.Series, window: int = 14) -> pd.Series:
        """Calculate RSI indicator"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def _calculate_macd(self, prices: pd.Series) -> Tuple[pd.Series, pd.Series]:
        """Calculate MACD indicator"""
        ema_12 = prices.ewm(span=12).mean()
        ema_26 = prices.ewm(span=26).mean()
        macd = ema_12 - ema_26
        signal = macd.ewm(span=9).mean()
        return macd, signal
    
    def prepare_training_data(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare features for RL training"""
        
        feature_columns = [
            'Price_Change', 'Price_Change_5d', 'Price_Change_20d',
            'SMA_5', 'SMA_20', 'SMA_50', 'Volume_Ratio', 'Volatility_20',
            'RSI', 'MACD', 'MACD_Signal'
        ]
        
        # Normalize features
        for col in feature_columns:
            df[col] = (df[col] - df[col].mean()) / df[col].std()
        
        X = df[feature_columns].values
        y = df['Target'].values
        
        return X, y
    
    def train_agent(self, X: np.ndarray, y: np.ndarray) -> Dict[str, Any]:
        """Train the RL agent"""
        
        print("🤖 Training Enhanced RL Agent...")
        
        # Split data
        split_idx = int(len(X) * 0.8)
        X_train, X_val = X[:split_idx], X[split_idx:]
        y_train, y_val = y[:split_idx], y[split_idx:]
        
        best_val_score = 0
        
        for episode in range(self.config['episodes']):
            episode_rewards = []
            
            # Training loop
            for i in range(0, len(X_train) - self.config['batch_size'], self.config['batch_size']):
                batch_X = X_train[i:i+self.config['batch_size']]
                batch_y = y_train[i:i+self.config['batch_size']]
                
                for state, target in zip(batch_X, batch_y):
                    # Ensure state has correct dimensions
                    if len(state) > 30:
                        state = state[:30]
                    elif len(state) < 30:
                        state = np.pad(state, (0, 30 - len(state)))
                    
                    # Get action and reward
                    action, confidence = self.rl_agent.get_ensemble_action(state)
                    reward = 1.0 if (action > 2 and target == 1) or (action <= 2 and target == 0) else -1.0
                    
                    episode_rewards.append(reward)
            
            # Validation
            if episode % 10 == 0:
                val_score = self._evaluate_agent(X_val, y_val)
                avg_reward = np.mean(episode_rewards)
                
                print(f"Episode {episode}: Val Acc = {val_score:.3f}, Avg Reward = {avg_reward:.3f}")
                
                if val_score > best_val_score:
                    best_val_score = val_score
                    self.save_model(f"models/enhanced_rl_best")
                
                self.training_history['episode_rewards'].append(avg_reward)
                self.training_history['validation_accuracy'].append(val_score)
        
        return {'best_val_score': best_val_score, 'episodes': episode + 1}
    
    def _evaluate_agent(self, X_val: np.ndarray, y_val: np.ndarray) -> float:
        """Evaluate agent performance"""
        
        correct = 0
        total = len(X_val)
        
        for state, target in zip(X_val, y_val):
            if len(state) > 30:
                state = state[:30]
            elif len(state) < 30:
                state = np.pad(state, (0, 30 - len(state)))
            
            action, _ = self.rl_agent.get_ensemble_action(state)
            prediction = 1 if action > 2 else 0
            
            if prediction == target:
                correct += 1
        
        return correct / total if total > 0 else 0.0
    
    def save_model(self, filepath: str):
        """Save the trained model"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        self.rl_agent.save_ensemble(filepath)
        print(f"✅ Model saved to {filepath}")
    
    def run_training_pipeline(self) -> Dict[str, Any]:
        """Run the complete training pipeline"""
        
        print("🚀 Starting Enhanced RL Training Pipeline")
        print("=" * 50)
        
        # Load and prepare data
        df = self.load_and_prepare_apple_data()
        
        # Prepare training data
        X, y = self.prepare_training_data(df)
        
        print(f"📊 Training data: {X.shape[0]} samples, {X.shape[1]} features")
        
        # Train agent
        results = self.train_agent(X, y)
        
        print("🎉 Training completed!")
        return results

def main():
    """Main function"""
    pipeline = EnhancedRLTrainingPipeline()
    results = pipeline.run_training_pipeline()
    
    print("\n✅ Training Results:")
    print(f"   Best Validation Score: {results['best_val_score']:.3f}")
    print(f"   Total Episodes: {results['episodes']}")

if __name__ == "__main__":
    main() 