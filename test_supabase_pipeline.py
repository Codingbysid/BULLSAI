#!/usr/bin/env python3
"""
Test Supabase Data Pipeline
Verifies that the refactored data pipeline works with Supabase
"""

import os
from dotenv import load_dotenv
load_dotenv()

from utils.data_source_manager import DataSourceManager
import pandas as pd

def test_supabase_pipeline():
    """Test the refactored data pipeline with Supabase"""
    
    print("🧪 Testing Supabase Data Pipeline")
    print("=" * 50)
    
    # Initialize data source manager
    data_manager = DataSourceManager()
    
    # Test tickers
    test_tickers = ['AAPL', 'MSFT', 'GOOGL', 'NVDA']
    
    for ticker in test_tickers:
        print(f"\n📊 Testing {ticker}:")
        
        try:
            # Get data using the refactored pipeline
            result = data_manager.get_stock_data(ticker, period="1y")
            
            if result:
                data_source = result.get('data_source', 'Unknown')
                historical_data = result.get('historical_data')
                
                if historical_data is not None and not historical_data.empty:
                    print(f"   ✅ Success! Data source: {data_source}")
                    print(f"   📈 Records: {len(historical_data):,}")
                    print(f"   📅 Date range: {historical_data.index.min().date()} to {historical_data.index.max().date()}")
                    print(f"   💰 Price range: ${historical_data['Close'].min():.2f} - ${historical_data['Close'].max():.2f}")
                    
                    # Check if data is from Supabase
                    if data_source == 'Supabase':
                        print(f"   🎯 Using Supabase as primary source!")
                    else:
                        print(f"   ⚠️  Using fallback source: {data_source}")
                else:
                    print(f"   ❌ No data returned for {ticker}")
            else:
                print(f"   ❌ Failed to get data for {ticker}")
                
        except Exception as e:
            print(f"   ❌ Error testing {ticker}: {str(e)}")
    
    # Test data quality
    print(f"\n🔍 Testing Data Quality:")
    
    try:
        # Test AAPL data quality
        aapl_result = data_manager.get_stock_data('AAPL', period="1y")
        if aapl_result and aapl_result.get('historical_data') is not None:
            df = aapl_result['historical_data']
            
            # Check for missing values
            missing_values = df.isnull().sum()
            if missing_values.sum() == 0:
                print(f"   ✅ No missing values in AAPL data")
            else:
                print(f"   ⚠️  Missing values found: {missing_values.to_dict()}")
            
            # Check data types
            expected_dtypes = {
                'Open': 'float64',
                'High': 'float64', 
                'Low': 'float64',
                'Close': 'float64',
                'Volume': 'int64'
            }
            
            for col, expected_type in expected_dtypes.items():
                if col in df.columns:
                    actual_type = str(df[col].dtype)
                    if actual_type == expected_type:
                        print(f"   ✅ {col} has correct type: {actual_type}")
                    else:
                        print(f"   ⚠️  {col} has wrong type: {actual_type} (expected {expected_type})")
            
            # Check for reasonable price ranges
            if df['Close'].min() > 0 and df['Close'].max() < 10000:
                print(f"   ✅ Price range is reasonable")
            else:
                print(f"   ⚠️  Price range seems unusual: ${df['Close'].min():.2f} - ${df['Close'].max():.2f}")
                
    except Exception as e:
        print(f"   ❌ Error in data quality test: {str(e)}")
    
    print(f"\n" + "=" * 50)
    print("🎉 Pipeline test completed!")

if __name__ == "__main__":
    test_supabase_pipeline() 