#!/usr/bin/env python3
"""
Enhanced Data Standardizer with Strict Validation
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from utils.logger import get_logger

class EnhancedDataStandardizer:
    """Enhanced data standardizer with strict validation"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        
        # Strict required schema
        self.required_schema = {
            'Date': 'datetime64[ns]',
            'Open': 'float64',
            'High': 'float64', 
            'Low': 'float64',
            'Close': 'float64',
            'Volume': 'int64'
        }
        
        self.logger.info("Enhanced Data Standardizer initialized")
    
    def validate_and_standardize(self, df: pd.DataFrame, source_format: str = None) -> pd.DataFrame:
        """Validate and standardize dataframe with strict checks"""
        try:
            if df is None or df.empty:
                raise ValueError("Empty dataframe provided")
            
            # Detect format if not provided
            if source_format is None:
                source_format = self._detect_format(df)
            
            # Apply column mapping
            df = self._apply_column_mapping(df, source_format)
            
            # Strict validation
            df = self._strict_validation(df)
            
            # Data type conversion
            df = self._convert_data_types(df)
            
            # Data quality checks
            df = self._quality_checks(df)
            
            return df
            
        except Exception as e:
            self.logger.error(f"Validation failed: {str(e)}")
            raise
    
    def _detect_format(self, df: pd.DataFrame) -> str:
        """Detect data format"""
        columns = [col.lower() for col in df.columns]
        
        if all(col in columns for col in ['date', 'open', 'high', 'low', 'close', 'volume']):
            return 'standard'
        elif 'timestamp' in columns:
            return 'alpha_vantage'
        else:
            return 'unknown'
    
    def _apply_column_mapping(self, df: pd.DataFrame, source_format: str) -> pd.DataFrame:
        """Apply column mapping"""
        if source_format == 'alpha_vantage':
            df = df.rename(columns={'timestamp': 'Date'})
        
        return df
    
    def _strict_validation(self, df: pd.DataFrame) -> pd.DataFrame:
        """Strict validation of required columns"""
        missing_columns = [col for col in self.required_schema.keys() if col not in df.columns]
        
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        
        return df
    
    def _convert_data_types(self, df: pd.DataFrame) -> pd.DataFrame:
        """Convert data types"""
        # Convert Date
        df['Date'] = pd.to_datetime(df['Date'])
        
        # Convert numeric columns
        numeric_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
        for col in numeric_columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        return df
    
    def _quality_checks(self, df: pd.DataFrame) -> pd.DataFrame:
        """Quality checks and fixes"""
        # Remove rows with missing values
        df = df.dropna(subset=['Date', 'Open', 'High', 'Low', 'Close', 'Volume'])
        
        # Fix logical inconsistencies
        df['High'] = df[['High', 'Open', 'Close']].max(axis=1)
        df['Low'] = df[['Low', 'Open', 'Close']].min(axis=1)
        
        # Ensure positive values
        df['Volume'] = df['Volume'].abs()
        price_columns = ['Open', 'High', 'Low', 'Close']
        for col in price_columns:
            df[col] = df[col].abs()
        
        return df
