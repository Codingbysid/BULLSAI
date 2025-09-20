#!/usr/bin/env python3
"""
Verify Supabase Data Migration
Checks data quality, record counts, and date ranges for uploaded stock data
"""

import os
from dotenv import load_dotenv
load_dotenv()

from utils.supabase_service import SupabaseService
import pandas as pd
from datetime import datetime

def verify_supabase_data():
    """Verify data quality and completeness in Supabase"""
    
    supabase = SupabaseService()
    if not supabase.is_enabled():
        print("❌ Supabase not enabled or credentials missing.")
        return
    
    print("🔍 Verifying Supabase Data Migration")
    print("=" * 50)
    
    # Expected tickers
    expected_tickers = ['AAPL', 'MSFT', 'GOOGL', 'NVDA']
    
    for ticker in expected_tickers:
        print(f"\n📊 Checking {ticker}:")
        
        try:
            # Get all records for this ticker
            response = supabase.client.table("stocks").select("*").eq("ticker", ticker).execute()
            
            if not response.data:
                print(f"   ❌ No data found for {ticker}")
                continue
            
            records = response.data
            print(f"   ✅ Found {len(records)} records")
            
            # Convert to DataFrame for analysis
            df = pd.DataFrame(records)
            df['date'] = pd.to_datetime(df['date'])
            
            # Date range analysis
            min_date = df['date'].min()
            max_date = df['date'].max()
            print(f"   📅 Date range: {min_date.date()} to {max_date.date()}")
            
            # Data quality checks
            missing_values = df.isnull().sum()
            if missing_values.sum() > 0:
                print(f"   ⚠️  Missing values: {missing_values.to_dict()}")
            else:
                print(f"   ✅ No missing values")
            
            # Price range analysis
            price_cols = ['open', 'high', 'low', 'close']
            for col in price_cols:
                if col in df.columns:
                    min_price = df[col].min()
                    max_price = df[col].max()
                    print(f"   💰 {col.upper()}: ${min_price:.2f} - ${max_price:.2f}")
            
            # Volume analysis
            if 'volume' in df.columns:
                total_volume = df['volume'].sum()
                avg_volume = df['volume'].mean()
                print(f"   📈 Total Volume: {total_volume:,.0f}")
                print(f"   📈 Avg Volume: {avg_volume:,.0f}")
            
        except Exception as e:
            print(f"   ❌ Error checking {ticker}: {str(e)}")
    
    # Overall summary
    print(f"\n" + "=" * 50)
    print("📋 OVERALL SUMMARY")
    
    try:
        # Get total record count
        response = supabase.client.table("stocks").select("ticker", count="exact").execute()
        total_records = len(response.data) if response.data else 0
        
        # Get unique tickers
        response = supabase.client.table("stocks").select("ticker").execute()
        unique_tickers = set([record['ticker'] for record in response.data]) if response.data else set()
        
        print(f"   📊 Total Records: {total_records:,}")
        print(f"   🏷️  Unique Tickers: {len(unique_tickers)}")
        print(f"   📝 Tickers: {', '.join(sorted(unique_tickers))}")
        
    except Exception as e:
        print(f"   ❌ Error getting summary: {str(e)}")

if __name__ == "__main__":
    verify_supabase_data() 