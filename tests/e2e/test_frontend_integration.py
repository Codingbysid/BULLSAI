#!/usr/bin/env python3
"""
Frontend Integration E2E Tests
Tests frontend-backend integration and UI workflows
"""

import os
import sys
import pytest
import requests
import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List
import subprocess
import threading

# Add parent directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

class TestFrontendIntegration:
    """Test frontend-backend integration"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test environment"""
        self.backend_url = "http://localhost:5001"
        self.frontend_url = "http://localhost:3000"
        self.session = requests.Session()
        self.test_user_id = f"frontend_user_{int(time.time())}"
    
    def test_frontend_backend_communication(self):
        """Test frontend-backend communication"""
        print("\n🧪 Testing frontend-backend communication...")
        
        # Test API endpoints that frontend would call
        endpoints = [
            "/api/health",
            "/api/model/status",
            "/api/stocks/available",
            "/api/analysis/supported-tickers"
        ]
        
        for endpoint in endpoints:
            response = self.session.get(f"{self.backend_url}{endpoint}")
            assert response.status_code == 200, f"Endpoint {endpoint} failed: {response.text}"
            print(f"✅ {endpoint} endpoint working")
        
        print("🎉 Frontend-backend communication tests passed!")
    
    def test_dashboard_data_flow(self):
        """Test dashboard data flow"""
        print("\n🧪 Testing dashboard data flow...")
        
        # 1. Get user profile
        profile_data = {
            "user_id": self.test_user_id,
            "name": "Dashboard User",
            "email": "dashboard@example.com",
            "risk_tolerance": "moderate",
            "investment_goals": ["growth"],
            "preferred_sectors": ["technology"]
        }
        
        response = self.session.post(f"{self.backend_url}/api/profile", json=profile_data)
        assert response.status_code in [200, 201], f"Profile creation failed: {response.text}"
        
        # 2. Get portfolio data (dashboard would display this)
        response = self.session.get(f"{self.backend_url}/api/portfolio/{self.test_user_id}")
        assert response.status_code == 200, f"Portfolio data failed: {response.text}"
        portfolio = response.json()
        
        # Verify dashboard-required fields
        required_fields = ['total_value', 'cash', 'invested', 'positions']
        for field in required_fields:
            assert field in portfolio['data'], f"Dashboard missing field: {field}"
        
        # 3. Get model status (dashboard would show this)
        response = self.session.get(f"{self.backend_url}/api/model/status")
        assert response.status_code == 200, f"Model status failed: {response.text}"
        model_status = response.json()
        
        # Verify model status structure
        assert 'data' in model_status, "Invalid model status response"
        assert 'models' in model_status['data'], "Missing models in status"
        
        print("🎉 Dashboard data flow tests passed!")
    
    def test_portfolio_page_integration(self):
        """Test portfolio page integration"""
        print("\n🧪 Testing portfolio page integration...")
        
        # 1. Create test portfolio
        portfolio_data = {
            "user_id": self.test_user_id,
            "cash": 15000.0,
            "positions": [
                {"ticker": "AAPL", "shares": 10, "avg_price": 150.0},
                {"ticker": "MSFT", "shares": 5, "avg_price": 300.0}
            ]
        }
        
        # 2. Get portfolio overview
        response = self.session.get(f"{self.backend_url}/api/portfolio/{self.test_user_id}")
        assert response.status_code == 200, f"Portfolio overview failed: {response.text}"
        
        # 3. Get portfolio positions
        response = self.session.get(f"{self.backend_url}/api/portfolio/{self.test_user_id}/positions")
        assert response.status_code == 200, f"Portfolio positions failed: {response.text}"
        
        # 4. Get portfolio performance
        response = self.session.get(f"{self.backend_url}/api/portfolio/{self.test_user_id}/performance")
        assert response.status_code == 200, f"Portfolio performance failed: {response.text}"
        
        # 5. Record a trade (portfolio page would allow this)
        trade_data = {
            "user_id": self.test_user_id,
            "ticker": "TSLA",
            "action": "buy",
            "quantity": 3,
            "price": 250.0,
            "user_notes": "Portfolio page test trade"
        }
        
        response = self.session.post(f"{self.backend_url}/api/trade/record", json=trade_data)
        assert response.status_code == 200, f"Trade recording failed: {response.text}"
        
        print("🎉 Portfolio page integration tests passed!")
    
    def test_algorithm_page_integration(self):
        """Test algorithm/analysis page integration"""
        print("\n🧪 Testing algorithm page integration...")
        
        # 1. Get available stocks for analysis
        response = self.session.get(f"{self.backend_url}/api/stocks/available")
        assert response.status_code == 200, f"Available stocks failed: {response.text}"
        
        # 2. Get individual stock analysis
        test_tickers = ["AAPL", "MSFT", "TSLA"]
        for ticker in test_tickers:
            response = self.session.get(f"{self.backend_url}/api/analysis/{ticker}")
            assert response.status_code == 200, f"Stock analysis failed for {ticker}: {response.text}"
            
            analysis = response.json()
            assert 'data' in analysis, f"Invalid analysis response for {ticker}"
            assert 'recommendation' in analysis['data'], f"Missing recommendation for {ticker}"
        
        # 3. Generate recommendations
        recommendation_data = {
            "tickers": test_tickers,
            "user_id": self.test_user_id,
            "analysis_type": "comprehensive"
        }
        
        response = self.session.post(f"{self.backend_url}/api/recommendations/generate", json=recommendation_data)
        assert response.status_code == 200, f"Recommendation generation failed: {response.text}"
        
        # 4. Get technical indicators
        for ticker in test_tickers:
            response = self.session.get(f"{self.backend_url}/api/stocks/{ticker}/indicators")
            assert response.status_code == 200, f"Technical indicators failed for {ticker}: {response.text}"
        
        print("🎉 Algorithm page integration tests passed!")
    
    def test_setup_page_integration(self):
        """Test setup/profile page integration"""
        print("\n🧪 Testing setup page integration...")
        
        # 1. Create user profile
        profile_data = {
            "user_id": self.test_user_id,
            "name": "Setup Test User",
            "email": "setup@example.com",
            "risk_tolerance": "aggressive",
            "investment_goals": ["growth", "income"],
            "preferred_sectors": ["technology", "healthcare", "finance"],
            "initial_capital": 20000.0
        }
        
        response = self.session.post(f"{self.backend_url}/api/profile", json=profile_data)
        assert response.status_code in [200, 201], f"Profile creation failed: {response.text}"
        
        # 2. Get user profile
        response = self.session.get(f"{self.backend_url}/api/profile/{self.test_user_id}")
        assert response.status_code == 200, f"Profile retrieval failed: {response.text}"
        
        profile = response.json()
        assert profile['data']['user_id'] == self.test_user_id
        assert profile['data']['risk_tolerance'] == "aggressive"
        
        # 3. Update user profile
        updated_profile = {
            "user_id": self.test_user_id,
            "name": "Updated Setup User",
            "email": "updated@example.com",
            "risk_tolerance": "moderate",
            "investment_goals": ["growth"],
            "preferred_sectors": ["technology"],
            "initial_capital": 25000.0
        }
        
        response = self.session.put(f"{self.backend_url}/api/profile", json=updated_profile)
        assert response.status_code == 200, f"Profile update failed: {response.text}"
        
        # 4. Verify updated profile
        response = self.session.get(f"{self.backend_url}/api/profile/{self.test_user_id}")
        assert response.status_code == 200, f"Updated profile retrieval failed: {response.text}"
        
        updated_profile_data = response.json()['data']
        assert updated_profile_data['risk_tolerance'] == "moderate"
        assert updated_profile_data['name'] == "Updated Setup User"
        
        print("🎉 Setup page integration tests passed!")
    
    def test_real_time_updates(self):
        """Test real-time update functionality"""
        print("\n🧪 Testing real-time updates...")
        
        # Note: This would typically test WebSocket connections
        # For now, we'll test the endpoints that would be called for real-time updates
        
        # 1. Get real-time stock quotes
        test_tickers = ["AAPL", "MSFT", "TSLA"]
        for ticker in test_tickers:
            response = self.session.get(f"{self.backend_url}/api/stocks/{ticker}/quote")
            assert response.status_code == 200, f"Real-time quote failed for {ticker}: {response.text}"
            
            quote = response.json()
            assert 'data' in quote, f"Invalid quote response for {ticker}"
            assert 'price' in quote['data'], f"Missing price in quote for {ticker}"
        
        # 2. Get portfolio updates
        response = self.session.get(f"{self.backend_url}/api/portfolio/{self.test_user_id}")
        assert response.status_code == 200, f"Portfolio update failed: {response.text}"
        
        # 3. Get model status updates
        response = self.session.get(f"{self.backend_url}/api/model/status")
        assert response.status_code == 200, f"Model status update failed: {response.text}"
        
        print("🎉 Real-time updates tests passed!")
    
    def test_error_handling_integration(self):
        """Test error handling in frontend integration"""
        print("\n🧪 Testing error handling integration...")
        
        # 1. Test invalid API calls
        invalid_requests = [
            ("GET", "/api/portfolio/invalid_user"),
            ("GET", "/api/stocks/INVALID_TICKER/quote"),
            ("POST", "/api/trade/record", {"invalid": "data"}),
            ("GET", "/api/analysis/INVALID_TICKER")
        ]
        
        for method, endpoint, *data in invalid_requests:
            if method == "GET":
                response = self.session.get(f"{self.backend_url}{endpoint}")
            elif method == "POST":
                response = self.session.post(f"{self.backend_url}{endpoint}", json=data[0])
            
            # Should handle errors gracefully
            assert response.status_code in [200, 400, 404, 422], f"Error handling failed for {endpoint}"
        
        # 2. Test malformed JSON
        response = self.session.post(f"{self.backend_url}/api/trade/record", 
                                   data="invalid json", 
                                   headers={"Content-Type": "application/json"})
        assert response.status_code in [200, 400, 422], "Malformed JSON not handled"
        
        print("🎉 Error handling integration tests passed!")
    
    def test_data_consistency_across_pages(self):
        """Test data consistency across different pages"""
        print("\n🧪 Testing data consistency across pages...")
        
        # 1. Create consistent test data
        user_id = f"consistency_user_{int(time.time())}"
        
        profile_data = {
            "user_id": user_id,
            "name": "Consistency User",
            "email": "consistency@example.com",
            "risk_tolerance": "moderate",
            "investment_goals": ["growth"],
            "preferred_sectors": ["technology"]
        }
        
        response = self.session.post(f"{self.backend_url}/api/profile", json=profile_data)
        assert response.status_code in [200, 201], f"Profile creation failed: {response.text}"
        
        # 2. Record a trade
        trade_data = {
            "user_id": user_id,
            "ticker": "AAPL",
            "action": "buy",
            "quantity": 5,
            "price": 155.0,
            "user_notes": "Consistency test trade"
        }
        
        response = self.session.post(f"{self.backend_url}/api/trade/record", json=trade_data)
        assert response.status_code == 200, f"Trade recording failed: {response.text}"
        
        # 3. Verify data consistency across endpoints
        endpoints_to_check = [
            f"/api/portfolio/{user_id}",
            f"/api/portfolio/{user_id}/positions",
            f"/api/portfolio/{user_id}/performance"
        ]
        
        for endpoint in endpoints_to_check:
            response = self.session.get(f"{self.backend_url}{endpoint}")
            assert response.status_code == 200, f"Consistency check failed for {endpoint}: {response.text}"
            
            data = response.json()
            assert 'data' in data, f"Invalid response structure for {endpoint}"
        
        print("🎉 Data consistency tests passed!")
    
    def test_performance_under_load(self):
        """Test performance under load for frontend integration"""
        print("\n🧪 Testing performance under load...")
        
        import concurrent.futures
        import threading
        
        def simulate_user_session(user_id):
            """Simulate a user session"""
            session = requests.Session()
            
            # Simulate typical user workflow
            steps = [
                ("GET", f"/api/health"),
                ("GET", f"/api/portfolio/{user_id}"),
                ("GET", "/api/stocks/available"),
                ("GET", "/api/analysis/AAPL"),
                ("POST", "/api/recommendations/generate", {"ticker": "AAPL", "user_id": user_id})
            ]
            
            for method, endpoint, *data in steps:
                if method == "GET":
                    response = session.get(f"{self.backend_url}{endpoint}")
                elif method == "POST":
                    response = session.post(f"{self.backend_url}{endpoint}", json=data[0])
                
                if response.status_code != 200:
                    return False
            
            return True
        
        # Test with multiple concurrent users
        user_ids = [f"load_user_{i}_{int(time.time())}" for i in range(5)]
        
        # Create user profiles first
        for user_id in user_ids:
            profile_data = {
                "user_id": user_id,
                "name": f"Load User {user_id}",
                "email": f"load{i}@example.com",
                "risk_tolerance": "moderate",
                "investment_goals": ["growth"],
                "preferred_sectors": ["technology"]
            }
            
            response = self.session.post(f"{self.backend_url}/api/profile", json=profile_data)
            assert response.status_code in [200, 201], f"Profile creation failed for {user_id}"
        
        # Run concurrent user sessions
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            futures = [executor.submit(simulate_user_session, user_id) for user_id in user_ids]
            results = [future.result() for future in futures]
        
        success_rate = sum(results) / len(results)
        assert success_rate >= 0.8, f"Load test success rate too low: {success_rate}"
        print(f"✅ Load test passed (success rate: {success_rate:.2%})")
        
        print("🎉 Performance under load tests passed!")


class TestUserInterfaceWorkflows:
    """Test specific UI workflows"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test environment"""
        self.backend_url = "http://localhost:5001"
        self.session = requests.Session()
        self.test_user_id = f"ui_user_{int(time.time())}"
    
    def test_dashboard_workflow(self):
        """Test complete dashboard workflow"""
        print("\n🧪 Testing dashboard workflow...")
        
        # 1. User lands on dashboard
        response = self.session.get(f"{self.backend_url}/api/health")
        assert response.status_code == 200, "Dashboard health check failed"
        
        # 2. Dashboard loads user data
        response = self.session.get(f"{self.backend_url}/api/portfolio/{self.test_user_id}")
        assert response.status_code == 200, "Dashboard portfolio load failed"
        
        # 3. Dashboard shows model status
        response = self.session.get(f"{self.backend_url}/api/model/status")
        assert response.status_code == 200, "Dashboard model status failed"
        
        # 4. Dashboard shows recent activity
        # (This would typically be trade history or recommendations)
        
        print("🎉 Dashboard workflow tests passed!")
    
    def test_portfolio_management_workflow(self):
        """Test portfolio management workflow"""
        print("\n🧪 Testing portfolio management workflow...")
        
        # 1. User views portfolio
        response = self.session.get(f"{self.backend_url}/api/portfolio/{self.test_user_id}")
        assert response.status_code == 200, "Portfolio view failed"
        
        # 2. User analyzes a position
        response = self.session.get(f"{self.backend_url}/api/analysis/AAPL")
        assert response.status_code == 200, "Position analysis failed"
        
        # 3. User makes a trade
        trade_data = {
            "user_id": self.test_user_id,
            "ticker": "AAPL",
            "action": "buy",
            "quantity": 3,
            "price": 155.0,
            "user_notes": "Portfolio management test"
        }
        
        response = self.session.post(f"{self.backend_url}/api/trade/record", json=trade_data)
        assert response.status_code == 200, "Trade execution failed"
        
        # 4. User views updated portfolio
        response = self.session.get(f"{self.backend_url}/api/portfolio/{self.test_user_id}")
        assert response.status_code == 200, "Updated portfolio view failed"
        
        print("🎉 Portfolio management workflow tests passed!")
    
    def test_analysis_workflow(self):
        """Test analysis workflow"""
        print("\n🧪 Testing analysis workflow...")
        
        # 1. User searches for a stock
        response = self.session.get(f"{self.backend_url}/api/stocks/available")
        assert response.status_code == 200, "Stock search failed"
        
        # 2. User gets detailed analysis
        response = self.session.get(f"{self.backend_url}/api/analysis/AAPL")
        assert response.status_code == 200, "Detailed analysis failed"
        
        # 3. User gets technical indicators
        response = self.session.get(f"{self.backend_url}/api/stocks/AAPL/indicators")
        assert response.status_code == 200, "Technical indicators failed"
        
        # 4. User gets AI recommendation
        recommendation_data = {
            "ticker": "AAPL",
            "user_id": self.test_user_id,
            "analysis_type": "comprehensive"
        }
        
        response = self.session.post(f"{self.backend_url}/api/recommendations/generate", json=recommendation_data)
        assert response.status_code == 200, "AI recommendation failed"
        
        print("🎉 Analysis workflow tests passed!")
    
    def test_settings_workflow(self):
        """Test settings/profile workflow"""
        print("\n🧪 Testing settings workflow...")
        
        # 1. User views current profile
        response = self.session.get(f"{self.backend_url}/api/profile/{self.test_user_id}")
        # This might return 404 for new user, which is OK
        
        # 2. User creates/updates profile
        profile_data = {
            "user_id": self.test_user_id,
            "name": "Settings User",
            "email": "settings@example.com",
            "risk_tolerance": "conservative",
            "investment_goals": ["preservation"],
            "preferred_sectors": ["utilities"]
        }
        
        response = self.session.post(f"{self.backend_url}/api/profile", json=profile_data)
        assert response.status_code in [200, 201], "Profile creation failed"
        
        # 3. User updates preferences
        updated_profile = profile_data.copy()
        updated_profile["risk_tolerance"] = "moderate"
        updated_profile["investment_goals"] = ["growth"]
        
        response = self.session.put(f"{self.backend_url}/api/profile", json=updated_profile)
        assert response.status_code == 200, "Profile update failed"
        
        # 4. User verifies changes
        response = self.session.get(f"{self.backend_url}/api/profile/{self.test_user_id}")
        assert response.status_code == 200, "Profile verification failed"
        
        profile = response.json()['data']
        assert profile['risk_tolerance'] == "moderate", "Profile update not reflected"
        
        print("🎉 Settings workflow tests passed!")


if __name__ == "__main__":
    # Run the tests
    pytest.main([__file__, "-v", "--tb=short"]) 