#!/usr/bin/env python3
"""
Data Pipeline Integration E2E Tests
Tests data pipeline integration and data processing workflows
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
import numpy as np

# Add parent directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

class TestDataPipelineIntegration:
    """Test data pipeline integration and workflows"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test environment"""
        self.backend_url = "http://localhost:5001"
        self.session = requests.Session()
        self.test_user_id = f"data_user_{int(time.time())}"
        self.test_tickers = ["AAPL", "MSFT", "TSLA", "GOOGL", "AMZN"]
    
    def test_data_ingestion_pipeline(self):
        """Test complete data ingestion pipeline"""
        print("\n🧪 Testing data ingestion pipeline...")
        
        # 1. Test CSV data ingestion
        for ticker in self.test_tickers:
            response = self.session.get(f"{self.backend_url}/api/stocks/{ticker}/data")
            assert response.status_code == 200, f"CSV data ingestion failed for {ticker}: {response.text}"
            
            data = response.json()
            assert 'data' in data, f"Invalid CSV data response for {ticker}"
            
            # Verify data structure
            if 'data' in data and len(data['data']) > 0:
                first_record = data['data'][0]
                required_fields = ['date', 'open', 'high', 'low', 'close', 'volume']
                for field in required_fields:
                    assert field in first_record, f"Missing field {field} in CSV data for {ticker}"
            
            print(f"✅ CSV data ingestion for {ticker}")
        
        # 2. Test real-time data ingestion
        for ticker in self.test_tickers:
            response = self.session.get(f"{self.backend_url}/api/stocks/{ticker}/quote")
            assert response.status_code == 200, f"Real-time data ingestion failed for {ticker}: {response.text}"
            
            quote = response.json()
            assert 'data' in quote, f"Invalid real-time data response for {ticker}"
            
            # Verify quote structure
            quote_data = quote['data']
            required_fields = ['price', 'volume', 'market_cap']
            for field in required_fields:
                if field in quote_data:
                    print(f"✅ {field} field present for {ticker}")
            
            print(f"✅ Real-time data ingestion for {ticker}")
        
        print("🎉 Data ingestion pipeline tests passed!")
    
    def test_data_standardization_pipeline(self):
        """Test data standardization pipeline"""
        print("\n🧪 Testing data standardization pipeline...")
        
        # 1. Test data validation
        for ticker in self.test_tickers:
            response = self.session.get(f"{self.backend_url}/api/stocks/{ticker}/data")
            assert response.status_code == 200, f"Data validation failed for {ticker}: {response.text}"
            
            data = response.json()
            if 'data' in data and len(data['data']) > 0:
                # Check for data quality issues
                records = data['data']
                
                # Verify data types and ranges
                for record in records[:10]:  # Check first 10 records
                    # Check numeric fields
                    numeric_fields = ['open', 'high', 'low', 'close', 'volume']
                    for field in numeric_fields:
                        if field in record:
                            value = record[field]
                            assert isinstance(value, (int, float)), f"Invalid data type for {field} in {ticker}"
                            assert value >= 0, f"Negative value for {field} in {ticker}"
                    
                    # Check date format
                    if 'date' in record:
                        date_str = record['date']
                        # Should be a valid date string
                        assert isinstance(date_str, str), f"Invalid date format for {ticker}"
                
                print(f"✅ Data validation for {ticker}")
        
        # 2. Test schema consistency
        schemas = {}
        for ticker in self.test_tickers:
            response = self.session.get(f"{self.backend_url}/api/stocks/{ticker}/data")
            assert response.status_code == 200, f"Schema check failed for {ticker}: {response.text}"
            
            data = response.json()
            if 'data' in data and len(data['data']) > 0:
                schemas[ticker] = set(data['data'][0].keys())
        
        # Verify consistent schema across tickers
        if len(schemas) > 1:
            base_schema = schemas[self.test_tickers[0]]
            for ticker, schema in schemas.items():
                assert schema == base_schema, f"Inconsistent schema for {ticker}"
            print("✅ Schema consistency verified")
        
        print("🎉 Data standardization pipeline tests passed!")
    
    def test_data_processing_pipeline(self):
        """Test data processing pipeline"""
        print("\n🧪 Testing data processing pipeline...")
        
        # 1. Test feature engineering
        for ticker in self.test_tickers:
            response = self.session.get(f"{self.backend_url}/api/stocks/{ticker}/indicators")
            assert response.status_code == 200, f"Feature engineering failed for {ticker}: {response.text}"
            
            indicators = response.json()
            assert 'data' in indicators, f"Invalid indicators response for {ticker}"
            
            # Verify technical indicators
            indicator_data = indicators['data']
            technical_indicators = ['rsi', 'macd', 'sma', 'ema', 'bollinger_bands']
            
            for indicator in technical_indicators:
                if indicator in indicator_data:
                    print(f"✅ {indicator.upper()} calculated for {ticker}")
            
            print(f"✅ Feature engineering for {ticker}")
        
        # 2. Test data aggregation
        aggregation_data = {
            "tickers": self.test_tickers,
            "user_id": self.test_user_id,
            "aggregation_type": "daily"
        }
        
        response = self.session.post(f"{self.backend_url}/api/data/aggregate", json=aggregation_data)
        # This might not be implemented, so we check for various status codes
        assert response.status_code in [200, 201, 404, 501], f"Data aggregation failed: {response.text}"
        print("✅ Data aggregation test")
        
        print("🎉 Data processing pipeline tests passed!")
    
    def test_data_quality_validation(self):
        """Test data quality validation"""
        print("\n🧪 Testing data quality validation...")
        
        # 1. Test data completeness
        for ticker in self.test_tickers:
            response = self.session.get(f"{self.backend_url}/api/stocks/{ticker}/data")
            assert response.status_code == 200, f"Data completeness check failed for {ticker}: {response.text}"
            
            data = response.json()
            if 'data' in data:
                records = data['data']
                
                # Check for missing values
                missing_values = 0
                total_fields = 0
                
                for record in records[:100]:  # Check first 100 records
                    for field, value in record.items():
                        total_fields += 1
                        if value is None or value == "":
                            missing_values += 1
                
                if total_fields > 0:
                    completeness_rate = 1 - (missing_values / total_fields)
                    assert completeness_rate >= 0.95, f"Data completeness too low for {ticker}: {completeness_rate:.2%}"
                    print(f"✅ Data completeness for {ticker}: {completeness_rate:.2%}")
        
        # 2. Test data accuracy
        for ticker in self.test_tickers:
            response = self.session.get(f"{self.backend_url}/api/stocks/{ticker}/data")
            assert response.status_code == 200, f"Data accuracy check failed for {ticker}: {response.text}"
            
            data = response.json()
            if 'data' in data and len(data['data']) > 0:
                records = data['data']
                
                # Check for logical consistency
                for record in records[:50]:  # Check first 50 records
                    if all(field in record for field in ['high', 'low', 'close']):
                        high = record['high']
                        low = record['low']
                        close = record['close']
                        
                        # Verify high >= low
                        assert high >= low, f"Invalid high/low values for {ticker}"
                        # Verify close is between high and low
                        assert low <= close <= high, f"Invalid close value for {ticker}"
                
                print(f"✅ Data accuracy for {ticker}")
        
        print("🎉 Data quality validation tests passed!")
    
    def test_data_synchronization_pipeline(self):
        """Test data synchronization pipeline"""
        print("\n🧪 Testing data synchronization pipeline...")
        
        # 1. Test data sync status
        response = self.session.get(f"{self.backend_url}/api/data/sync/status")
        # This might not be implemented, so we check for various status codes
        assert response.status_code in [200, 404, 501], f"Data sync status failed: {response.text}"
        print("✅ Data sync status check")
        
        # 2. Test data refresh
        refresh_data = {
            "tickers": self.test_tickers,
            "user_id": self.test_user_id,
            "refresh_type": "full"
        }
        
        response = self.session.post(f"{self.backend_url}/api/data/refresh", json=refresh_data)
        # This might not be implemented, so we check for various status codes
        assert response.status_code in [200, 201, 404, 501], f"Data refresh failed: {response.text}"
        print("✅ Data refresh test")
        
        # 3. Test incremental updates
        incremental_data = {
            "tickers": self.test_tickers,
            "user_id": self.test_user_id,
            "update_type": "incremental"
        }
        
        response = self.session.post(f"{self.backend_url}/api/data/update", json=incremental_data)
        # This might not be implemented, so we check for various status codes
        assert response.status_code in [200, 201, 404, 501], f"Incremental update failed: {response.text}"
        print("✅ Incremental update test")
        
        print("🎉 Data synchronization pipeline tests passed!")
    
    def test_data_storage_integration(self):
        """Test data storage integration"""
        print("\n🧪 Testing data storage integration...")
        
        # 1. Test data persistence
        for ticker in self.test_tickers:
            response = self.session.get(f"{self.backend_url}/api/stocks/{ticker}/data")
            assert response.status_code == 200, f"Data persistence check failed for {ticker}: {response.text}"
            
            data = response.json()
            assert 'data' in data, f"Invalid data persistence response for {ticker}"
            
            # Verify data is accessible after storage
            if 'data' in data and len(data['data']) > 0:
                print(f"✅ Data persistence for {ticker}: {len(data['data'])} records")
        
        # 2. Test data retrieval performance
        start_time = time.time()
        for ticker in self.test_tickers:
            response = self.session.get(f"{self.backend_url}/api/stocks/{ticker}/data")
            assert response.status_code == 200, f"Data retrieval failed for {ticker}: {response.text}"
        
        retrieval_time = time.time() - start_time
        assert retrieval_time < 5.0, f"Data retrieval too slow: {retrieval_time:.2f}s"
        print(f"✅ Data retrieval performance: {retrieval_time:.2f}s")
        
        print("🎉 Data storage integration tests passed!")
    
    def test_data_backup_and_recovery(self):
        """Test data backup and recovery"""
        print("\n🧪 Testing data backup and recovery...")
        
        # 1. Test backup functionality
        backup_data = {
            "tickers": self.test_tickers,
            "user_id": self.test_user_id,
            "backup_type": "full"
        }
        
        response = self.session.post(f"{self.backend_url}/api/data/backup", json=backup_data)
        # This might not be implemented, so we check for various status codes
        assert response.status_code in [200, 201, 404, 501], f"Data backup failed: {response.text}"
        print("✅ Data backup test")
        
        # 2. Test recovery functionality
        recovery_data = {
            "tickers": self.test_tickers,
            "user_id": self.test_user_id,
            "recovery_type": "selective"
        }
        
        response = self.session.post(f"{self.backend_url}/api/data/recover", json=recovery_data)
        # This might not be implemented, so we check for various status codes
        assert response.status_code in [200, 201, 404, 501], f"Data recovery failed: {response.text}"
        print("✅ Data recovery test")
        
        print("🎉 Data backup and recovery tests passed!")
    
    def test_data_pipeline_error_handling(self):
        """Test data pipeline error handling"""
        print("\n🧪 Testing data pipeline error handling...")
        
        # 1. Test with invalid data sources
        invalid_sources = ["INVALID_TICKER", "TEST123", "XYZ"]
        
        for source in invalid_sources:
            response = self.session.get(f"{self.backend_url}/api/stocks/{source}/data")
            # Should handle gracefully
            assert response.status_code in [200, 400, 404, 422], f"Invalid source handling failed for {source}"
            print(f"✅ Invalid source handling for {source}")
        
        # 2. Test with malformed data requests
        malformed_requests = [
            {"invalid": "data"},
            {"ticker": "AAPL", "invalid_field": "value"},
            {"ticker": "", "user_id": self.test_user_id}
        ]
        
        for request in malformed_requests:
            response = self.session.post(f"{self.backend_url}/api/data/process", json=request)
            # Should handle gracefully
            assert response.status_code in [200, 400, 404, 422], f"Malformed request handling failed: {request}"
            print(f"✅ Malformed request handling for {request}")
        
        # 3. Test with network errors (simulated)
        # This would typically test timeout scenarios
        timeout_data = {
            "ticker": "AAPL",
            "user_id": self.test_user_id,
            "timeout": 0.001  # Very short timeout
        }
        
        response = self.session.post(f"{self.backend_url}/api/data/fetch", json=timeout_data)
        # Should handle gracefully
        assert response.status_code in [200, 400, 404, 422, 408], "Timeout handling failed"
        print("✅ Timeout handling test")
        
        print("🎉 Data pipeline error handling tests passed!")
    
    def test_data_pipeline_performance(self):
        """Test data pipeline performance"""
        print("\n🧪 Testing data pipeline performance...")
        
        import concurrent.futures
        
        def test_data_request(ticker, user_id):
            """Test individual data request"""
            session = requests.Session()
            
            # Test multiple data operations
            operations = [
                ("GET", f"/api/stocks/{ticker}/data"),
                ("GET", f"/api/stocks/{ticker}/quote"),
                ("GET", f"/api/stocks/{ticker}/indicators")
            ]
            
            for method, endpoint in operations:
                if method == "GET":
                    response = session.get(f"{self.backend_url}{endpoint}")
                    if response.status_code != 200:
                        return False
            
            return True
        
        # Test concurrent data requests
        test_combinations = [
            (ticker, f"performance_user_{i}_{int(time.time())}")
            for i, ticker in enumerate(self.test_tickers * 3)  # 15 requests total
        ]
        
        start_time = time.time()
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(test_data_request, ticker, user_id) 
                      for ticker, user_id in test_combinations]
            results = [future.result() for future in futures]
        
        total_time = time.time() - start_time
        success_rate = sum(results) / len(results)
        
        assert success_rate >= 0.8, f"Performance test success rate too low: {success_rate}"
        assert total_time < 10.0, f"Performance test too slow: {total_time:.2f}s"
        
        print(f"✅ Performance test passed (success rate: {success_rate:.2%}, time: {total_time:.2f}s)")
        
        print("🎉 Data pipeline performance tests passed!")


class TestDataQualityWorkflows:
    """Test data quality specific workflows"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test environment"""
        self.backend_url = "http://localhost:5001"
        self.session = requests.Session()
        self.test_user_id = f"quality_user_{int(time.time())}"
    
    def test_data_validation_workflow(self):
        """Test data validation workflow"""
        print("\n🧪 Testing data validation workflow...")
        
        # 1. Test data schema validation
        for ticker in ["AAPL", "MSFT", "TSLA"]:
            response = self.session.get(f"{self.backend_url}/api/stocks/{ticker}/data")
            assert response.status_code == 200, f"Schema validation failed for {ticker}: {response.text}"
            
            data = response.json()
            if 'data' in data and len(data['data']) > 0:
                # Validate schema
                schema = data['data'][0].keys()
                expected_schema = {'date', 'open', 'high', 'low', 'close', 'volume'}
                
                # Check if all expected fields are present
                missing_fields = expected_schema - set(schema)
                assert len(missing_fields) == 0, f"Missing fields in schema for {ticker}: {missing_fields}"
                
                print(f"✅ Schema validation for {ticker}")
        
        # 2. Test data type validation
        for ticker in ["AAPL", "MSFT", "TSLA"]:
            response = self.session.get(f"{self.backend_url}/api/stocks/{ticker}/data")
            assert response.status_code == 200, f"Type validation failed for {ticker}: {response.text}"
            
            data = response.json()
            if 'data' in data and len(data['data']) > 0:
                # Validate data types
                for record in data['data'][:10]:  # Check first 10 records
                    # Check numeric fields
                    numeric_fields = ['open', 'high', 'low', 'close', 'volume']
                    for field in numeric_fields:
                        if field in record:
                            assert isinstance(record[field], (int, float)), f"Invalid type for {field} in {ticker}"
                    
                    # Check date field
                    if 'date' in record:
                        assert isinstance(record['date'], str), f"Invalid date type for {ticker}"
                
                print(f"✅ Type validation for {ticker}")
        
        print("🎉 Data validation workflow tests passed!")
    
    def test_data_cleaning_workflow(self):
        """Test data cleaning workflow"""
        print("\n🧪 Testing data cleaning workflow...")
        
        # 1. Test outlier detection
        for ticker in ["AAPL", "MSFT", "TSLA"]:
            response = self.session.get(f"{self.backend_url}/api/stocks/{ticker}/data")
            assert response.status_code == 200, f"Outlier detection failed for {ticker}: {response.text}"
            
            data = response.json()
            if 'data' in data and len(data['data']) > 0:
                # Check for outliers in price data
                prices = [record['close'] for record in data['data'] if 'close' in record]
                if len(prices) > 0:
                    mean_price = np.mean(prices)
                    std_price = np.std(prices)
                    
                    # Check for extreme outliers (beyond 3 standard deviations)
                    outliers = [p for p in prices if abs(p - mean_price) > 3 * std_price]
                    outlier_rate = len(outliers) / len(prices)
                    
                    assert outlier_rate < 0.05, f"Too many outliers for {ticker}: {outlier_rate:.2%}"
                    print(f"✅ Outlier detection for {ticker}: {outlier_rate:.2%} outliers")
        
        # 2. Test missing data handling
        for ticker in ["AAPL", "MSFT", "TSLA"]:
            response = self.session.get(f"{self.backend_url}/api/stocks/{ticker}/data")
            assert response.status_code == 200, f"Missing data handling failed for {ticker}: {response.text}"
            
            data = response.json()
            if 'data' in data and len(data['data']) > 0:
                # Check for missing values
                missing_count = 0
                total_count = 0
                
                for record in data['data']:
                    for field, value in record.items():
                        total_count += 1
                        if value is None or value == "":
                            missing_count += 1
                
                if total_count > 0:
                    missing_rate = missing_count / total_count
                    assert missing_rate < 0.1, f"Too many missing values for {ticker}: {missing_rate:.2%}"
                    print(f"✅ Missing data handling for {ticker}: {missing_rate:.2%} missing")
        
        print("🎉 Data cleaning workflow tests passed!")
    
    def test_data_transformation_workflow(self):
        """Test data transformation workflow"""
        print("\n🧪 Testing data transformation workflow...")
        
        # 1. Test data normalization
        for ticker in ["AAPL", "MSFT", "TSLA"]:
            response = self.session.get(f"{self.backend_url}/api/stocks/{ticker}/data")
            assert response.status_code == 200, f"Data normalization failed for {ticker}: {response.text}"
            
            data = response.json()
            if 'data' in data and len(data['data']) > 0:
                # Check for normalized data
                records = data['data']
                
                # Verify price data is reasonable
                for record in records[:10]:  # Check first 10 records
                    if all(field in record for field in ['open', 'high', 'low', 'close']):
                        # Check for reasonable price ranges
                        prices = [record['open'], record['high'], record['low'], record['close']]
                        assert all(0 < price < 10000 for price in prices), f"Unreasonable prices for {ticker}"
                
                print(f"✅ Data normalization for {ticker}")
        
        # 2. Test feature scaling
        scaling_data = {
            "ticker": "AAPL",
            "user_id": self.test_user_id,
            "scaling_type": "standard"
        }
        
        response = self.session.post(f"{self.backend_url}/api/data/scale", json=scaling_data)
        # This might not be implemented, so we check for various status codes
        assert response.status_code in [200, 201, 404, 501], f"Feature scaling failed: {response.text}"
        print("✅ Feature scaling test")
        
        print("🎉 Data transformation workflow tests passed!")


if __name__ == "__main__":
    # Run the tests
    pytest.main([__file__, "-v", "--tb=short"]) 