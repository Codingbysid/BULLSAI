#!/usr/bin/env python3
"""
Data Quality Validation Script
"""

import pandas as pd
import os
from typing import Dict, List
from utils.enhanced_data_standardizer import EnhancedDataStandardizer

def validate_data_quality():
    """Validate data quality across all datasets"""
    standardizer = EnhancedDataStandardizer()
    
    datasets_dir = 'Datasets'
    standardized_dir = 'data/standardized'
    
    results = {
        'valid_files': [],
        'invalid_files': [],
        'quality_issues': []
    }
    
    for file in os.listdir(datasets_dir):
        if file.endswith(('.csv', '.xls', '.xlsx')):
            file_path = os.path.join(datasets_dir, file)
            
            try:
                # Load data
                if file.endswith('.csv'):
                    df = pd.read_csv(file_path)
                else:
                    df = pd.read_excel(file_path)
                
                # Validate and standardize
                standardized_df = standardizer.validate_and_standardize(df)
                
                # Save if valid
                output_path = os.path.join(standardized_dir, f"{os.path.splitext(file)[0]}_validated.csv")
                standardized_df.to_csv(output_path, index=False)
                
                results['valid_files'].append(file)
                print(f"✅ Validated: {file}")
                
            except Exception as e:
                results['invalid_files'].append(file)
                results['quality_issues'].append(f"{file}: {str(e)}")
                print(f"❌ Invalid: {file} - {str(e)}")
    
    return results

if __name__ == "__main__":
    results = validate_data_quality()
    print(f"\nValidation Complete:")
    print(f"Valid files: {len(results['valid_files'])}")
    print(f"Invalid files: {len(results['invalid_files'])}")
