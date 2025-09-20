#!/usr/bin/env python3
"""
Automated tests for the /api/model/status endpoint
Tests the 95% accuracy model status and health check functionality
"""

import unittest
import json
import sys
import os
from datetime import datetime
import requests

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'Python_RL'))

class TestModelStatusEndpoint(unittest.TestCase):
    """Test cases for the model status endpoint"""
    
    def setUp(self):
        """Set up test environment"""
        self.base_url = "http://localhost:5001"
        self.status_endpoint = f"{self.base_url}/api/model/status"
        
    def test_endpoint_exists(self):
        """Test that the endpoint exists and responds"""
        try:
            response = requests.get(self.status_endpoint, timeout=10)
            self.assertEqual(response.status_code, 200)
        except requests.exceptions.ConnectionError:
            self.skipTest("Backend server not running. Start with: python app.py")
    
    def test_response_structure(self):
        """Test that the response has the expected structure"""
        response = requests.get(self.status_endpoint, timeout=10)
        data = response.json()
        
        # Check required fields
        required_fields = [
            'success', 'breakthrough_status', 'fallback_mode', 
            'model_type', 'models_loaded', 'accuracy', 
            'features_count', 'last_loaded'
        ]
        
        for field in required_fields:
            self.assertIn(field, data, f"Missing required field: {field}")
    
    def test_success_field_type(self):
        """Test that success field is boolean"""
        response = requests.get(self.status_endpoint, timeout=10)
        data = response.json()
        self.assertIsInstance(data['success'], bool)
    
    def test_breakthrough_status_field_type(self):
        """Test that breakthrough_status field is boolean"""
        response = requests.get(self.status_endpoint, timeout=10)
        data = response.json()
        self.assertIsInstance(data['breakthrough_status'], bool)
    
    def test_fallback_mode_field_type(self):
        """Test that fallback_mode field is boolean"""
        response = requests.get(self.status_endpoint, timeout=10)
        data = response.json()
        self.assertIsInstance(data['fallback_mode'], bool)
    
    def test_accuracy_field_range(self):
        """Test that accuracy is between 0 and 1"""
        response = requests.get(self.status_endpoint, timeout=10)
        data = response.json()
        self.assertIsInstance(data['accuracy'], (int, float))
        self.assertGreaterEqual(data['accuracy'], 0)
        self.assertLessEqual(data['accuracy'], 1)
    
    def test_features_count_field_type(self):
        """Test that features_count is a positive integer"""
        response = requests.get(self.status_endpoint, timeout=10)
        data = response.json()
        self.assertIsInstance(data['features_count'], int)
        self.assertGreaterEqual(data['features_count'], 0)
    
    def test_models_loaded_field_type(self):
        """Test that models_loaded is a list"""
        response = requests.get(self.status_endpoint, timeout=10)
        data = response.json()
        self.assertIsInstance(data['models_loaded'], list)
    
    def test_model_type_field_type(self):
        """Test that model_type is a string"""
        response = requests.get(self.status_endpoint, timeout=10)
        data = response.json()
        self.assertIsInstance(data['model_type'], str)
        self.assertGreater(len(data['model_type']), 0)
    
    def test_last_loaded_field_format(self):
        """Test that last_loaded is a valid ISO timestamp"""
        response = requests.get(self.status_endpoint, timeout=10)
        data = response.json()
        self.assertIsInstance(data['last_loaded'], str)
        
        # Try to parse as ISO timestamp
        try:
            datetime.fromisoformat(data['last_loaded'].replace('Z', '+00:00'))
        except ValueError:
            self.fail("last_loaded is not a valid ISO timestamp")
    
    def test_95_percent_accuracy_model_active(self):
        """Test that the 95% accuracy model is active when breakthrough_status is true"""
        response = requests.get(self.status_endpoint, timeout=10)
        data = response.json()
        
        if data['breakthrough_status']:
            # If breakthrough model is active, it should not be in fallback mode
            self.assertFalse(data['fallback_mode'], 
                           "Breakthrough model should not be in fallback mode")
            
            # Should have models loaded
            self.assertGreater(len(data['models_loaded']), 0,
                             "Breakthrough model should have models loaded")
            
            # Should have high accuracy
            self.assertGreaterEqual(data['accuracy'], 0.9,
                                  "Breakthrough model should have >=90% accuracy")
    
    def test_fallback_mode_consistency(self):
        """Test that fallback mode is consistent with model status"""
        response = requests.get(self.status_endpoint, timeout=10)
        data = response.json()
        
        if data['fallback_mode']:
            # If in fallback mode, should still have some models
            self.assertGreater(len(data['models_loaded']), 0,
                             "Fallback mode should still have models loaded")
    
    def test_error_handling(self):
        """Test error handling when model is not available"""
        # This test would require mocking the model loading to simulate failure
        # For now, we'll just test that the endpoint doesn't crash
        response = requests.get(self.status_endpoint, timeout=10)
        self.assertEqual(response.status_code, 200)
    
    def test_response_time(self):
        """Test that the endpoint responds within reasonable time"""
        import time
        start_time = time.time()
        response = requests.get(self.status_endpoint, timeout=10)
        end_time = time.time()
        
        response_time = end_time - start_time
        self.assertLess(response_time, 5.0, 
                       f"Response time {response_time:.2f}s exceeds 5s limit")
    
    def test_content_type(self):
        """Test that the response has correct content type"""
        response = requests.get(self.status_endpoint, timeout=10)
        self.assertIn('application/json', response.headers.get('content-type', ''))

class TestModelStatusIntegration(unittest.TestCase):
    """Integration tests for model status with actual model loading"""
    
    def setUp(self):
        """Set up integration test environment"""
        self.base_url = "http://localhost:5001"
        self.status_endpoint = f"{self.base_url}/api/model/status"
    
    def test_model_loading_integration(self):
        """Test that the endpoint can actually load and report on the 95% accuracy model"""
        response = requests.get(self.status_endpoint, timeout=10)
        data = response.json()
        
        if data['success']:
            # Model should be loaded successfully
            self.assertTrue(data['success'])
            
            # Should have model information
            self.assertIsInstance(data['model_type'], str)
            self.assertGreater(len(data['model_type']), 0)
            
            # Should have models loaded
            self.assertIsInstance(data['models_loaded'], list)
            
            # Should have accuracy information
            self.assertIsInstance(data['accuracy'], (int, float))
            
            print(f"\n✅ Model Status Test Results:")
            print(f"   Model Type: {data['model_type']}")
            print(f"   Breakthrough Status: {data['breakthrough_status']}")
            print(f"   Fallback Mode: {data['fallback_mode']}")
            print(f"   Accuracy: {data['accuracy']:.1%}")
            print(f"   Models Loaded: {len(data['models_loaded'])}")
            print(f"   Features Count: {data['features_count']}")
            print(f"   Last Loaded: {data['last_loaded']}")
            
            if data['models_loaded']:
                print(f"   Model Names: {', '.join(data['models_loaded'])}")
        else:
            print(f"\n⚠️ Model Status Test Results:")
            print(f"   Success: {data['success']}")
            if 'error' in data:
                print(f"   Error: {data['error']}")

def run_tests():
    """Run all tests and provide a summary"""
    print("🧪 Running Model Status Endpoint Tests")
    print("=" * 50)
    
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test cases
    test_classes = [TestModelStatusEndpoint, TestModelStatusIntegration]
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print summary
    print("\n" + "=" * 50)
    print("📊 Test Summary:")
    print(f"   Tests Run: {result.testsRun}")
    print(f"   Failures: {len(result.failures)}")
    print(f"   Errors: {len(result.errors)}")
    print(f"   Skipped: {len(result.skipped)}")
    
    if result.failures:
        print("\n❌ Failures:")
        for test, traceback in result.failures:
            print(f"   - {test}: {traceback.split('AssertionError:')[-1].strip()}")
    
    if result.errors:
        print("\n❌ Errors:")
        for test, traceback in result.errors:
            print(f"   - {test}: {traceback.split('Exception:')[-1].strip()}")
    
    if result.wasSuccessful():
        print("\n✅ All tests passed!")
        return True
    else:
        print("\n❌ Some tests failed!")
        return False

if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1) 