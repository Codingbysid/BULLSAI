#!/usr/bin/env python3
"""
Data Standardization Utility
Standardizes all dataset formats across the AI trading platform
"""

import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any, Optional
import warnings
warnings.filterwarnings('ignore')

from utils.logger import get_logger

class DataStandardizer:
    """Comprehensive data standardization utility"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        
        # Standard column mappings for different data sources
        self.column_mappings = {
            'yahoo_finance': {
                'Date': 'Date',
                'Open': 'Open',
                'High': 'High', 
                'Low': 'Low',
                'Close': 'Close',
                'Adj Close': 'Adj_Close',
                'Volume': 'Volume'
            },
            'alpha_vantage': {
                'timestamp': 'Date',
                'open': 'Open',
                'high': 'High',
                'low': 'Low', 
                'close': 'Close',
                'volume': 'Volume'
            },
            'csv_generic': {
                'date': 'Date',
                'open': 'Open',
                'high': 'High',
                'low': 'Low',
                'close': 'Close',
                'volume': 'Volume'
            }
        }
        
        # Required columns for standardized format
        self.required_columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
        
        # Optional columns
        self.optional_columns = ['Adj_Close', 'Dividends', 'Stock_Splits']
        
        self.logger.info("Data Standardizer initialized")
    
    def detect_data_format(self, df: pd.DataFrame) -> str:
        """Detect the format of incoming data"""
        try:
            columns = [col.lower() for col in df.columns]
            
            # Check for Yahoo Finance format
            if all(col in columns for col in ['date', 'open', 'high', 'low', 'close', 'adj close', 'volume']):
                return 'yahoo_finance'
            
            # Check for Alpha Vantage format
            if all(col in columns for col in ['timestamp', 'open', 'high', 'low', 'close', 'volume']):
                return 'alpha_vantage'
            
            # Check for generic CSV format
            if all(col in columns for col in ['date', 'open', 'high', 'low', 'close', 'volume']):
                return 'csv_generic'
            
            # Check for comprehensive dataset format
            if 'symbol' in columns and 'date' in columns:
                return 'comprehensive_dataset'
            
            return 'unknown'
            
        except Exception as e:
            self.logger.error(f"Error detecting data format: {str(e)}")
            return 'unknown'
    
    def standardize_dataframe(self, df: pd.DataFrame, source_format: str = None) -> pd.DataFrame:
        """Standardize dataframe to common format"""
        try:
            if df is None or df.empty:
                self.logger.warning("Empty dataframe provided")
                return pd.DataFrame()
            
            # Detect format if not provided
            if source_format is None:
                source_format = self.detect_data_format(df)
            
            self.logger.info(f"Standardizing data from format: {source_format}")
            
            # Create copy to avoid modifying original
            standardized_df = df.copy()
            
            # Apply column mapping
            if source_format in self.column_mappings:
                mapping = self.column_mappings[source_format]
                
                # Rename columns
                for old_col, new_col in mapping.items():
                    if old_col in standardized_df.columns:
                        standardized_df = standardized_df.rename(columns={old_col: new_col})
            
            # Handle comprehensive dataset format
            elif source_format == 'comprehensive_dataset':
                standardized_df = self._standardize_comprehensive_dataset(standardized_df)
            
            # Ensure required columns exist
            missing_columns = [col for col in self.required_columns if col not in standardized_df.columns]
            
            if missing_columns:
                self.logger.warning(f"Missing required columns: {missing_columns}")
                # Try to infer missing columns
                standardized_df = self._infer_missing_columns(standardized_df, missing_columns)
            
            # Convert date column
            if 'Date' in standardized_df.columns:
                standardized_df['Date'] = pd.to_datetime(standardized_df['Date'])
            
            # Ensure numeric columns
            numeric_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
            for col in numeric_columns:
                if col in standardized_df.columns:
                    standardized_df[col] = pd.to_numeric(standardized_df[col], errors='coerce')
            
            # Sort by date
            if 'Date' in standardized_df.columns:
                standardized_df = standardized_df.sort_values('Date').reset_index(drop=True)
            
            # Remove rows with missing required data
            standardized_df = standardized_df.dropna(subset=self.required_columns)
            
            # Validate data consistency
            standardized_df = self._validate_data_consistency(standardized_df)
            
            self.logger.info(f"Standardized data shape: {standardized_df.shape}")
            
            return standardized_df
            
        except Exception as e:
            self.logger.error(f"Error standardizing dataframe: {str(e)}")
            return pd.DataFrame()
    
    def _standardize_comprehensive_dataset(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize comprehensive dataset format"""
        try:
            # This dataset has multiple tickers in one file
            if 'Symbol' in df.columns and 'Date' in df.columns:
                # For now, take the first ticker or aggregate
                first_symbol = df['Symbol'].iloc[0]
                df_filtered = df[df['Symbol'] == first_symbol].copy()
                
                # Map columns
                column_mapping = {
                    'Date': 'Date',
                    'Open': 'Open',
                    'High': 'High',
                    'Low': 'Low',
                    'Close': 'Close',
                    'Volume': 'Volume'
                }
                
                for old_col, new_col in column_mapping.items():
                    if old_col in df_filtered.columns:
                        df_filtered = df_filtered.rename(columns={old_col: new_col})
                
                return df_filtered
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error standardizing comprehensive dataset: {str(e)}")
            return df
    
    def _infer_missing_columns(self, df: pd.DataFrame, missing_columns: List[str]) -> pd.DataFrame:
        """Infer missing columns from available data"""
        try:
            for col in missing_columns:
                if col == 'Volume' and 'Volume' not in df.columns:
                    # Set default volume
                    df['Volume'] = 1000000
                
                elif col == 'Adj_Close' and 'Adj_Close' not in df.columns and 'Close' in df.columns:
                    # Use Close as Adj_Close if not available
                    df['Adj_Close'] = df['Close']
                
                elif col in ['Open', 'High', 'Low'] and col not in df.columns and 'Close' in df.columns:
                    # Use Close price as fallback
                    df[col] = df['Close']
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error inferring missing columns: {str(e)}")
            return df
    
    def _validate_data_consistency(self, df: pd.DataFrame) -> pd.DataFrame:
        """Validate and fix data consistency issues"""
        try:
            # Ensure High >= Low
            if 'High' in df.columns and 'Low' in df.columns:
                df['High'] = df[['High', 'Low']].max(axis=1)
                df['Low'] = df[['High', 'Low']].min(axis=1)
            
            # Ensure High >= Open and High >= Close
            if all(col in df.columns for col in ['High', 'Open', 'Close']):
                df['High'] = df[['High', 'Open', 'Close']].max(axis=1)
            
            # Ensure Low <= Open and Low <= Close
            if all(col in df.columns for col in ['Low', 'Open', 'Close']):
                df['Low'] = df[['Low', 'Open', 'Close']].min(axis=1)
            
            # Ensure positive prices
            price_columns = ['Open', 'High', 'Low', 'Close']
            for col in price_columns:
                if col in df.columns:
                    df[col] = df[col].abs()
            
            # Ensure positive volume
            if 'Volume' in df.columns:
                df['Volume'] = df['Volume'].abs()
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error validating data consistency: {str(e)}")
            return df
    
    def standardize_all_datasets(self, data_dir: str) -> Dict[str, pd.DataFrame]:
        """Standardize all datasets in a directory"""
        try:
            self.logger.info(f"Standardizing all datasets in: {data_dir}")
            
            standardized_data = {}
            
            # Get all data files
            data_files = []
            for file in os.listdir(data_dir):
                if file.endswith(('.csv', '.xls', '.xlsx')):
                    data_files.append(file)
            
            for file in data_files:
                try:
                    file_path = os.path.join(data_dir, file)
                    self.logger.info(f"Processing file: {file}")
                    
                    # Load data
                    if file.endswith('.csv'):
                        df = pd.read_csv(file_path)
                    elif file.endswith(('.xls', '.xlsx')):
                        df = pd.read_excel(file_path)
                    else:
                        continue
                    
                    # Standardize data
                    standardized_df = self.standardize_dataframe(df)
                    
                    if not standardized_df.empty:
                        # Use filename as key (without extension)
                        key = os.path.splitext(file)[0]
                        standardized_data[key] = standardized_df
                        
                        self.logger.info(f"Successfully standardized {file}: {standardized_df.shape}")
                    
                except Exception as e:
                    self.logger.error(f"Error processing {file}: {str(e)}")
                    continue
            
            self.logger.info(f"Standardized {len(standardized_data)} datasets")
            return standardized_data
            
        except Exception as e:
            self.logger.error(f"Error standardizing all datasets: {str(e)}")
            return {}
    
    def save_standardized_data(self, data: Dict[str, pd.DataFrame], output_dir: str):
        """Save standardized data to files"""
        try:
            os.makedirs(output_dir, exist_ok=True)
            
            for key, df in data.items():
                if not df.empty:
                    output_path = os.path.join(output_dir, f"{key}_standardized.csv")
                    df.to_csv(output_path, index=False)
                    self.logger.info(f"Saved standardized data: {output_path}")
            
        except Exception as e:
            self.logger.error(f"Error saving standardized data: {str(e)}")
    
    def validate_standardized_data(self, data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Validate standardized data quality"""
        try:
            validation_results = {}
            
            for key, df in data.items():
                result = {
                    'rows': len(df),
                    'columns': len(df.columns),
                    'missing_required': [],
                    'data_types': {},
                    'date_range': None,
                    'price_range': None,
                    'volume_range': None,
                    'quality_score': 0.0
                }
                
                # Check required columns
                for col in self.required_columns:
                    if col not in df.columns:
                        result['missing_required'].append(col)
                
                # Check data types
                for col in df.columns:
                    result['data_types'][col] = str(df[col].dtype)
                
                # Check date range
                if 'Date' in df.columns:
                    result['date_range'] = {
                        'start': df['Date'].min().isoformat(),
                        'end': df['Date'].max().isoformat(),
                        'days': (df['Date'].max() - df['Date'].min()).days
                    }
                
                # Check price range
                price_columns = ['Open', 'High', 'Low', 'Close']
                if all(col in df.columns for col in price_columns):
                    result['price_range'] = {
                        'min': df[price_columns].min().min(),
                        'max': df[price_columns].max().max()
                    }
                
                # Check volume range
                if 'Volume' in df.columns:
                    result['volume_range'] = {
                        'min': df['Volume'].min(),
                        'max': df['Volume'].max(),
                        'mean': df['Volume'].mean()
                    }
                
                # Calculate quality score
                score = 100.0
                score -= len(result['missing_required']) * 20  # -20 per missing column
                if result['rows'] < 100:
                    score -= 20  # -20 for insufficient data
                if result['date_range'] and result['date_range']['days'] < 30:
                    score -= 10  # -10 for short time period
                
                result['quality_score'] = max(0, score)
                
                validation_results[key] = result
            
            return validation_results
            
        except Exception as e:
            self.logger.error(f"Error validating standardized data: {str(e)}")
            return {}

def main():
    """Main function to standardize all datasets"""
    standardizer = DataStandardizer()
    
    # Standardize datasets in the Datasets directory
    data_dir = os.path.join(os.path.dirname(__file__), '..', 'Datasets')
    output_dir = os.path.join(os.path.dirname(__file__), '..', 'data', 'standardized')
    
    if os.path.exists(data_dir):
        # Standardize all datasets
        standardized_data = standardizer.standardize_all_datasets(data_dir)
        
        # Save standardized data
        standardizer.save_standardized_data(standardized_data, output_dir)
        
        # Validate standardized data
        validation_results = standardizer.validate_standardized_data(standardized_data)
        
        # Print validation summary
        print("\n" + "="*60)
        print("📊 DATA STANDARDIZATION RESULTS")
        print("="*60)
        
        for key, result in validation_results.items():
            print(f"\n📁 {key}:")
            print(f"   • Rows: {result['rows']}")
            print(f"   • Columns: {result['columns']}")
            print(f"   • Quality Score: {result['quality_score']:.1f}%")
            
            if result['missing_required']:
                print(f"   • Missing: {result['missing_required']}")
            
            if result['date_range']:
                print(f"   • Date Range: {result['date_range']['start']} to {result['date_range']['end']}")
        
        print("="*60)
        
    else:
        print(f"Data directory not found: {data_dir}")

if __name__ == "__main__":
    main() 