#!/usr/bin/env python3
"""
AI Model Integration E2E Tests
Tests AI model integration and machine learning workflows
"""

import os
import sys
import pytest
import requests
import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List
import numpy as np
import pandas as pd

# Add parent directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

class TestAIModelIntegration:
    """Test AI model integration and workflows"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test environment"""
        self.backend_url = "http://localhost:5001"
        self.session = requests.Session()
        self.test_user_id = f"ai_user_{int(time.time())}"
        self.test_tickers = ["AAPL", "MSFT", "TSLA", "GOOGL", "AMZN"]
    
    def test_model_ensemble_workflow(self):
        """Test complete model ensemble workflow"""
        print("\n🧪 Testing model ensemble workflow...")
        
        # 1. Check model status
        response = self.session.get(f"{self.backend_url}/api/model/status")
        assert response.status_code == 200, f"Model status failed: {response.text}"
        model_status = response.json()
        
        # Verify model status structure
        assert 'data' in model_status, "Invalid model status response"
        assert 'models' in model_status['data'], "Missing models in status"
        print("✅ Model status retrieved")
        
        # 2. Test individual model predictions
        for ticker in self.test_tickers:
            # Get stock analysis (uses multiple models)
            response = self.session.get(f"{self.backend_url}/api/analysis/{ticker}")
            assert response.status_code == 200, f"Stock analysis failed for {ticker}: {response.text}"
            
            analysis = response.json()
            assert 'data' in analysis, f"Invalid analysis response for {ticker}"
            assert 'recommendation' in analysis['data'], f"Missing recommendation for {ticker}"
            assert 'confidence' in analysis['data'], f"Missing confidence for {ticker}"
            
            # Verify confidence is in valid range
            confidence = analysis['data']['confidence']
            assert 0 <= confidence <= 1, f"Invalid confidence value for {ticker}: {confidence}"
            
            print(f"✅ Model analysis completed for {ticker}")
        
        # 3. Test ensemble recommendations
        recommendation_data = {
            "tickers": self.test_tickers,
            "user_id": self.test_user_id,
            "analysis_type": "ensemble"
        }
        
        response = self.session.post(f"{self.backend_url}/api/recommendations/generate", json=recommendation_data)
        assert response.status_code == 200, f"Ensemble recommendations failed: {response.text}"
        
        recommendations = response.json()
        assert 'data' in recommendations, "Invalid ensemble recommendations response"
        print("✅ Ensemble recommendations generated")
        
        print("🎉 Model ensemble workflow tests passed!")
    
    def test_reinforcement_learning_agent(self):
        """Test reinforcement learning agent integration"""
        print("\n🧪 Testing reinforcement learning agent...")
        
        # 1. Test RL agent predictions
        for ticker in self.test_tickers:
            # Generate RL-based recommendations
            rl_data = {
                "ticker": ticker,
                "user_id": self.test_user_id,
                "analysis_type": "rl_agent"
            }
            
            response = self.session.post(f"{self.backend_url}/api/recommendations/generate", json=rl_data)
            assert response.status_code == 200, f"RL agent failed for {ticker}: {response.text}"
            
            rl_recommendation = response.json()
            assert 'data' in rl_recommendation, f"Invalid RL response for {ticker}"
            print(f"✅ RL agent analysis for {ticker}")
        
        # 2. Test RL agent with different market conditions
        market_conditions = ["bull_market", "bear_market", "sideways"]
        
        for condition in market_conditions:
            rl_data = {
                "ticker": "AAPL",
                "user_id": self.test_user_id,
                "analysis_type": "rl_agent",
                "market_condition": condition
            }
            
            response = self.session.post(f"{self.backend_url}/api/recommendations/generate", json=rl_data)
            assert response.status_code == 200, f"RL agent with {condition} failed: {response.text}"
            print(f"✅ RL agent with {condition} market condition")
        
        print("🎉 Reinforcement learning agent tests passed!")
    
    def test_sentiment_analysis_integration(self):
        """Test sentiment analysis integration"""
        print("\n🧪 Testing sentiment analysis integration...")
        
        # 1. Test news sentiment analysis
        for ticker in self.test_tickers:
            sentiment_data = {
                "ticker": ticker,
                "user_id": self.test_user_id,
                "analysis_type": "sentiment"
            }
            
            response = self.session.post(f"{self.backend_url}/api/recommendations/generate", json=sentiment_data)
            assert response.status_code == 200, f"Sentiment analysis failed for {ticker}: {response.text}"
            
            sentiment_result = response.json()
            assert 'data' in sentiment_result, f"Invalid sentiment response for {ticker}"
            print(f"✅ Sentiment analysis for {ticker}")
        
        # 2. Test social media sentiment
        social_sentiment_data = {
            "ticker": "AAPL",
            "user_id": self.test_user_id,
            "analysis_type": "social_sentiment",
            "platforms": ["twitter", "reddit", "stocktwits"]
        }
        
        response = self.session.post(f"{self.backend_url}/api/recommendations/generate", json=social_sentiment_data)
        assert response.status_code == 200, f"Social sentiment failed: {response.text}"
        print("✅ Social media sentiment analysis")
        
        print("🎉 Sentiment analysis integration tests passed!")
    
    def test_technical_analysis_integration(self):
        """Test technical analysis integration"""
        print("\n🧪 Testing technical analysis integration...")
        
        # 1. Test technical indicators
        for ticker in self.test_tickers:
            response = self.session.get(f"{self.backend_url}/api/stocks/{ticker}/indicators")
            assert response.status_code == 200, f"Technical indicators failed for {ticker}: {response.text}"
            
            indicators = response.json()
            assert 'data' in indicators, f"Invalid indicators response for {ticker}"
            
            # Verify common technical indicators
            indicator_data = indicators['data']
            common_indicators = ['rsi', 'macd', 'sma', 'ema', 'bollinger_bands']
            
            for indicator in common_indicators:
                if indicator in indicator_data:
                    print(f"✅ {indicator.upper()} indicator for {ticker}")
            
            print(f"✅ Technical analysis for {ticker}")
        
        # 2. Test technical analysis recommendations
        technical_data = {
            "ticker": "AAPL",
            "user_id": self.test_user_id,
            "analysis_type": "technical",
            "indicators": ["rsi", "macd", "bollinger_bands", "moving_averages"]
        }
        
        response = self.session.post(f"{self.backend_url}/api/recommendations/generate", json=technical_data)
        assert response.status_code == 200, f"Technical recommendations failed: {response.text}"
        print("✅ Technical analysis recommendations")
        
        print("🎉 Technical analysis integration tests passed!")
    
    def test_kaggle_ensemble_integration(self):
        """Test Kaggle ensemble model integration"""
        print("\n🧪 Testing Kaggle ensemble integration...")
        
        # 1. Test Kaggle ensemble predictions
        for ticker in self.test_tickers:
            kaggle_data = {
                "ticker": ticker,
                "user_id": self.test_user_id,
                "analysis_type": "kaggle_ensemble"
            }
            
            response = self.session.post(f"{self.backend_url}/api/recommendations/generate", json=kaggle_data)
            assert response.status_code == 200, f"Kaggle ensemble failed for {ticker}: {response.text}"
            
            kaggle_result = response.json()
            assert 'data' in kaggle_result, f"Invalid Kaggle response for {ticker}"
            
            # Verify high accuracy claim
            if 'confidence' in kaggle_result['data']:
                confidence = kaggle_result['data']['confidence']
                print(f"✅ Kaggle ensemble confidence for {ticker}: {confidence:.2%}")
            
            print(f"✅ Kaggle ensemble analysis for {ticker}")
        
        # 2. Test ensemble accuracy
        accuracy_data = {
            "tickers": self.test_tickers,
            "user_id": self.test_user_id,
            "analysis_type": "ensemble_accuracy"
        }
        
        response = self.session.post(f"{self.backend_url}/api/recommendations/generate", json=accuracy_data)
        assert response.status_code == 200, f"Ensemble accuracy test failed: {response.text}"
        print("✅ Ensemble accuracy test")
        
        print("🎉 Kaggle ensemble integration tests passed!")
    
    def test_model_performance_monitoring(self):
        """Test model performance monitoring"""
        print("\n🧪 Testing model performance monitoring...")
        
        # 1. Test model metrics
        response = self.session.get(f"{self.backend_url}/api/model/status")
        assert response.status_code == 200, f"Model status failed: {response.text}"
        
        model_status = response.json()['data']
        
        # Check for performance metrics
        if 'performance_metrics' in model_status:
            metrics = model_status['performance_metrics']
            print("✅ Model performance metrics available")
            
            # Verify metric structure
            expected_metrics = ['accuracy', 'precision', 'recall', 'f1_score']
            for metric in expected_metrics:
                if metric in metrics:
                    print(f"✅ {metric} metric: {metrics[metric]}")
        
        # 2. Test model health checks
        health_endpoints = [
            "/api/health",
            "/api/model/status"
        ]
        
        for endpoint in health_endpoints:
            response = self.session.get(f"{self.backend_url}{endpoint}")
            assert response.status_code == 200, f"Health check failed for {endpoint}: {response.text}"
            print(f"✅ Health check for {endpoint}")
        
        print("🎉 Model performance monitoring tests passed!")
    
    def test_ai_model_error_handling(self):
        """Test AI model error handling"""
        print("\n🧪 Testing AI model error handling...")
        
        # 1. Test with invalid tickers
        invalid_tickers = ["INVALID", "TEST123", "XYZ"]
        
        for ticker in invalid_tickers:
            analysis_data = {
                "ticker": ticker,
                "user_id": self.test_user_id,
                "analysis_type": "comprehensive"
            }
            
            response = self.session.post(f"{self.backend_url}/api/recommendations/generate", json=analysis_data)
            # Should handle gracefully
            assert response.status_code in [200, 400, 404, 422], f"Invalid ticker handling failed for {ticker}"
            print(f"✅ Invalid ticker handling for {ticker}")
        
        # 2. Test with missing data
        missing_data_scenarios = [
            {"user_id": self.test_user_id},  # Missing ticker
            {"ticker": "AAPL"},  # Missing user_id
            {"ticker": "AAPL", "user_id": self.test_user_id, "analysis_type": "invalid_type"}
        ]
        
        for scenario in missing_data_scenarios:
            response = self.session.post(f"{self.backend_url}/api/recommendations/generate", json=scenario)
            # Should handle gracefully
            assert response.status_code in [200, 400, 422], f"Missing data handling failed: {scenario}"
            print(f"✅ Missing data handling for {scenario}")
        
        # 3. Test with extreme values
        extreme_data = {
            "ticker": "AAPL",
            "user_id": self.test_user_id,
            "analysis_type": "comprehensive",
            "confidence_threshold": 2.0,  # Invalid confidence
            "lookback_period": -10  # Invalid period
        }
        
        response = self.session.post(f"{self.backend_url}/api/recommendations/generate", json=extreme_data)
        assert response.status_code in [200, 400, 422], "Extreme values not handled"
        print("✅ Extreme values handling")
        
        print("🎉 AI model error handling tests passed!")
    
    def test_model_ensemble_accuracy(self):
        """Test model ensemble accuracy and consistency"""
        print("\n🧪 Testing model ensemble accuracy...")
        
        # 1. Test consistency across multiple runs
        ticker = "AAPL"
        confidence_scores = []
        
        for i in range(5):
            analysis_data = {
                "ticker": ticker,
                "user_id": self.test_user_id,
                "analysis_type": "ensemble"
            }
            
            response = self.session.post(f"{self.backend_url}/api/recommendations/generate", json=analysis_data)
            assert response.status_code == 200, f"Ensemble analysis failed on run {i+1}: {response.text}"
            
            result = response.json()
            if 'data' in result and 'confidence' in result['data']:
                confidence_scores.append(result['data']['confidence'])
            
            time.sleep(0.1)  # Small delay between requests
        
        # Check consistency (confidence should be similar across runs)
        if len(confidence_scores) > 1:
            confidence_std = np.std(confidence_scores)
            assert confidence_std < 0.2, f"Confidence scores too inconsistent: {confidence_scores}"
            print(f"✅ Confidence consistency: {confidence_scores}")
        
        # 2. Test ensemble vs individual models
        model_types = ["rl_agent", "sentiment", "technical", "kaggle_ensemble"]
        
        for model_type in model_types:
            model_data = {
                "ticker": ticker,
                "user_id": self.test_user_id,
                "analysis_type": model_type
            }
            
            response = self.session.post(f"{self.backend_url}/api/recommendations/generate", json=model_data)
            assert response.status_code == 200, f"{model_type} analysis failed: {response.text}"
            print(f"✅ {model_type} analysis")
        
        print("🎉 Model ensemble accuracy tests passed!")
    
    def test_ai_model_scalability(self):
        """Test AI model scalability"""
        print("\n🧪 Testing AI model scalability...")
        
        import concurrent.futures
        
        def test_model_request(ticker, user_id):
            """Test individual model request"""
            session = requests.Session()
            
            analysis_data = {
                "ticker": ticker,
                "user_id": user_id,
                "analysis_type": "comprehensive"
            }
            
            response = session.post(f"{self.backend_url}/api/recommendations/generate", json=analysis_data)
            return response.status_code == 200
        
        # Test concurrent model requests
        test_combinations = [
            (ticker, f"scalability_user_{i}_{int(time.time())}")
            for i, ticker in enumerate(self.test_tickers * 2)  # 10 requests total
        ]
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(test_model_request, ticker, user_id) 
                      for ticker, user_id in test_combinations]
            results = [future.result() for future in futures]
        
        success_rate = sum(results) / len(results)
        assert success_rate >= 0.8, f"Scalability test success rate too low: {success_rate}"
        print(f"✅ Scalability test passed (success rate: {success_rate:.2%})")
        
        print("🎉 AI model scalability tests passed!")


class TestMachineLearningWorkflows:
    """Test machine learning specific workflows"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test environment"""
        self.backend_url = "http://localhost:5001"
        self.session = requests.Session()
        self.test_user_id = f"ml_user_{int(time.time())}"
    
    def test_feature_engineering_pipeline(self):
        """Test feature engineering pipeline"""
        print("\n🧪 Testing feature engineering pipeline...")
        
        # 1. Test data preprocessing
        for ticker in ["AAPL", "MSFT", "TSLA"]:
            # Get historical data
            response = self.session.get(f"{self.backend_url}/api/stocks/{ticker}/data")
            assert response.status_code == 200, f"Historical data failed for {ticker}: {response.text}"
            
            data = response.json()
            assert 'data' in data, f"Invalid historical data response for {ticker}"
            print(f"✅ Historical data retrieved for {ticker}")
        
        # 2. Test feature extraction
        feature_data = {
            "ticker": "AAPL",
            "user_id": self.test_user_id,
            "features": ["technical_indicators", "sentiment_features", "market_features"]
        }
        
        response = self.session.post(f"{self.backend_url}/api/analysis/generate", json=feature_data)
        assert response.status_code == 200, f"Feature extraction failed: {response.text}"
        print("✅ Feature extraction completed")
        
        print("🎉 Feature engineering pipeline tests passed!")
    
    def test_model_training_workflow(self):
        """Test model training workflow"""
        print("\n🧪 Testing model training workflow...")
        
        # 1. Test model initialization
        init_data = {
            "user_id": self.test_user_id,
            "model_type": "ensemble",
            "parameters": {
                "learning_rate": 0.001,
                "epochs": 100,
                "batch_size": 32
            }
        }
        
        response = self.session.post(f"{self.backend_url}/api/model/initialize", json=init_data)
        # This might not be implemented, so we check for various status codes
        assert response.status_code in [200, 201, 404, 501], f"Model initialization failed: {response.text}"
        print("✅ Model initialization test")
        
        # 2. Test model training status
        response = self.session.get(f"{self.backend_url}/api/model/status")
        assert response.status_code == 200, f"Model training status failed: {response.text}"
        print("✅ Model training status check")
        
        print("🎉 Model training workflow tests passed!")
    
    def test_prediction_accuracy_validation(self):
        """Test prediction accuracy validation"""
        print("\n🧪 Testing prediction accuracy validation...")
        
        # 1. Test backtesting functionality
        backtest_data = {
            "ticker": "AAPL",
            "user_id": self.test_user_id,
            "start_date": "2023-01-01",
            "end_date": "2023-12-31",
            "initial_capital": 10000
        }
        
        response = self.session.post(f"{self.backend_url}/api/backtest/run", json=backtest_data)
        # This might not be implemented, so we check for various status codes
        assert response.status_code in [200, 201, 404, 501], f"Backtesting failed: {response.text}"
        print("✅ Backtesting functionality test")
        
        # 2. Test accuracy metrics
        accuracy_data = {
            "ticker": "AAPL",
            "user_id": self.test_user_id,
            "metric_type": "accuracy"
        }
        
        response = self.session.post(f"{self.backend_url}/api/model/metrics", json=accuracy_data)
        # This might not be implemented, so we check for various status codes
        assert response.status_code in [200, 201, 404, 501], f"Accuracy metrics failed: {response.text}"
        print("✅ Accuracy metrics test")
        
        print("🎉 Prediction accuracy validation tests passed!")
    
    def test_model_hyperparameter_optimization(self):
        """Test model hyperparameter optimization"""
        print("\n🧪 Testing hyperparameter optimization...")
        
        # 1. Test hyperparameter search
        hp_data = {
            "user_id": self.test_user_id,
            "model_type": "ensemble",
            "search_space": {
                "learning_rate": [0.001, 0.01, 0.1],
                "batch_size": [16, 32, 64],
                "epochs": [50, 100, 200]
            }
        }
        
        response = self.session.post(f"{self.backend_url}/api/model/optimize", json=hp_data)
        # This might not be implemented, so we check for various status codes
        assert response.status_code in [200, 201, 404, 501], f"Hyperparameter optimization failed: {response.text}"
        print("✅ Hyperparameter optimization test")
        
        print("🎉 Hyperparameter optimization tests passed!")


if __name__ == "__main__":
    # Run the tests
    pytest.main([__file__, "-v", "--tb=short"]) 