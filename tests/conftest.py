#!/usr/bin/env python3
"""
Pytest Configuration and Fixtures
Centralized test configuration and shared fixtures for the AI trading platform
"""

import os
import sys
import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, Generator
import tempfile
import json

# Add parent directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'Python_RL'))
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# Test configuration
pytest_plugins = []

# Test data configuration
TEST_DATA_CONFIG = {
    'sample_tickers': ['AAPL', 'MSFT', 'TSLA'],
    'test_period_days': 30,
    'initial_capital': 10000,
    'commission_rate': 0.001
}

@pytest.fixture(scope="session")
def test_data_dir():
    """Create temporary test data directory"""
    with tempfile.TemporaryDirectory() as temp_dir:
        yield temp_dir

@pytest.fixture(scope="session")
def sample_market_data():
    """Generate sample market data for testing"""
    np.random.seed(42)
    
    # Generate 100 days of sample data
    dates = pd.date_range(start='2023-01-01', periods=100, freq='D')
    
    data = {}
    for ticker in TEST_DATA_CONFIG['sample_tickers']:
        # Generate realistic price data
        base_price = 100 + np.random.randint(0, 200)
        returns = np.random.normal(0, 0.02, 100)  # 2% daily volatility
        
        prices = [base_price]
        for ret in returns[1:]:
            new_price = prices[-1] * (1 + ret)
            prices.append(max(new_price, 1))  # Ensure positive prices
        
        # Generate OHLCV data
        df = pd.DataFrame({
            'Date': dates,
            'Open': prices,
            'High': [p * (1 + abs(np.random.normal(0, 0.01))) for p in prices],
            'Low': [p * (1 - abs(np.random.normal(0, 0.01))) for p in prices],
            'Close': prices,
            'Volume': np.random.randint(1000000, 10000000, 100)
        })
        
        # Ensure High >= Low
        df['High'] = df[['Open', 'High', 'Close']].max(axis=1)
        df['Low'] = df[['Open', 'Low', 'Close']].min(axis=1)
        
        data[ticker] = df
    
    return data

@pytest.fixture(scope="session")
def sample_technical_indicators(sample_market_data):
    """Generate sample technical indicators"""
    indicators = {}
    
    for ticker, df in sample_market_data.items():
        # Calculate basic technical indicators
        df_tech = df.copy()
        
        # Moving averages
        df_tech['SMA_5'] = df_tech['Close'].rolling(window=5).mean()
        df_tech['SMA_10'] = df_tech['Close'].rolling(window=10).mean()
        df_tech['SMA_20'] = df_tech['Close'].rolling(window=20).mean()
        df_tech['EMA_12'] = df_tech['Close'].ewm(span=12).mean()
        df_tech['EMA_26'] = df_tech['Close'].ewm(span=26).mean()
        
        # RSI
        delta = df_tech['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df_tech['RSI'] = 100 - (100 / (1 + rs))
        
        # MACD
        df_tech['MACD'] = df_tech['EMA_12'] - df_tech['EMA_26']
        df_tech['MACD_Signal'] = df_tech['MACD'].ewm(span=9).mean()
        df_tech['MACD_Histogram'] = df_tech['MACD'] - df_tech['MACD_Signal']
        
        # Bollinger Bands
        df_tech['BB_Middle'] = df_tech['Close'].rolling(window=20).mean()
        bb_std = df_tech['Close'].rolling(window=20).std()
        df_tech['BB_Upper'] = df_tech['BB_Middle'] + (bb_std * 2)
        df_tech['BB_Lower'] = df_tech['BB_Middle'] - (bb_std * 2)
        df_tech['BB_Width'] = (df_tech['BB_Upper'] - df_tech['BB_Lower']) / df_tech['BB_Middle']
        df_tech['BB_Position'] = (df_tech['Close'] - df_tech['BB_Lower']) / (df_tech['BB_Upper'] - df_tech['BB_Lower'])
        
        # Volatility
        df_tech['Volatility'] = df_tech['Close'].rolling(window=20).std()
        
        # Volume indicators
        df_tech['Volume_Ratio'] = df_tech['Volume'] / df_tech['Volume'].rolling(window=20).mean()
        
        # Price changes
        df_tech['Price_Change_5'] = df_tech['Close'].pct_change(periods=5)
        df_tech['Price_Change_10'] = df_tech['Close'].pct_change(periods=10)
        
        indicators[ticker] = df_tech.dropna()
    
    return indicators

@pytest.fixture(scope="session")
def sample_portfolio_data():
    """Generate sample portfolio data"""
    return {
        'user_id': 'test_user_123',
        'cash': 5000.0,
        'positions': [
            {
                'ticker': 'AAPL',
                'shares': 10,
                'avg_price': 150.0,
                'current_price': 155.0,
                'market_value': 1550.0,
                'unrealized_pnl': 50.0
            },
            {
                'ticker': 'MSFT',
                'shares': 5,
                'avg_price': 300.0,
                'current_price': 310.0,
                'market_value': 1550.0,
                'unrealized_pnl': 50.0
            }
        ],
        'total_value': 8100.0,
        'total_pnl': 100.0
    }

@pytest.fixture(scope="session")
def sample_user_profile():
    """Generate sample user profile"""
    return {
        'user_id': 'test_user_123',
        'name': 'Test User',
        'email': 'test@example.com',
        'risk_tolerance': 'moderate',
        'investment_goals': ['growth', 'income'],
        'preferred_sectors': ['technology', 'healthcare'],
        'max_position_size': 0.2,  # 20% max per position
        'stop_loss_percentage': 0.1,  # 10% stop loss
        'created_at': datetime.now().isoformat()
    }

@pytest.fixture(scope="session")
def sample_trading_signals():
    """Generate sample trading signals"""
    np.random.seed(42)
    
    signals = []
    for i in range(50):
        signal = {
            'ticker': np.random.choice(TEST_DATA_CONFIG['sample_tickers']),
            'action': np.random.choice(['BUY', 'SELL', 'HOLD']),
            'confidence': np.random.uniform(0.5, 0.95),
            'price': np.random.uniform(100, 500),
            'timestamp': datetime.now() - timedelta(days=i),
            'reasoning': f"Test signal {i} based on technical analysis",
            'risk_level': np.random.choice(['LOW', 'MEDIUM', 'HIGH'])
        }
        signals.append(signal)
    
    return signals

@pytest.fixture(scope="session")
def sample_model_predictions():
    """Generate sample model predictions"""
    np.random.seed(42)
    
    predictions = {}
    for ticker in TEST_DATA_CONFIG['sample_tickers']:
        predictions[ticker] = {
            'rl_agent': {
                'action': np.random.choice(['BUY', 'SELL', 'HOLD']),
                'confidence': np.random.uniform(0.6, 0.9),
                'reasoning': f"RL agent prediction for {ticker}"
            },
            'quantitative': {
                'action': np.random.choice(['BUY', 'SELL', 'HOLD']),
                'confidence': np.random.uniform(0.5, 0.8),
                'reasoning': f"Quantitative analysis for {ticker}"
            },
            'sentiment': {
                'action': np.random.choice(['BUY', 'SELL', 'HOLD']),
                'confidence': np.random.uniform(0.4, 0.7),
                'reasoning': f"Sentiment analysis for {ticker}"
            },
            'ensemble': {
                'action': np.random.choice(['BUY', 'SELL', 'HOLD']),
                'confidence': np.random.uniform(0.7, 0.95),
                'reasoning': f"Ensemble prediction for {ticker}"
            }
        }
    
    return predictions

@pytest.fixture(scope="function")
def mock_api_responses():
    """Mock API responses for testing"""
    return {
        'stock_quote': {
            'AAPL': {
                'symbol': 'AAPL',
                'price': 155.0,
                'change': 2.5,
                'change_percent': 1.64,
                'volume': 50000000,
                'market_cap': 2500000000000
            },
            'MSFT': {
                'symbol': 'MSFT',
                'price': 310.0,
                'change': -1.0,
                'change_percent': -0.32,
                'volume': 30000000,
                'market_cap': 2300000000000
            }
        },
        'news_data': [
            {
                'title': 'Apple Reports Strong Q4 Earnings',
                'description': 'Apple Inc. reported better-than-expected quarterly results...',
                'published_at': datetime.now().isoformat(),
                'sentiment': 'positive',
                'relevance_score': 0.9
            },
            {
                'title': 'Microsoft Cloud Services Growth',
                'description': 'Microsoft Corporation shows continued growth in cloud services...',
                'published_at': datetime.now().isoformat(),
                'sentiment': 'positive',
                'relevance_score': 0.8
            }
        ],
        'technical_analysis': {
            'AAPL': {
                'rsi': 65.5,
                'macd': 2.3,
                'sma_20': 152.0,
                'support': 150.0,
                'resistance': 160.0
            }
        }
    }

@pytest.fixture(scope="function")
def test_config():
    """Test configuration"""
    return {
        'api_keys': {
            'alpaca_api_key': 'test_alpaca_key',
            'alpaca_secret_key': 'test_alpaca_secret',
            'news_api_key': 'test_news_key',
            'alpha_vantage_api_key': 'test_alpha_key'
        },
        'database': {
            'sqlite_path': ':memory:',  # Use in-memory database for tests
            'redis_host': 'localhost',
            'redis_port': 6379
        },
        'security': {
            'rate_limit_enabled': False,  # Disable rate limiting for tests
            'max_requests_per_minute': 1000,
            'allowed_tickers': TEST_DATA_CONFIG['sample_tickers']
        },
        'testing': {
            'mock_external_apis': True,
            'use_sample_data': True,
            'log_level': 'DEBUG'
        }
    }

@pytest.fixture(scope="function")
def mock_logger():
    """Mock logger for testing"""
    class MockLogger:
        def __init__(self):
            self.logs = []
        
        def info(self, message):
            self.logs.append(('INFO', message))
        
        def warning(self, message):
            self.logs.append(('WARNING', message))
        
        def error(self, message):
            self.logs.append(('ERROR', message))
        
        def debug(self, message):
            self.logs.append(('DEBUG', message))
        
        def get_logs(self):
            return self.logs
        
        def clear_logs(self):
            self.logs = []
    
    return MockLogger()

@pytest.fixture(scope="function")
def sample_error_scenarios():
    """Sample error scenarios for testing error handling"""
    return {
        'api_timeout': {
            'type': 'timeout',
            'message': 'API request timed out',
            'expected_behavior': 'fallback_to_cached_data'
        },
        'invalid_ticker': {
            'type': 'validation_error',
            'message': 'Invalid ticker symbol',
            'expected_behavior': 'return_error_response'
        },
        'insufficient_data': {
            'type': 'data_error',
            'message': 'Insufficient historical data',
            'expected_behavior': 'use_available_data'
        },
        'model_failure': {
            'type': 'model_error',
            'message': 'Model prediction failed',
            'expected_behavior': 'fallback_to_baseline'
        },
        'rate_limit_exceeded': {
            'type': 'rate_limit',
            'message': 'Rate limit exceeded',
            'expected_behavior': 'wait_and_retry'
        }
    }

@pytest.fixture(scope="session")
def performance_benchmarks():
    """Performance benchmarks for testing"""
    return {
        'api_response_time': {
            'max_acceptable': 2.0,  # seconds
            'target': 0.5
        },
        'model_inference_time': {
            'max_acceptable': 1.0,  # seconds
            'target': 0.2
        },
        'data_processing_time': {
            'max_acceptable': 5.0,  # seconds
            'target': 1.0
        },
        'memory_usage': {
            'max_acceptable': 512,  # MB
            'target': 256
        },
        'accuracy_thresholds': {
            'min_acceptable': 0.70,
            'target': 0.85
        }
    }

# Pytest configuration
def pytest_configure(config):
    """Configure pytest"""
    # Add custom markers
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )
    config.addinivalue_line(
        "markers", "e2e: marks tests as end-to-end tests"
    )
    config.addinivalue_line(
        "markers", "performance: marks tests as performance tests"
    )

def pytest_collection_modifyitems(config, items):
    """Modify test collection"""
    for item in items:
        # Add markers based on file path
        if 'unit' in str(item.fspath):
            item.add_marker(pytest.mark.unit)
        elif 'integration' in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        elif 'e2e' in str(item.fspath):
            item.add_marker(pytest.mark.e2e)
        elif 'performance' in str(item.fspath):
            item.add_marker(pytest.mark.performance)

# Test utilities
class TestUtils:
    """Utility functions for testing"""
    
    @staticmethod
    def assert_dict_structure(data: Dict, expected_keys: list, optional_keys: list = None):
        """Assert that dictionary has expected structure"""
        for key in expected_keys:
            assert key in data, f"Missing required key: {key}"
        
        if optional_keys:
            for key in optional_keys:
                if key in data:
                    assert data[key] is not None, f"Optional key {key} should not be None if present"
    
    @staticmethod
    def assert_numeric_range(value: float, min_val: float, max_val: float, field_name: str):
        """Assert that numeric value is within expected range"""
        assert min_val <= value <= max_val, f"{field_name} ({value}) should be between {min_val} and {max_val}"
    
    @staticmethod
    def assert_valid_ticker(ticker: str):
        """Assert that ticker is valid"""
        assert isinstance(ticker, str), "Ticker should be a string"
        assert len(ticker) <= 5, "Ticker should be 5 characters or less"
        assert ticker.isalpha(), "Ticker should contain only letters"
        assert ticker.isupper(), "Ticker should be uppercase"
    
    @staticmethod
    def assert_valid_date(date_str: str):
        """Assert that date string is valid"""
        try:
            datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except ValueError:
            pytest.fail(f"Invalid date format: {date_str}")
    
    @staticmethod
    def create_mock_response(status_code: int, data: Dict = None, headers: Dict = None):
        """Create mock HTTP response"""
        class MockResponse:
            def __init__(self, status_code, data, headers):
                self.status_code = status_code
                self.data = data or {}
                self.headers = headers or {}
            
            def json(self):
                return self.data
            
            def text(self):
                return json.dumps(self.data)
        
        return MockResponse(status_code, data, headers)

# Global test utilities instance
test_utils = TestUtils() 