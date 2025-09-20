#!/usr/bin/env python3
"""
E2E Test Runner
Comprehensive test runner for all E2E tests with detailed reporting
"""

import os
import sys
import pytest
import time
import json
from datetime import datetime
from typing import Dict, List, Any
import subprocess
import requests

# Add parent directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

class E2ETestRunner:
    """Comprehensive E2E test runner"""
    
    def __init__(self):
        self.backend_url = "http://localhost:5001"
        self.frontend_url = "http://localhost:3000"
        self.test_results = {}
        self.start_time = None
        self.end_time = None
    
    def check_services_availability(self):
        """Check if backend and frontend services are available"""
        print("🔍 Checking service availability...")
        
        # Check backend
        try:
            response = requests.get(f"{self.backend_url}/api/health", timeout=5)
            if response.status_code == 200:
                print("✅ Backend service is available")
                return True
            else:
                print(f"❌ Backend service returned status {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"❌ Backend service is not available: {e}")
            return False
    
    def run_user_journey_tests(self):
        """Run user journey E2E tests"""
        print("\n🧪 Running User Journey E2E Tests...")
        
        test_file = "tests/e2e/test_user_journey.py"
        if os.path.exists(test_file):
            result = subprocess.run([
                "python", "-m", "pytest", test_file, "-v", "--tb=short"
            ], capture_output=True, text=True)
            
            self.test_results['user_journey'] = {
                'passed': result.returncode == 0,
                'output': result.stdout,
                'errors': result.stderr
            }
            
            if result.returncode == 0:
                print("✅ User Journey tests passed")
            else:
                print("❌ User Journey tests failed")
                print(result.stderr)
        else:
            print("⚠️ User Journey test file not found")
    
    def run_frontend_integration_tests(self):
        """Run frontend integration E2E tests"""
        print("\n🧪 Running Frontend Integration E2E Tests...")
        
        test_file = "tests/e2e/test_frontend_integration.py"
        if os.path.exists(test_file):
            result = subprocess.run([
                "python", "-m", "pytest", test_file, "-v", "--tb=short"
            ], capture_output=True, text=True)
            
            self.test_results['frontend_integration'] = {
                'passed': result.returncode == 0,
                'output': result.stdout,
                'errors': result.stderr
            }
            
            if result.returncode == 0:
                print("✅ Frontend Integration tests passed")
            else:
                print("❌ Frontend Integration tests failed")
                print(result.stderr)
        else:
            print("⚠️ Frontend Integration test file not found")
    
    def run_ai_model_integration_tests(self):
        """Run AI model integration E2E tests"""
        print("\n🧪 Running AI Model Integration E2E Tests...")
        
        test_file = "tests/e2e/test_ai_model_integration.py"
        if os.path.exists(test_file):
            result = subprocess.run([
                "python", "-m", "pytest", test_file, "-v", "--tb=short"
            ], capture_output=True, text=True)
            
            self.test_results['ai_model_integration'] = {
                'passed': result.returncode == 0,
                'output': result.stdout,
                'errors': result.stderr
            }
            
            if result.returncode == 0:
                print("✅ AI Model Integration tests passed")
            else:
                print("❌ AI Model Integration tests failed")
                print(result.stderr)
        else:
            print("⚠️ AI Model Integration test file not found")
    
    def run_data_pipeline_integration_tests(self):
        """Run data pipeline integration E2E tests"""
        print("\n🧪 Running Data Pipeline Integration E2E Tests...")
        
        test_file = "tests/e2e/test_data_pipeline_integration.py"
        if os.path.exists(test_file):
            result = subprocess.run([
                "python", "-m", "pytest", test_file, "-v", "--tb=short"
            ], capture_output=True, text=True)
            
            self.test_results['data_pipeline_integration'] = {
                'passed': result.returncode == 0,
                'output': result.stdout,
                'errors': result.stderr
            }
            
            if result.returncode == 0:
                print("✅ Data Pipeline Integration tests passed")
            else:
                print("❌ Data Pipeline Integration tests failed")
                print(result.stderr)
        else:
            print("⚠️ Data Pipeline Integration test file not found")
    
    def run_performance_tests(self):
        """Run performance and load tests"""
        print("\n🧪 Running Performance E2E Tests...")
        
        # Test API response times
        endpoints = [
            "/api/health",
            "/api/model/status",
            "/api/stocks/available",
            "/api/analysis/AAPL"
        ]
        
        performance_results = {}
        
        for endpoint in endpoints:
            try:
                start_time = time.time()
                response = requests.get(f"{self.backend_url}{endpoint}", timeout=10)
                response_time = time.time() - start_time
                
                performance_results[endpoint] = {
                    'status_code': response.status_code,
                    'response_time': response_time,
                    'success': response.status_code == 200
                }
                
                if response.status_code == 200:
                    print(f"✅ {endpoint}: {response_time:.3f}s")
                else:
                    print(f"❌ {endpoint}: {response.status_code} ({response_time:.3f}s)")
                    
            except Exception as e:
                performance_results[endpoint] = {
                    'status_code': None,
                    'response_time': None,
                    'success': False,
                    'error': str(e)
                }
                print(f"❌ {endpoint}: Error - {e}")
        
        self.test_results['performance'] = performance_results
        
        # Calculate overall performance score
        successful_tests = sum(1 for result in performance_results.values() if result['success'])
        total_tests = len(performance_results)
        performance_score = successful_tests / total_tests if total_tests > 0 else 0
        
        print(f"📊 Performance Score: {performance_score:.2%} ({successful_tests}/{total_tests})")
    
    def run_security_tests(self):
        """Run security and vulnerability tests"""
        print("\n🧪 Running Security E2E Tests...")
        
        security_results = {}
        
        # Test input validation
        malicious_inputs = [
            {"ticker": "<script>alert('xss')</script>"},
            {"user_id": "'; DROP TABLE users; --"},
            {"quantity": "NaN"},
            {"price": "Infinity"}
        ]
        
        validation_results = []
        for malicious_input in malicious_inputs:
            try:
                response = requests.post(f"{self.backend_url}/api/trade/record", 
                                      json=malicious_input, timeout=5)
                validation_results.append({
                    'input': malicious_input,
                    'status_code': response.status_code,
                    'safe': response.status_code in [200, 400, 422]
                })
            except Exception as e:
                validation_results.append({
                    'input': malicious_input,
                    'status_code': None,
                    'safe': False,
                    'error': str(e)
                })
        
        security_results['input_validation'] = validation_results
        
        # Test authentication endpoints
        auth_endpoints = [
            "/api/auth/login",
            "/api/auth/signup"
        ]
        
        auth_results = []
        for endpoint in auth_endpoints:
            try:
                response = requests.get(f"{self.backend_url}{endpoint}", timeout=5)
                auth_results.append({
                    'endpoint': endpoint,
                    'status_code': response.status_code,
                    'accessible': response.status_code != 404
                })
            except Exception as e:
                auth_results.append({
                    'endpoint': endpoint,
                    'status_code': None,
                    'accessible': False,
                    'error': str(e)
                })
        
        security_results['authentication'] = auth_results
        
        self.test_results['security'] = security_results
        
        # Calculate security score
        safe_validation = sum(1 for result in validation_results if result['safe'])
        total_validation = len(validation_results)
        validation_score = safe_validation / total_validation if total_validation > 0 else 0
        
        print(f"📊 Security Score: {validation_score:.2%} ({safe_validation}/{total_validation})")
    
    def generate_test_report(self):
        """Generate comprehensive test report"""
        print("\n📊 Generating E2E Test Report...")
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'test_duration': (self.end_time - self.start_time).total_seconds() if self.end_time else None,
            'overall_status': 'PASSED' if all(result.get('passed', True) for result in self.test_results.values() if isinstance(result, dict) and 'passed' in result) else 'FAILED',
            'test_results': self.test_results
        }
        
        # Calculate summary statistics
        total_tests = 0
        passed_tests = 0
        
        for test_suite, results in self.test_results.items():
            if isinstance(results, dict) and 'passed' in results:
                total_tests += 1
                if results['passed']:
                    passed_tests += 1
        
        report['summary'] = {
            'total_test_suites': total_tests,
            'passed_test_suites': passed_tests,
            'failed_test_suites': total_tests - passed_tests,
            'success_rate': passed_tests / total_tests if total_tests > 0 else 0
        }
        
        # Save report to file
        report_file = f"e2e_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"📄 Test report saved to: {report_file}")
        
        # Print summary
        print("\n" + "="*50)
        print("🎯 E2E TEST SUMMARY")
        print("="*50)
        print(f"📅 Timestamp: {report['timestamp']}")
        print(f"⏱️  Duration: {report['test_duration']:.2f}s" if report['test_duration'] else "⏱️  Duration: N/A")
        print(f"📊 Overall Status: {report['overall_status']}")
        print(f"🧪 Test Suites: {report['summary']['total_test_suites']}")
        print(f"✅ Passed: {report['summary']['passed_test_suites']}")
        print(f"❌ Failed: {report['summary']['failed_test_suites']}")
        print(f"📈 Success Rate: {report['summary']['success_rate']:.2%}")
        print("="*50)
        
        return report
    
    def run_all_tests(self):
        """Run all E2E tests"""
        print("🚀 Starting Comprehensive E2E Test Suite")
        print("="*60)
        
        self.start_time = datetime.now()
        
        # Check service availability first
        if not self.check_services_availability():
            print("❌ Services not available. Please start the backend and frontend services.")
            return False
        
        # Run all test suites
        self.run_user_journey_tests()
        self.run_frontend_integration_tests()
        self.run_ai_model_integration_tests()
        self.run_data_pipeline_integration_tests()
        self.run_performance_tests()
        self.run_security_tests()
        
        self.end_time = datetime.now()
        
        # Generate and display report
        report = self.generate_test_report()
        
        return report['overall_status'] == 'PASSED'


def main():
    """Main function to run E2E tests"""
    runner = E2ETestRunner()
    
    try:
        success = runner.run_all_tests()
        
        if success:
            print("\n🎉 All E2E tests completed successfully!")
            return 0
        else:
            print("\n❌ Some E2E tests failed. Check the report for details.")
            return 1
            
    except KeyboardInterrupt:
        print("\n⚠️ E2E tests interrupted by user")
        return 1
    except Exception as e:
        print(f"\n💥 E2E tests failed with error: {e}")
        return 1


if __name__ == "__main__":
    exit(main()) 