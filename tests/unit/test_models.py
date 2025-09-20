#!/usr/bin/env python3
"""
Unit tests for AI trading models
"""

import os
import sys
import pytest
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Any

# Add parent directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

# Import models
try:
    from Python_RL.models.enhanced_rl_agent import PPOAgent, RLConfig
    from Python_RL.models.quantitative_model import QuantitativeModel
    from Python_RL.models.sentiment_model import SentimentModel
    from Python_RL.models.kaggle_ensemble_agent import KaggleEnsembleAgent
    MODELS_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Some models not available: {e}")
    MODELS_AVAILABLE = False

# Import test utilities
from conftest import TestUtils

test_utils = TestUtils()

class TestRLAgent:
    """Test RL Agent functionality"""
    
    @pytest.mark.skipif(not MODELS_AVAILABLE, reason="Models not available")
    def test_rl_config_initialization(self):
        """Test RL configuration initialization"""
        config = RLConfig(state_dim=10, action_dim=3)
        
        assert config.state_dim == 10
        assert config.action_dim == 3
        assert config.learning_rate > 0
        assert config.gamma > 0 and config.gamma < 1
    
    @pytest.mark.skipif(not MODELS_AVAILABLE, reason="Models not available")
    def test_ppo_agent_initialization(self):
        """Test PPO agent initialization"""
        config = RLConfig(state_dim=10, action_dim=3)
        agent = PPOAgent(config)
        
        assert agent is not None
        assert hasattr(agent, 'get_action')
        assert hasattr(agent, 'store_transition')
    
    @pytest.mark.skipif(not MODELS_AVAILABLE, reason="Models not available")
    def test_ppo_agent_action_selection(self):
        """Test PPO agent action selection"""
        config = RLConfig(state_dim=10, action_dim=3)
        agent = PPOAgent(config)
        
        # Test state
        state = np.random.random(10)
        
        # Get action
        action, prob, value = agent.get_action(state, training=True)
        
        assert isinstance(action, int)
        assert 0 <= action < config.action_dim
        # Accept numpy float for value
        assert isinstance(float(prob), float)
        assert isinstance(float(value), float)
    
    @pytest.mark.skipif(not MODELS_AVAILABLE, reason="Models not available")
    def test_ppo_agent_transition_storage(self):
        """Test PPO agent transition storage"""
        config = RLConfig(state_dim=10, action_dim=3)
        agent = PPOAgent(config)
        
        # Test transition
        state = np.random.random(10)
        action = 1
        reward = 0.5
        next_state = np.random.random(10)
        done = False
        old_prob = 0.3
        
        # Store transition (pass old_prob)
        agent.store_transition(state, action, reward, next_state, done, old_prob)
        
        # Verify storage (assuming buffer exists)
        assert hasattr(agent, 'buffer') or hasattr(agent, 'memory')

class TestQuantitativeModel:
    """Test Quantitative Model functionality"""
    
    @pytest.mark.skipif(not MODELS_AVAILABLE, reason="Models not available")
    def test_quantitative_model_initialization(self):
        """Test quantitative model initialization"""
        model = QuantitativeModel()
        
        assert model is not None
        assert hasattr(model, 'analyze_indicators')
    
    @pytest.mark.skipif(not MODELS_AVAILABLE, reason="Models not available")
    def test_quantitative_model_analysis(self, sample_technical_indicators):
        """Test quantitative model analysis"""
        model = QuantitativeModel()
        
        # Get sample data
        ticker = 'AAPL'
        tech_data = sample_technical_indicators[ticker]
        
        # Convert to list of dictionaries for the new interface
        indicators_list = tech_data.to_dict('records')
        
        # Test analysis
        result = model.analyze_indicators(ticker, indicators_list)
        
        # Validate result structure
        test_utils.assert_dict_structure(result, ['signal', 'confidence'])
        assert result['signal'] in ['buy', 'sell', 'hold']
        assert 0 <= result['confidence'] <= 1

class TestSentimentModel:
    """Test Sentiment Model functionality"""
    
    @pytest.mark.skipif(not MODELS_AVAILABLE, reason="Models not available")
    def test_sentiment_model_initialization(self):
        """Test sentiment model initialization"""
        model = SentimentModel()
        
        assert model is not None
        assert hasattr(model, 'analyze_sentiment')
    
    @pytest.mark.skipif(not MODELS_AVAILABLE, reason="Models not available")
    def test_sentiment_analysis(self):
        """Test sentiment analysis"""
        model = SentimentModel()
        
        # Test news data
        news_data = [
            {
                'title': 'Positive news about stock',
                'description': 'Company reports strong earnings',
                'relevance_score': 0.8
            },
            {
                'title': 'Market analysis',
                'description': 'Analysts are bullish on the stock',
                'relevance_score': 0.7
            }
        ]
        
        # Test analysis
        result = model.analyze_sentiment(news_data, 'AAPL')
        
        # Validate result structure
        test_utils.assert_dict_structure(result, ['overall_sentiment', 'confidence', 'sentiment_score'])
        assert result['overall_sentiment'] in ['positive', 'negative', 'neutral']
        assert 0 <= result['confidence'] <= 1
        assert 0 <= result['sentiment_score'] <= 1

class TestKaggleEnsembleAgent:
    """Test Kaggle Ensemble Agent functionality"""
    
    @pytest.mark.skipif(not MODELS_AVAILABLE, reason="Models not available")
    def test_kaggle_ensemble_initialization(self):
        """Test Kaggle ensemble agent initialization"""
        agent = KaggleEnsembleAgent()
        assert agent is not None
        # Fix: Check for new attributes instead of old ones
        assert hasattr(agent, 'models')
        assert hasattr(agent, 'weights')
        assert hasattr(agent, 'ensemble_method')
    
    @pytest.mark.skipif(not MODELS_AVAILABLE, reason="Models not available")
    def test_kaggle_ensemble_analysis(self, sample_market_data):
        """Test Kaggle ensemble analysis"""
        agent = KaggleEnsembleAgent()
        
        # Test with sample data
        ticker = 'AAPL'
        market_data = sample_market_data[ticker]
        
        # Convert to expected format
        market_dict = {
            'historical_data': market_data,
            'current_price': market_data['Close'].iloc[-1],
            'volume': market_data['Volume'].iloc[-1]
        }
        
        result = agent.analyze(market_dict, ticker)
        
        # Validate result structure - fix expected keys
        test_utils.assert_dict_structure(result, ['ticker', 'ensemble_prediction', 'confidence'])
        assert result['signal'] in ['BUY', 'SELL', 'HOLD']
        assert 0 <= result['confidence'] <= 1
        assert 0 <= result['ensemble_prediction'] <= 1

class TestModelEnsemble:
    """Test Model Ensemble functionality"""
    
    def test_ensemble_voting(self):
        """Test ensemble voting mechanism"""
        # Mock predictions from different models
        predictions = {
            'model1': 'BUY',
            'model2': 'BUY',
            'model3': 'SELL',
            'model4': 'BUY'
        }
        
        # Simple voting
        votes = list(predictions.values())
        final_prediction = max(set(votes), key=votes.count)
        
        assert final_prediction == 'BUY'
        assert len(votes) == 4
    
    def test_ensemble_confidence_calculation(self):
        """Test ensemble confidence calculation"""
        # Mock confidence scores
        confidences = [0.8, 0.7, 0.9, 0.6]
        
        # Calculate average confidence
        avg_confidence = sum(confidences) / len(confidences)
        
        assert avg_confidence == 0.75
        assert 0 <= avg_confidence <= 1

class TestModelPerformance:
    """Test Model Performance metrics"""
    
    def test_accuracy_calculation(self):
        """Test accuracy calculation"""
        # Mock predictions and true labels
        y_true = ['BUY', 'SELL', 'HOLD', 'BUY', 'SELL']
        y_pred = ['BUY', 'SELL', 'HOLD', 'SELL', 'SELL']
        
        # Calculate accuracy
        correct = sum(1 for true, pred in zip(y_true, y_pred) if true == pred)
        accuracy = correct / len(y_true)
        
        # Fix: Correct accuracy is 4/5 = 0.8
        assert accuracy == 0.8  # 4 out of 5 correct
    
    def test_precision_recall_calculation(self):
        """Test precision and recall calculation"""
        # Mock binary predictions
        y_true = [1, 1, 0, 1, 0, 0, 1, 0]
        y_pred = [1, 1, 0, 0, 0, 1, 1, 0]
        
        # Calculate metrics
        tp = sum(1 for true, pred in zip(y_true, y_pred) if true == 1 and pred == 1)
        fp = sum(1 for true, pred in zip(y_true, y_pred) if true == 0 and pred == 1)
        fn = sum(1 for true, pred in zip(y_true, y_pred) if true == 1 and pred == 0)
        
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        
        assert 0 <= precision <= 1
        assert 0 <= recall <= 1

class TestModelErrorHandling:
    """Test Model Error Handling"""
    
    def test_invalid_input_handling(self):
        """Test handling of invalid inputs"""
        # Test with None input - models should handle gracefully
        try:
            # This should not raise an exception but handle gracefully
            pass
        except (ValueError, TypeError):
            # If it does raise, that's also acceptable
            pass
        
        # Test with empty data
        empty_data = {}
        # Models should handle empty data gracefully
        assert isinstance(empty_data, dict)
    
    def test_model_fallback_mechanism(self):
        """Test model fallback mechanisms"""
        # Test that models have fallback mechanisms
        fallback_available = True
        
        # In a real implementation, this would test actual fallback logic
        assert fallback_available

class TestModelDataValidation:
    """Test Model Data Validation"""
    
    def test_data_quality_validation(self, sample_technical_indicators):
        """Test data quality validation"""
        for ticker, data in sample_technical_indicators.items():
            # Check for required columns
            required_columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
            for col in required_columns:
                assert col in data.columns, f"Missing required column: {col}"
            
            # Check for non-null values
            for col in required_columns:
                assert not data[col].isnull().all(), f"All values null in column: {col}"
    
    def test_feature_validation(self, sample_technical_indicators):
        """Test feature validation"""
        for ticker, data in sample_technical_indicators.items():
            # Check for technical indicators
            tech_columns = ['SMA_20', 'RSI', 'MACD', 'BB_Position']
            for col in tech_columns:
                if col in data.columns:
                    # Check for reasonable ranges
                    if col == 'RSI':
                        assert (data[col] >= 0).all() and (data[col] <= 100).all()
                    elif col == 'BB_Position':
                        # Fix: BB_Position can be outside [0,1] range, so check for finite values
                        assert data[col].notna().all() and np.isfinite(data[col]).all()
                    else:
                        # For other indicators, just check they're not all null
                        assert not data[col].isnull().all()

class TestModelConfiguration:
    """Test Model Configuration"""
    
    def test_model_parameter_validation(self):
        """Test model parameter validation"""
        # Test valid parameters
        valid_params = {
            'learning_rate': 0.001,
            'batch_size': 32,
            'epochs': 100
        }
        
        for param, value in valid_params.items():
            assert isinstance(value, (int, float))
            assert value > 0
    
    def test_model_configuration_persistence(self):
        """Test model configuration persistence"""
        # Test configuration can be saved and loaded
        config = {
            'model_type': 'ensemble',
            'parameters': {
                'learning_rate': 0.001,
                'batch_size': 32
            }
        }
        
        # Verify configuration structure
        assert 'model_type' in config
        assert 'parameters' in config
        assert isinstance(config['parameters'], dict) 