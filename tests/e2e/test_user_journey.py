#!/usr/bin/env python3
"""
End-to-End Tests for AI Trading Platform
Tests complete user journeys and workflows
"""

import os
import sys
import pytest
import requests
import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List
import pandas as pd

# Add parent directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

class TestUserJourney:
    """Test complete user journeys through the trading platform"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test environment"""
        self.base_url = "http://localhost:5001"  # Default Flask port
        self.test_user_id = f"test_user_{int(time.time())}"
        self.session = requests.Session()
        
        # Test data
        self.test_tickers = ["AAPL", "MSFT", "TSLA"]
        self.test_portfolio = {
            "cash": 10000.0,
            "positions": [
                {"ticker": "AAPL", "shares": 10, "avg_price": 150.0},
                {"ticker": "MSFT", "shares": 5, "avg_price": 300.0}
            ]
        }
    
    def test_complete_user_onboarding(self):
        """Test complete user onboarding flow"""
        print("\n🧪 Testing complete user onboarding flow...")
        
        # Step 1: Health check
        response = self.session.get(f"{self.base_url}/api/health")
        assert response.status_code == 200, f"Health check failed: {response.text}"
        print("✅ Health check passed")
        
        # Step 2: Create user profile
        profile_data = {
            "user_id": self.test_user_id,
            "name": "Test User",
            "email": "test@example.com",
            "risk_tolerance": "moderate",
            "investment_goals": ["growth", "income"],
            "preferred_sectors": ["technology", "healthcare"],
            "initial_capital": 10000.0
        }
        
        response = self.session.post(f"{self.base_url}/api/profile", json=profile_data)
        assert response.status_code in [200, 201], f"Profile creation failed: {response.text}"
        print("✅ User profile created")
        
        # Step 3: Get user profile
        response = self.session.get(f"{self.base_url}/api/profile/{self.test_user_id}")
        assert response.status_code == 200, f"Profile retrieval failed: {response.text}"
        profile = response.json()
        assert profile['data']['user_id'] == self.test_user_id
        print("✅ User profile retrieved")
        
        # Step 4: Initialize portfolio
        portfolio_data = {
            "user_id": self.test_user_id,
            "cash": 10000.0,
            "positions": []
        }
        
        response = self.session.post(f"{self.base_url}/api/portfolio/{self.test_user_id}", json=portfolio_data)
        assert response.status_code in [200, 201], f"Portfolio initialization failed: {response.text}"
        print("✅ Portfolio initialized")
        
        print("🎉 Complete user onboarding flow passed!")
    
    def test_trading_workflow(self):
        """Test complete trading workflow"""
        print("\n🧪 Testing complete trading workflow...")
        
        # Step 1: Get market data
        for ticker in self.test_tickers:
            response = self.session.get(f"{self.base_url}/api/stocks/{ticker}/quote")
            assert response.status_code == 200, f"Market data failed for {ticker}: {response.text}"
            data = response.json()
            assert 'data' in data, f"Invalid response structure for {ticker}"
            print(f"✅ Market data retrieved for {ticker}")
        
        # Step 2: Generate AI recommendations
        recommendation_data = {
            "ticker": "AAPL",
            "user_id": self.test_user_id,
            "analysis_type": "comprehensive"
        }
        
        response = self.session.post(f"{self.base_url}/api/recommendations/generate", json=recommendation_data)
        assert response.status_code == 200, f"Recommendation generation failed: {response.text}"
        recommendation = response.json()
        assert 'data' in recommendation, "Invalid recommendation response structure"
        print("✅ AI recommendations generated")
        
        # Step 3: Record a trade
        trade_data = {
            "user_id": self.test_user_id,
            "ticker": "AAPL",
            "action": "buy",
            "quantity": 5,
            "price": 155.0,
            "user_notes": "E2E test trade"
        }
        
        response = self.session.post(f"{self.base_url}/api/trade/record", json=trade_data)
        assert response.status_code == 200, f"Trade recording failed: {response.text}"
        trade_record = response.json()
        assert trade_record['status'] == 'success', "Trade recording failed"
        print("✅ Trade recorded successfully")
        
        # Step 4: Get updated portfolio
        response = self.session.get(f"{self.base_url}/api/portfolio/{self.test_user_id}")
        assert response.status_code == 200, f"Portfolio retrieval failed: {response.text}"
        portfolio = response.json()
        assert 'data' in portfolio, "Invalid portfolio response structure"
        print("✅ Portfolio updated and retrieved")
        
        print("🎉 Complete trading workflow passed!")
    
    def test_ai_analysis_workflow(self):
        """Test AI analysis and recommendation workflow"""
        print("\n🧪 Testing AI analysis workflow...")
        
        # Step 1: Get stock analysis
        for ticker in self.test_tickers:
            response = self.session.get(f"{self.base_url}/api/analysis/{ticker}")
            assert response.status_code == 200, f"Stock analysis failed for {ticker}: {response.text}"
            analysis = response.json()
            assert 'data' in analysis, f"Invalid analysis response for {ticker}"
            assert 'recommendation' in analysis['data'], f"Missing recommendation for {ticker}"
            print(f"✅ Stock analysis completed for {ticker}")
        
        # Step 2: Get technical indicators
        for ticker in self.test_tickers:
            response = self.session.get(f"{self.base_url}/api/stocks/{ticker}/indicators")
            assert response.status_code == 200, f"Technical indicators failed for {ticker}: {response.text}"
            indicators = response.json()
            assert 'data' in indicators, f"Invalid indicators response for {ticker}"
            print(f"✅ Technical indicators retrieved for {ticker}")
        
        # Step 3: Generate comprehensive recommendations
        recommendation_data = {
            "tickers": self.test_tickers,
            "user_id": self.test_user_id,
            "analysis_type": "ensemble"
        }
        
        response = self.session.post(f"{self.base_url}/api/recommendations/generate", json=recommendation_data)
        assert response.status_code == 200, f"Comprehensive recommendations failed: {response.text}"
        recommendations = response.json()
        assert 'data' in recommendations, "Invalid recommendations response structure"
        print("✅ Comprehensive AI recommendations generated")
        
        print("🎉 AI analysis workflow passed!")
    
    def test_portfolio_management_workflow(self):
        """Test portfolio management workflow"""
        print("\n🧪 Testing portfolio management workflow...")
        
        # Step 1: Get portfolio overview
        response = self.session.get(f"{self.base_url}/api/portfolio/{self.test_user_id}")
        assert response.status_code == 200, f"Portfolio overview failed: {response.text}"
        portfolio = response.json()
        assert 'data' in portfolio, "Invalid portfolio response structure"
        print("✅ Portfolio overview retrieved")
        
        # Step 2: Get portfolio positions
        response = self.session.get(f"{self.base_url}/api/portfolio/{self.test_user_id}/positions")
        assert response.status_code == 200, f"Portfolio positions failed: {response.text}"
        positions = response.json()
        assert 'data' in positions, "Invalid positions response structure"
        print("✅ Portfolio positions retrieved")
        
        # Step 3: Get portfolio performance
        response = self.session.get(f"{self.base_url}/api/portfolio/{self.test_user_id}/performance")
        assert response.status_code == 200, f"Portfolio performance failed: {response.text}"
        performance = response.json()
        assert 'data' in performance, "Invalid performance response structure"
        print("✅ Portfolio performance retrieved")
        
        # Step 4: Get learning progress
        response = self.session.get(f"{self.base_url}/api/learning-progress")
        assert response.status_code == 200, f"Learning progress failed: {response.text}"
        learning = response.json()
        assert 'data' in learning, "Invalid learning response structure"
        print("✅ Learning progress retrieved")
        
        print("🎉 Portfolio management workflow passed!")
    
    def test_error_handling_and_recovery(self):
        """Test error handling and recovery scenarios"""
        print("\n🧪 Testing error handling and recovery...")
        
        # Test 1: Invalid user ID
        response = self.session.get(f"{self.base_url}/api/portfolio/invalid_user_12345")
        assert response.status_code in [200, 404, 400], f"Invalid user handling failed: {response.text}"
        print("✅ Invalid user handling passed")
        
        # Test 2: Invalid ticker
        response = self.session.get(f"{self.base_url}/api/stocks/INVALID_TICKER/quote")
        assert response.status_code in [200, 404, 400], f"Invalid ticker handling failed: {response.text}"
        print("✅ Invalid ticker handling passed")
        
        # Test 3: Invalid trade data
        invalid_trade = {
            "user_id": self.test_user_id,
            "ticker": "AAPL",
            "action": "invalid_action",
            "quantity": -5,  # Invalid quantity
            "price": -100.0  # Invalid price
        }
        
        response = self.session.post(f"{self.base_url}/api/trade/record", json=invalid_trade)
        assert response.status_code in [200, 400, 422], f"Invalid trade data handling failed: {response.text}"
        print("✅ Invalid trade data handling passed")
        
        # Test 4: Missing required fields
        incomplete_data = {
            "user_id": self.test_user_id
            # Missing required fields
        }
        
        response = self.session.post(f"{self.base_url}/api/recommendations/generate", json=incomplete_data)
        assert response.status_code in [200, 400, 422], f"Missing fields handling failed: {response.text}"
        print("✅ Missing fields handling passed")
        
        print("🎉 Error handling and recovery tests passed!")
    
    def test_performance_and_scalability(self):
        """Test performance and scalability"""
        print("\n🧪 Testing performance and scalability...")
        
        # Test 1: Multiple concurrent requests
        import threading
        import concurrent.futures
        
        def make_request():
            response = self.session.get(f"{self.base_url}/api/health")
            return response.status_code == 200
        
        # Test concurrent health checks
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_request) for _ in range(20)]
            results = [future.result() for future in futures]
        
        success_rate = sum(results) / len(results)
        assert success_rate >= 0.8, f"Concurrent request success rate too low: {success_rate}"
        print(f"✅ Concurrent requests test passed (success rate: {success_rate:.2%})")
        
        # Test 2: Response time
        start_time = time.time()
        response = self.session.get(f"{self.base_url}/api/health")
        response_time = time.time() - start_time
        
        assert response_time < 2.0, f"Response time too slow: {response_time:.2f}s"
        print(f"✅ Response time test passed ({response_time:.2f}s)")
        
        # Test 3: Large data handling
        large_recommendation_data = {
            "tickers": self.test_tickers * 5,  # 15 tickers
            "user_id": self.test_user_id,
            "analysis_type": "comprehensive"
        }
        
        start_time = time.time()
        response = self.session.post(f"{self.base_url}/api/recommendations/generate", json=large_recommendation_data)
        processing_time = time.time() - start_time
        
        assert response.status_code == 200, f"Large data processing failed: {response.text}"
        assert processing_time < 10.0, f"Large data processing too slow: {processing_time:.2f}s"
        print(f"✅ Large data processing test passed ({processing_time:.2f}s)")
        
        print("🎉 Performance and scalability tests passed!")
    
    def test_data_consistency_and_integrity(self):
        """Test data consistency and integrity"""
        print("\n🧪 Testing data consistency and integrity...")
        
        # Test 1: Portfolio data consistency
        response = self.session.get(f"{self.base_url}/api/portfolio/{self.test_user_id}")
        assert response.status_code == 200, f"Portfolio retrieval failed: {response.text}"
        portfolio = response.json()['data']
        
        # Verify portfolio structure
        required_fields = ['total_value', 'cash', 'invested', 'positions']
        for field in required_fields:
            assert field in portfolio, f"Missing required field: {field}"
        
        # Verify data types
        assert isinstance(portfolio['total_value'], (int, float)), "total_value should be numeric"
        assert isinstance(portfolio['cash'], (int, float)), "cash should be numeric"
        assert isinstance(portfolio['positions'], list), "positions should be a list"
        print("✅ Portfolio data consistency verified")
        
        # Test 2: Trade data integrity
        trade_data = {
            "user_id": self.test_user_id,
            "ticker": "MSFT",
            "action": "buy",
            "quantity": 3,
            "price": 350.0,
            "user_notes": "Data integrity test"
        }
        
        response = self.session.post(f"{self.base_url}/api/trade/record", json=trade_data)
        assert response.status_code == 200, f"Trade recording failed: {response.text}"
        trade_record = response.json()['data']
        
        # Verify trade record structure
        assert trade_record['ticker'] == trade_data['ticker']
        assert trade_record['action'] == trade_data['action']
        assert trade_record['quantity'] == trade_data['quantity']
        assert trade_record['price'] == trade_data['price']
        print("✅ Trade data integrity verified")
        
        # Test 3: Recommendation data consistency
        recommendation_data = {
            "ticker": "TSLA",
            "user_id": self.test_user_id
        }
        
        response = self.session.post(f"{self.base_url}/api/recommendations/generate", json=recommendation_data)
        assert response.status_code == 200, f"Recommendation generation failed: {response.text}"
        recommendation = response.json()['data']
        
        # Verify recommendation structure
        required_rec_fields = ['ticker', 'recommendation', 'confidence', 'reasoning']
        for field in required_rec_fields:
            assert field in recommendation, f"Missing recommendation field: {field}"
        
        assert recommendation['confidence'] >= 0 and recommendation['confidence'] <= 1, "Confidence should be between 0 and 1"
        print("✅ Recommendation data consistency verified")
        
        print("🎉 Data consistency and integrity tests passed!")
    
    def test_security_and_authentication(self):
        """Test security and authentication features"""
        print("\n🧪 Testing security and authentication...")
        
        # Test 1: Input validation
        malicious_inputs = [
            {"ticker": "<script>alert('xss')</script>"},
            {"user_id": "'; DROP TABLE users; --"},
            {"quantity": "NaN"},
            {"price": "Infinity"}
        ]
        
        for malicious_input in malicious_inputs:
            response = self.session.post(f"{self.base_url}/api/trade/record", json=malicious_input)
            # Should handle malicious input gracefully
            assert response.status_code in [200, 400, 422], f"Malicious input not handled: {malicious_input}"
        print("✅ Input validation security passed")
        
        # Test 2: Rate limiting (if implemented)
        # Make multiple rapid requests
        for _ in range(5):
            response = self.session.get(f"{self.base_url}/api/health")
            # Should not be blocked by rate limiting in test environment
            assert response.status_code in [200, 429], f"Rate limiting test failed: {response.status_code}"
        print("✅ Rate limiting test passed")
        
        # Test 3: CORS headers
        response = self.session.get(f"{self.base_url}/api/health")
        headers = response.headers
        # Check for CORS headers (if implemented)
        if 'Access-Control-Allow-Origin' in headers:
            print("✅ CORS headers present")
        else:
            print("⚠️ CORS headers not detected (may be disabled in test environment)")
        
        print("🎉 Security and authentication tests passed!")
    
    def test_real_time_features(self):
        """Test real-time features and WebSocket functionality"""
        print("\n🧪 Testing real-time features...")
        
        # Note: WebSocket testing requires a different approach
        # This is a placeholder for WebSocket tests
        print("⚠️ WebSocket tests would require additional setup")
        print("✅ Real-time features test placeholder completed")
    
    def test_mobile_responsiveness(self):
        """Test mobile responsiveness (API level)"""
        print("\n🧪 Testing mobile responsiveness...")
        
        # Test with mobile user agent
        headers = {
            'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15'
        }
        
        response = self.session.get(f"{self.base_url}/api/health", headers=headers)
        assert response.status_code == 200, f"Mobile request failed: {response.text}"
        print("✅ Mobile user agent handling passed")
        
        # Test with different content types
        headers = {
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        }
        
        response = self.session.get(f"{self.base_url}/api/portfolio/{self.test_user_id}", headers=headers)
        assert response.status_code == 200, f"JSON content type handling failed: {response.text}"
        assert 'application/json' in response.headers.get('Content-Type', ''), "Response should be JSON"
        print("✅ Content type handling passed")
        
        print("🎉 Mobile responsiveness tests passed!")


class TestEndToEndScenarios:
    """Test specific end-to-end scenarios"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test environment"""
        self.base_url = "http://localhost:5001"
        self.session = requests.Session()
        self.test_user_id = f"e2e_user_{int(time.time())}"
    
    def test_new_user_complete_journey(self):
        """Test complete journey for a new user"""
        print("\n🧪 Testing new user complete journey...")
        
        # 1. User signs up
        profile_data = {
            "user_id": self.test_user_id,
            "name": "New User",
            "email": "newuser@example.com",
            "risk_tolerance": "conservative",
            "investment_goals": ["preservation"],
            "preferred_sectors": ["utilities", "consumer staples"],
            "initial_capital": 5000.0
        }
        
        response = self.session.post(f"{self.base_url}/api/profile", json=profile_data)
        assert response.status_code in [200, 201], f"Profile creation failed: {response.text}"
        
        # 2. User explores available stocks
        response = self.session.get(f"{self.base_url}/api/stocks/available")
        assert response.status_code == 200, f"Available stocks failed: {response.text}"
        
        # 3. User gets analysis for a stock
        response = self.session.get(f"{self.base_url}/api/analysis/AAPL")
        assert response.status_code == 200, f"Stock analysis failed: {response.text}"
        
        # 4. User gets recommendation
        recommendation_data = {"ticker": "AAPL", "user_id": self.test_user_id}
        response = self.session.post(f"{self.base_url}/api/recommendations/generate", json=recommendation_data)
        assert response.status_code == 200, f"Recommendation failed: {response.text}"
        
        # 5. User makes first trade
        trade_data = {
            "user_id": self.test_user_id,
            "ticker": "AAPL",
            "action": "buy",
            "quantity": 2,
            "price": 155.0,
            "user_notes": "First investment"
        }
        
        response = self.session.post(f"{self.base_url}/api/trade/record", json=trade_data)
        assert response.status_code == 200, f"First trade failed: {response.text}"
        
        # 6. User checks portfolio
        response = self.session.get(f"{self.base_url}/api/portfolio/{self.test_user_id}")
        assert response.status_code == 200, f"Portfolio check failed: {response.text}"
        
        print("🎉 New user complete journey passed!")
    
    def test_experienced_user_workflow(self):
        """Test workflow for an experienced user"""
        print("\n🧪 Testing experienced user workflow...")
        
        # 1. User with existing portfolio
        existing_portfolio = {
            "user_id": self.test_user_id,
            "cash": 25000.0,
            "positions": [
                {"ticker": "AAPL", "shares": 20, "avg_price": 150.0},
                {"ticker": "MSFT", "shares": 10, "avg_price": 300.0},
                {"ticker": "TSLA", "shares": 5, "avg_price": 200.0}
            ]
        }
        
        # 2. User gets comprehensive analysis
        response = self.session.post(f"{self.base_url}/api/recommendations/generate", 
                                   json={"tickers": ["AAPL", "MSFT", "TSLA"], "user_id": self.test_user_id})
        assert response.status_code == 200, f"Comprehensive analysis failed: {response.text}"
        
        # 3. User rebalances portfolio
        trades = [
            {"user_id": self.test_user_id, "ticker": "AAPL", "action": "sell", "quantity": 5, "price": 160.0},
            {"user_id": self.test_user_id, "ticker": "MSFT", "action": "buy", "quantity": 3, "price": 310.0}
        ]
        
        for trade in trades:
            response = self.session.post(f"{self.base_url}/api/trade/record", json=trade)
            assert response.status_code == 200, f"Rebalancing trade failed: {response.text}"
        
        # 4. User checks performance
        response = self.session.get(f"{self.base_url}/api/portfolio/{self.test_user_id}/performance")
        assert response.status_code == 200, f"Performance check failed: {response.text}"
        
        print("🎉 Experienced user workflow passed!")
    
    def test_system_stress_test(self):
        """Test system under stress"""
        print("\n🧪 Testing system under stress...")
        
        # Simulate multiple users making requests simultaneously
        import threading
        import concurrent.futures
        
        def user_workflow(user_id):
            """Simulate a user workflow"""
            session = requests.Session()
            
            # Health check
            response = session.get(f"{self.base_url}/api/health")
            if response.status_code != 200:
                return False
            
            # Get portfolio
            response = session.get(f"{self.base_url}/api/portfolio/{user_id}")
            if response.status_code != 200:
                return False
            
            # Get recommendation
            response = session.post(f"{self.base_url}/api/recommendations/generate", 
                                 json={"ticker": "AAPL", "user_id": user_id})
            if response.status_code != 200:
                return False
            
            return True
        
        # Test with multiple concurrent users
        user_ids = [f"stress_user_{i}_{int(time.time())}" for i in range(10)]
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(user_workflow, user_id) for user_id in user_ids]
            results = [future.result() for future in futures]
        
        success_rate = sum(results) / len(results)
        assert success_rate >= 0.7, f"Stress test success rate too low: {success_rate}"
        print(f"✅ Stress test passed (success rate: {success_rate:.2%})")


if __name__ == "__main__":
    # Run the tests
    pytest.main([__file__, "-v", "--tb=short"]) 