#!/usr/bin/env python3
"""
Integration Tests for Model Ensemble
Comprehensive integration testing for model ensemble interactions
"""

import os
import sys
import pytest
import numpy as np
import pandas as pd
import asyncio

sys.path.append(os.path.join(os.path.dirname(__file__), '../../Python_RL'))
from models.kaggle_ensemble_agent import KaggleEnsembleAgent
from models.decision_model import DecisionModel
from enhanced_trading_assistant import EnhancedTradingAssistant

@pytest.fixture
def sample_market_data():
    # Minimal mock market data for testing
    df = pd.DataFrame({
        'Date': pd.date_range('2023-01-01', periods=30),
        'Open': np.random.uniform(100, 200, 30),
        'High': np.random.uniform(150, 250, 30),
        'Low': np.random.uniform(50, 150, 30),
        'Close': np.random.uniform(100, 200, 30),
        'Volume': np.random.uniform(1000000, 5000000, 30)
    })
    return {'AAPL': df}

@pytest.mark.integration
def test_kaggle_ensemble_analyze(sample_market_data):
    agent = KaggleEnsembleAgent()
    result = agent.analyze({'historical_data': sample_market_data['AAPL']}, ticker='AAPL')
    assert 'ensemble_prediction' in result
    assert 'signal' in result
    assert 'confidence' in result
    assert result['signal'] in ['BUY', 'SELL', 'HOLD']

@pytest.mark.integration
def test_kaggle_ensemble_prepare_features(sample_market_data):
    agent = KaggleEnsembleAgent()
    features = agent._prepare_features({'historical_data': sample_market_data['AAPL']})
    assert features is None or isinstance(features, pd.DataFrame)

@pytest.mark.integration
def test_decision_model_weights():
    model = DecisionModel()
    assert hasattr(model, 'model_weights')
    assert isinstance(model.model_weights, dict)

@pytest.mark.asyncio
async def test_enhanced_trading_assistant_analysis():
    assistant = EnhancedTradingAssistant()
    result = await assistant.get_trading_analysis('AAPL', user_id='test_user')
    assert 'ticker' in result
    assert 'analysis_type' in result or 'ai_insights' in result
    assert 'confidence_score' in result or 'confidence' in result 