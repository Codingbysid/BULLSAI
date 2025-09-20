#!/usr/bin/env python3
"""
Unit Tests for Data Pipeline
Comprehensive unit testing for data pipeline components
"""

import pytest
import pandas as pd
import numpy as np
from unittest.mock import Mock, patch, MagicMock, AsyncMock
from datetime import datetime, timedelta
from typing import Dict, Any, List

# Import data pipeline components
try:
    from Python_RL.enhanced_data_pipeline import EnhancedDataPipeline
    from Python_RL.sync_data_pipeline import SyncDataPipeline
    from utils.data_source_manager import DataSourceManager
    PIPELINE_AVAILABLE = True
except ImportError:
    PIPELINE_AVAILABLE = False

from tests.conftest import test_utils, TEST_DATA_CONFIG

@pytest.mark.unit
class TestEnhancedDataPipeline:
    """Unit tests for Enhanced Data Pipeline"""
    
    @pytest.mark.skipif(not PIPELINE_AVAILABLE, reason="Data pipeline not available")
    def test_pipeline_initialization(self):
        """Test data pipeline initialization"""
        pipeline = EnhancedDataPipeline()
        
        assert pipeline is not None
        assert hasattr(pipeline, 'config')
        assert hasattr(pipeline, 'logger')
        assert hasattr(pipeline, 'cache')
    
    @pytest.mark.skipif(not PIPELINE_AVAILABLE, reason="Data pipeline not available")
    def test_technical_indicators_calculation(self, sample_market_data):
        """Test technical indicators calculation"""
        pipeline = EnhancedDataPipeline()
        
        # Get sample data
        ticker = 'AAPL'
        df = sample_market_data[ticker]
        
        # Calculate technical indicators
        indicators = pipeline._calculate_technical_indicators(df)
        
        # Validate indicators
        required_indicators = ['RSI', 'MACD', 'SMA_20', 'BB_Position']
        for indicator in required_indicators:
            assert indicator in indicators.columns, f"Missing indicator: {indicator}"
        
        # Validate RSI range
        assert (indicators['RSI'] >= 0).all() and (indicators['RSI'] <= 100).all()
        
        # Validate Bollinger Bands position
        assert (indicators['BB_Position'] >= 0).all() and (indicators['BB_Position'] <= 1).all()
    
    @pytest.mark.skipif(not PIPELINE_AVAILABLE, reason="Data pipeline not available")
    def test_sentiment_analysis(self, mock_api_responses):
        """Test sentiment analysis"""
        pipeline = EnhancedDataPipeline()
        
        # Test with mock news data
        news_data = mock_api_responses['news_data']
        
        # Mock historical data for context
        historical_data = pd.DataFrame({
            'Date': pd.date_range(start='2023-01-01', periods=10),
            'Close': np.random.uniform(100, 200, 10)
        })
        
        sentiment_result = pipeline._analyze_sentiment(news_data, historical_data)
        
        # Validate sentiment result
        test_utils.assert_dict_structure(sentiment_result, ['overall_sentiment', 'confidence'])
        assert sentiment_result['overall_sentiment'] in ['positive', 'negative', 'neutral']
        test_utils.assert_numeric_range(sentiment_result['confidence'], 0.0, 1.0, 'confidence')
    
    @pytest.mark.skipif(not PIPELINE_AVAILABLE, reason="Data pipeline not available")
    def test_data_quality_assessment(self, sample_market_data):
        """Test data quality assessment"""
        pipeline = EnhancedDataPipeline()
        
        # Test with sample data
        ticker = 'AAPL'
        df = sample_market_data[ticker]
        
        # Mock news data
        news_data = [
            {'title': 'Test news', 'description': 'Test description', 'published_at': datetime.now().isoformat()}
        ]
        
        quality_result = pipeline._assess_data_quality(df, news_data)
        
        # Validate quality result
        test_utils.assert_dict_structure(quality_result, ['quality', 'reason'])
        assert quality_result['quality'] in ['high', 'medium', 'low']
        assert isinstance(quality_result['reason'], str)
    
    @pytest.mark.skipif(not PIPELINE_AVAILABLE, reason="Data pipeline not available")
    def test_trading_insights_generation(self, sample_market_data, sample_technical_indicators):
        """Test trading insights generation"""
        pipeline = EnhancedDataPipeline()
        
        # Get sample data
        ticker = 'AAPL'
        df = sample_market_data[ticker]
        tech_indicators = sample_technical_indicators[ticker]
        
        # Mock sentiment and market data
        sentiment_analysis = {
            'overall_sentiment': 'positive',
            'confidence': 0.7
        }
        
        market_data = {
            'current_price': df['Close'].iloc[-1],
            'volume': df['Volume'].iloc[-1]
        }
        
        insights = pipeline._generate_trading_insights(
            ticker, df, tech_indicators, sentiment_analysis, market_data
        )
        
        # Validate insights
        test_utils.assert_dict_structure(insights, ['trend_analysis', 'support_resistance'])
        assert isinstance(insights['trend_analysis'], str)
        assert isinstance(insights['support_resistance'], dict)

@pytest.mark.unit
class TestSyncDataPipeline:
    """Unit tests for Sync Data Pipeline"""
    
    @pytest.mark.skipif(not PIPELINE_AVAILABLE, reason="Data pipeline not available")
    def test_sync_pipeline_initialization(self):
        """Test sync data pipeline initialization"""
        pipeline = SyncDataPipeline()
        
        assert pipeline is not None
        assert hasattr(pipeline, 'config')
        assert hasattr(pipeline, 'logger')
    
    @pytest.mark.skipif(not PIPELINE_AVAILABLE, reason="Data pipeline not available")
    def test_stock_data_fetching(self, mock_api_responses):
        """Test stock data fetching"""
        pipeline = SyncDataPipeline()
        
        # Mock API response
        with patch.object(pipeline, '_fetch_from_api') as mock_fetch:
            mock_fetch.return_value = mock_api_responses['stock_quote']['AAPL']
            
            result = pipeline.get_stock_data('AAPL')
            
            # Validate result
            test_utils.assert_dict_structure(result, ['symbol', 'price'])
            assert result['symbol'] == 'AAPL'
            test_utils.assert_numeric_range(result['price'], 0, 10000, 'price')
    
    @pytest.mark.skipif(not PIPELINE_AVAILABLE, reason="Data pipeline not available")
    def test_news_data_fetching(self, mock_api_responses):
        """Test news data fetching"""
        pipeline = SyncDataPipeline()
        
        # Mock API response
        with patch.object(pipeline, '_fetch_from_api') as mock_fetch:
            mock_fetch.return_value = mock_api_responses['news_data']
            
            result = pipeline.get_news_data('AAPL')
            
            # Validate result
            assert isinstance(result, list)
            if result:
                test_utils.assert_dict_structure(result[0], ['title', 'description'])

@pytest.mark.unit
class TestDataSourceManager:
    """Unit tests for Data Source Manager"""
    
    @pytest.mark.skipif(not PIPELINE_AVAILABLE, reason="Data pipeline not available")
    def test_data_source_initialization(self):
        """Test data source manager initialization"""
        manager = DataSourceManager()
        
        assert manager is not None
        assert hasattr(manager, 'config')
        assert hasattr(manager, 'logger')
    
    @pytest.mark.skipif(not PIPELINE_AVAILABLE, reason="Data pipeline not available")
    def test_api_key_validation(self):
        """Test API key validation"""
        manager = DataSourceManager()
        
        # Test valid API key
        valid_key = "test_api_key_123"
        assert manager._validate_api_key(valid_key) == True
        
        # Test invalid API key
        invalid_key = ""
        assert manager._validate_api_key(invalid_key) == False
    
    @pytest.mark.skipif(not PIPELINE_AVAILABLE, reason="Data pipeline not available")
    def test_data_source_availability(self):
        """Test data source availability checking"""
        manager = DataSourceManager()
        
        # Mock API availability check
        with patch.object(manager, '_check_api_availability') as mock_check:
            mock_check.return_value = True
            
            availability = manager.check_data_sources()
            
            assert isinstance(availability, dict)
            for source, available in availability.items():
                assert isinstance(available, bool)

@pytest.mark.unit
class TestDataValidation:
    """Unit tests for Data Validation"""
    
    def test_market_data_validation(self, sample_market_data):
        """Test market data validation"""
        for ticker, df in sample_market_data.items():
            # Check data structure
            required_columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
            for col in required_columns:
                assert col in df.columns, f"Missing column: {col}"
            
            # Check data types
            assert df['Date'].dtype == 'datetime64[ns]'
            numeric_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
            for col in numeric_columns:
                assert df[col].dtype in ['float64', 'int64']
            
            # Check for missing values
            assert not df[required_columns].isnull().any().any()
            
            # Check logical consistency
            assert (df['High'] >= df['Low']).all()
            assert (df['High'] >= df['Open']).all()
            assert (df['High'] >= df['Close']).all()
            assert (df['Low'] <= df['Open']).all()
            assert (df['Low'] <= df['Close']).all()
            assert (df['Volume'] >= 0).all()
    
    def test_technical_indicators_validation(self, sample_technical_indicators):
        """Test technical indicators validation"""
        for ticker, df in sample_technical_indicators.items():
            # Check RSI range
            if 'RSI' in df.columns:
                assert (df['RSI'] >= 0).all() and (df['RSI'] <= 100).all()
            
            # Check MACD values
            if 'MACD' in df.columns:
                assert not df['MACD'].isnull().all()
            
            # Check moving averages
            ma_columns = ['SMA_5', 'SMA_10', 'SMA_20', 'EMA_12', 'EMA_26']
            for col in ma_columns:
                if col in df.columns:
                    assert not df[col].isnull().all()
                    assert (df[col] > 0).all()
    
    def test_news_data_validation(self, mock_api_responses):
        """Test news data validation"""
        news_data = mock_api_responses['news_data']
        
        for news_item in news_data:
            # Check required fields
            test_utils.assert_dict_structure(news_item, ['title', 'description'])
            
            # Check data types
            assert isinstance(news_item['title'], str)
            assert isinstance(news_item['description'], str)
            
            # Check for empty strings
            assert len(news_item['title'].strip()) > 0
            assert len(news_item['description'].strip()) > 0

@pytest.mark.unit
class TestDataProcessing:
    """Unit tests for Data Processing"""
    
    def test_data_normalization(self):
        """Test data normalization"""
        # Test data
        data = np.array([1, 2, 3, 4, 5])
        
        # Min-max normalization
        normalized = (data - data.min()) / (data.max() - data.min())
        
        assert normalized.min() == 0
        assert normalized.max() == 1
        assert len(normalized) == len(data)
    
    def test_data_aggregation(self, sample_market_data):
        """Test data aggregation"""
        df = sample_market_data['AAPL']
        
        # Daily to weekly aggregation
        df['Date'] = pd.to_datetime(df['Date'])
        weekly = df.set_index('Date').resample('W').agg({
            'Open': 'first',
            'High': 'max',
            'Low': 'min',
            'Close': 'last',
            'Volume': 'sum'
        }).dropna()
        
        assert len(weekly) <= len(df)
        assert 'Open' in weekly.columns
        assert 'High' in weekly.columns
        assert 'Low' in weekly.columns
        assert 'Close' in weekly.columns
        assert 'Volume' in weekly.columns
    
    def test_data_filtering(self, sample_market_data):
        """Test data filtering"""
        df = sample_market_data['AAPL']
        
        # Filter by date range
        start_date = df['Date'].min() + timedelta(days=10)
        end_date = df['Date'].max() - timedelta(days=10)
        
        filtered = df[(df['Date'] >= start_date) & (df['Date'] <= end_date)]
        
        assert len(filtered) < len(df)
        assert filtered['Date'].min() >= start_date
        assert filtered['Date'].max() <= end_date

@pytest.mark.unit
class TestDataCaching:
    """Unit tests for Data Caching"""
    
    def test_cache_operations(self):
        """Test cache operations"""
        cache = {}
        
        # Test cache set
        cache['test_key'] = {'data': 'test_value', 'timestamp': datetime.now()}
        assert 'test_key' in cache
        
        # Test cache get
        cached_data = cache.get('test_key')
        assert cached_data['data'] == 'test_value'
        
        # Test cache expiration
        old_timestamp = datetime.now() - timedelta(hours=2)
        cache['old_key'] = {'data': 'old_value', 'timestamp': old_timestamp}
        
        # Simulate cache cleanup
        current_time = datetime.now()
        expired_keys = [
            key for key, value in cache.items()
            if (current_time - value['timestamp']).total_seconds() > 3600  # 1 hour
        ]
        
        assert 'old_key' in expired_keys
    
    def test_cache_validation(self):
        """Test cache validation"""
        cache = {}
        
        # Valid cache entry
        cache['valid'] = {
            'data': {'price': 100, 'volume': 1000},
            'timestamp': datetime.now(),
            'source': 'api'
        }
        
        # Invalid cache entry (missing timestamp)
        cache['invalid'] = {
            'data': {'price': 100, 'volume': 1000},
            'source': 'api'
        }
        
        # Validate cache entries
        valid_entries = []
        for key, value in cache.items():
            if 'timestamp' in value and 'data' in value:
                valid_entries.append(key)
        
        assert 'valid' in valid_entries
        assert 'invalid' not in valid_entries

@pytest.mark.unit
class TestDataErrorHandling:
    """Unit tests for Data Error Handling"""
    
    def test_api_error_handling(self):
        """Test API error handling"""
        # Mock API error
        def failing_api_call():
            raise Exception("API rate limit exceeded")
        
        # Test error handling
        try:
            result = failing_api_call()
        except Exception as e:
            # Should handle gracefully
            assert "API rate limit exceeded" in str(e)
    
    def test_data_format_error_handling(self):
        """Test data format error handling"""
        # Invalid data format
        invalid_data = "not a valid json"
        
        try:
            parsed_data = eval(invalid_data)  # This would fail
        except Exception:
            # Should handle gracefully
            parsed_data = None
        
        assert parsed_data is None
    
    def test_missing_data_handling(self):
        """Test missing data handling"""
        # Data with missing values
        data = pd.DataFrame({
            'Date': ['2023-01-01', '2023-01-02', '2023-01-03'],
            'Price': [100, None, 102],
            'Volume': [1000, 1100, None]
        })
        
        # Handle missing values
        data_cleaned = data.dropna()
        
        assert len(data_cleaned) < len(data)
        assert not data_cleaned.isnull().any().any()

@pytest.mark.unit
class TestDataPerformance:
    """Unit tests for Data Performance"""
    
    def test_data_processing_performance(self, sample_market_data):
        """Test data processing performance"""
        import time
        
        df = sample_market_data['AAPL']
        
        # Measure processing time
        start_time = time.time()
        
        # Simulate data processing
        processed_data = df.copy()
        processed_data['Returns'] = processed_data['Close'].pct_change()
        processed_data['Volatility'] = processed_data['Returns'].rolling(window=20).std()
        
        processing_time = time.time() - start_time
        
        # Should complete within reasonable time
        assert processing_time < 1.0  # Less than 1 second
        assert 'Returns' in processed_data.columns
        assert 'Volatility' in processed_data.columns
    
    def test_memory_usage(self, sample_market_data):
        """Test memory usage"""
        import sys
        
        # Measure memory before
        initial_memory = sys.getsizeof(sample_market_data)
        
        # Process data
        processed_data = {}
        for ticker, df in sample_market_data.items():
            processed_data[ticker] = df.copy()
            processed_data[ticker]['Returns'] = df['Close'].pct_change()
        
        # Measure memory after
        final_memory = sys.getsizeof(processed_data)
        
        # Memory increase should be reasonable
        memory_increase = final_memory - initial_memory
        assert memory_increase < 1000000  # Less than 1MB increase

if __name__ == "__main__":
    pytest.main([__file__]) 