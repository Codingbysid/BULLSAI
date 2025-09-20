#!/usr/bin/env python3
"""
Data Pipeline Fix Script
Fixes data pipeline inconsistencies by auditing, standardizing, and cleaning all data sources.
"""

import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional
import shutil
import warnings
warnings.filterwarnings('ignore')

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.data_standardizer import DataStandardizer
from utils.logger import get_logger

class DataPipelineFixer:
    """Comprehensive data pipeline fixer"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.standardizer = DataStandardizer()
        
        # Define required schema
        self.required_schema = {
            'Date': 'datetime64[ns]',
            'Open': 'float64',
            'High': 'float64', 
            'Low': 'float64',
            'Close': 'float64',
            'Volume': 'int64'
        }
        
        # Optional columns
        self.optional_schema = {
            'Adj_Close': 'float64',
            'Dividends': 'float64',
            'Stock_Splits': 'float64'
        }
        
        # Directories
        self.datasets_dir = 'Datasets'
        self.data_dir = 'data'
        self.standardized_dir = os.path.join(self.data_dir, 'standardized')
        self.backup_dir = os.path.join(self.data_dir, 'backup')
        
        # Create directories if they don't exist
        os.makedirs(self.standardized_dir, exist_ok=True)
        os.makedirs(self.backup_dir, exist_ok=True)
        
        self.logger.info("Data Pipeline Fixer initialized")
    
    def audit_data_sources(self) -> Dict[str, Any]:
        """Audit all data sources for schema inconsistencies"""
        self.logger.info("🔍 Auditing all data sources...")
        
        audit_results = {
            'total_files': 0,
            'valid_files': 0,
            'invalid_files': 0,
            'schema_issues': [],
            'data_quality_issues': [],
            'file_details': {}
        }
        
        # Get all data files
        data_files = []
        for file in os.listdir(self.datasets_dir):
            if file.endswith(('.csv', '.xls', '.xlsx')):
                data_files.append(file)
        
        audit_results['total_files'] = len(data_files)
        
        for file in data_files:
            file_path = os.path.join(self.datasets_dir, file)
            self.logger.info(f"Auditing: {file}")
            
            try:
                # Load data
                if file.endswith('.csv'):
                    df = pd.read_csv(file_path)
                elif file.endswith(('.xls', '.xlsx')):
                    df = pd.read_excel(file_path)
                else:
                    continue
                
                # Analyze schema
                schema_analysis = self._analyze_schema(df, file)
                audit_results['file_details'][file] = schema_analysis
                
                if schema_analysis['is_valid']:
                    audit_results['valid_files'] += 1
                else:
                    audit_results['invalid_files'] += 1
                    audit_results['schema_issues'].append({
                        'file': file,
                        'issues': schema_analysis['issues']
                    })
                
                # Check data quality
                quality_issues = self._check_data_quality(df, file)
                if quality_issues:
                    audit_results['data_quality_issues'].append({
                        'file': file,
                        'issues': quality_issues
                    })
                
            except Exception as e:
                self.logger.error(f"Error auditing {file}: {str(e)}")
                audit_results['invalid_files'] += 1
                audit_results['schema_issues'].append({
                    'file': file,
                    'issues': [f"Failed to load: {str(e)}"]
                })
        
        return audit_results
    
    def _analyze_schema(self, df: pd.DataFrame, filename: str) -> Dict[str, Any]:
        """Analyze schema of a dataframe"""
        analysis = {
            'filename': filename,
            'rows': len(df),
            'columns': list(df.columns),
            'data_types': df.dtypes.to_dict(),
            'missing_columns': [],
            'extra_columns': [],
            'type_mismatches': [],
            'is_valid': True,
            'issues': []
        }
        
        # Check required columns
        for col in self.required_schema.keys():
            if col not in df.columns:
                analysis['missing_columns'].append(col)
                analysis['is_valid'] = False
                analysis['issues'].append(f"Missing required column: {col}")
        
        # Check for extra columns
        for col in df.columns:
            if col not in self.required_schema and col not in self.optional_schema:
                analysis['extra_columns'].append(col)
        
        # Check data types
        for col, expected_type in self.required_schema.items():
            if col in df.columns:
                actual_type = str(df[col].dtype)
                if actual_type != expected_type:
                    analysis['type_mismatches'].append({
                        'column': col,
                        'expected': expected_type,
                        'actual': actual_type
                    })
                    analysis['issues'].append(f"Type mismatch in {col}: expected {expected_type}, got {actual_type}")
        
        return analysis
    
    def _check_data_quality(self, df: pd.DataFrame, filename: str) -> List[str]:
        """Check data quality issues"""
        issues = []
        
        # Check for missing values in required columns
        for col in self.required_schema.keys():
            if col in df.columns:
                missing_count = df[col].isnull().sum()
                if missing_count > 0:
                    issues.append(f"Missing values in {col}: {missing_count}")
        
        # Check for logical inconsistencies
        if all(col in df.columns for col in ['High', 'Low']):
            invalid_high_low = (df['High'] < df['Low']).sum()
            if invalid_high_low > 0:
                issues.append(f"High < Low in {invalid_high_low} rows")
        
        if all(col in df.columns for col in ['Open', 'High', 'Low', 'Close']):
            invalid_high = ((df['High'] < df['Open']) | (df['High'] < df['Close'])).sum()
            invalid_low = ((df['Low'] > df['Open']) | (df['Low'] > df['Close'])).sum()
            if invalid_high > 0:
                issues.append(f"High < Open/Close in {invalid_high} rows")
            if invalid_low > 0:
                issues.append(f"Low > Open/Close in {invalid_low} rows")
        
        # Check for negative values
        if 'Volume' in df.columns:
            negative_volume = (df['Volume'] < 0).sum()
            if negative_volume > 0:
                issues.append(f"Negative volume in {negative_volume} rows")
        
        price_columns = ['Open', 'High', 'Low', 'Close']
        for col in price_columns:
            if col in df.columns:
                negative_prices = (df[col] < 0).sum()
                if negative_prices > 0:
                    issues.append(f"Negative prices in {col}: {negative_prices} rows")
        
        return issues
    
    def standardize_all_datasets(self) -> Dict[str, pd.DataFrame]:
        """Standardize all datasets to unified schema"""
        self.logger.info("🔄 Standardizing all datasets...")
        
        standardized_data = {}
        
        # Get all data files
        data_files = []
        for file in os.listdir(self.datasets_dir):
            if file.endswith(('.csv', '.xls', '.xlsx')):
                data_files.append(file)
        
        for file in data_files:
            file_path = os.path.join(self.datasets_dir, file)
            self.logger.info(f"Standardizing: {file}")
            
            try:
                # Load data
                if file.endswith('.csv'):
                    df = pd.read_csv(file_path)
                elif file.endswith(('.xls', '.xlsx')):
                    df = pd.read_excel(file_path)
                else:
                    continue
                
                # Detect format and standardize
                source_format = self.standardizer.detect_data_format(df)
                standardized_df = self.standardizer.standardize_dataframe(df, source_format)
                
                if not standardized_df.empty:
                    # Use filename as key (without extension)
                    key = os.path.splitext(file)[0]
                    standardized_data[key] = standardized_df
                    
                    # Save standardized data
                    output_path = os.path.join(self.standardized_dir, f"{key}_standardized.csv")
                    standardized_df.to_csv(output_path, index=False)
                    
                    self.logger.info(f"✅ Standardized {file}: {standardized_df.shape}")
                else:
                    self.logger.warning(f"⚠️ Failed to standardize {file}")
                
            except Exception as e:
                self.logger.error(f"Error standardizing {file}: {str(e)}")
                continue
        
        return standardized_data
    
    def remove_bad_data_files(self, audit_results: Dict[str, Any]) -> List[str]:
        """Remove or archive data files that don't match required schema"""
        self.logger.info("🗑️ Removing bad data files...")
        
        removed_files = []
        
        for issue in audit_results['schema_issues']:
            file = issue['file']
            file_path = os.path.join(self.datasets_dir, file)
            
            # Check if file has critical issues
            critical_issues = [
                'Failed to load',
                'Missing required column: Date',
                'Missing required column: Close'
            ]
            
            has_critical_issue = any(
                any(critical in issue_desc for issue_desc in issue['issues'])
                for critical in critical_issues
            )
            
            if has_critical_issue:
                # Move to backup instead of deleting
                backup_path = os.path.join(self.backup_dir, file)
                shutil.move(file_path, backup_path)
                removed_files.append(file)
                self.logger.info(f"📦 Moved {file} to backup (critical issues)")
        
        return removed_files
    
    def delete_unnecessary_files(self) -> List[str]:
        """Delete unnecessary files that could interfere with the pipeline"""
        self.logger.info("🧹 Cleaning unnecessary files...")
        
        deleted_files = []
        
        # Patterns of files to delete
        patterns_to_delete = [
            '*.log',
            '*.tmp',
            '*.temp',
            '*~',
            '.DS_Store',
            'Thumbs.db'
        ]
        
        # Check data directories
        directories_to_clean = [self.data_dir, self.datasets_dir]
        
        for directory in directories_to_clean:
            if os.path.exists(directory):
                for file in os.listdir(directory):
                    file_path = os.path.join(directory, file)
                    
                    # Check if file matches patterns to delete
                    should_delete = any(
                        file.endswith(pattern.replace('*', '')) or 
                        file.startswith(pattern.replace('*', ''))
                        for pattern in patterns_to_delete
                    )
                    
                    if should_delete and os.path.isfile(file_path):
                        os.remove(file_path)
                        deleted_files.append(file_path)
                        self.logger.info(f"🗑️ Deleted: {file_path}")
        
        return deleted_files
    
    def update_ingestion_scripts(self) -> bool:
        """Update data ingestion scripts to enforce schema validation"""
        self.logger.info("🔧 Updating ingestion scripts...")
        
        try:
            # Update the data standardizer to be more strict
            self._update_data_standardizer()
            
            # Create a new validation script
            self._create_validation_script()
            
            # Update migration script
            self._update_migration_script()
            
            self.logger.info("✅ Ingestion scripts updated")
            return True
            
        except Exception as e:
            self.logger.error(f"Error updating ingestion scripts: {str(e)}")
            return False
    
    def _update_data_standardizer(self):
        """Update the data standardizer with stricter validation"""
        # This would update the existing data_standardizer.py
        # For now, we'll create an enhanced version
        enhanced_standardizer_path = os.path.join('utils', 'enhanced_data_standardizer.py')
        
        enhanced_code = '''#!/usr/bin/env python3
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
'''
        
        with open(enhanced_standardizer_path, 'w') as f:
            f.write(enhanced_code)
        
        self.logger.info(f"Created enhanced data standardizer: {enhanced_standardizer_path}")
    
    def _create_validation_script(self):
        """Create a validation script for data quality"""
        validation_script_path = 'validate_data_quality.py'
        
        validation_code = '''#!/usr/bin/env python3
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
    print(f"\\nValidation Complete:")
    print(f"Valid files: {len(results['valid_files'])}")
    print(f"Invalid files: {len(results['invalid_files'])}")
'''
        
        with open(validation_script_path, 'w') as f:
            f.write(validation_code)
        
        self.logger.info(f"Created validation script: {validation_script_path}")
    
    def _update_migration_script(self):
        """Update the migration script with better error handling"""
        migration_script_path = 'migrate_csv_to_supabase.py'
        
        if os.path.exists(migration_script_path):
            # Read existing script
            with open(migration_script_path, 'r') as f:
                content = f.read()
            
            # Add enhanced validation
            enhanced_content = content.replace(
                'df = standardizer.standardize_dataframe(df, source_format=\'csv_generic\')',
                '''# Enhanced validation
try:
    df = standardizer.standardize_dataframe(df, source_format='csv_generic')
    if df.empty:
        print(f"[ERROR] {ticker}: Standardization resulted in empty dataframe")
        continue
except Exception as e:
    print(f"[ERROR] {ticker}: Standardization failed - {e}")
    continue'''
            )
            
            with open(migration_script_path, 'w') as f:
                f.write(enhanced_content)
            
            self.logger.info(f"Updated migration script: {migration_script_path}")
    
    def generate_report(self, audit_results: Dict[str, Any], 
                       standardized_data: Dict[str, pd.DataFrame],
                       removed_files: List[str],
                       deleted_files: List[str]) -> str:
        """Generate a comprehensive report"""
        report = f"""
# Data Pipeline Fix Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Summary
- Total files audited: {audit_results['total_files']}
- Valid files: {audit_results['valid_files']}
- Invalid files: {audit_results['invalid_files']}
- Files standardized: {len(standardized_data)}
- Files removed/archived: {len(removed_files)}
- Unnecessary files deleted: {len(deleted_files)}

## Schema Issues Found
"""
        
        for issue in audit_results['schema_issues']:
            report += f"\n### {issue['file']}\n"
            for problem in issue['issues']:
                report += f"- {problem}\n"
        
        report += "\n## Data Quality Issues\n"
        for issue in audit_results['data_quality_issues']:
            report += f"\n### {issue['file']}\n"
            for problem in issue['issues']:
                report += f"- {problem}\n"
        
        report += "\n## Standardized Datasets\n"
        for key, df in standardized_data.items():
            report += f"- {key}: {df.shape[0]} rows, {df.shape[1]} columns\n"
        
        report += "\n## Files Removed/Archived\n"
        for file in removed_files:
            report += f"- {file}\n"
        
        report += "\n## Unnecessary Files Deleted\n"
        for file in deleted_files:
            report += f"- {file}\n"
        
        return report
    
    def run_complete_fix(self) -> Dict[str, Any]:
        """Run the complete data pipeline fix"""
        self.logger.info("🚀 Starting complete data pipeline fix...")
        
        results = {
            'audit_results': None,
            'standardized_data': {},
            'removed_files': [],
            'deleted_files': [],
            'scripts_updated': False,
            'report': ""
        }
        
        try:
            # Step 1: Audit all data sources
            self.logger.info("Step 1: Auditing data sources...")
            results['audit_results'] = self.audit_data_sources()
            
            # Step 2: Standardize all datasets
            self.logger.info("Step 2: Standardizing datasets...")
            results['standardized_data'] = self.standardize_all_datasets()
            
            # Step 3: Remove bad data files
            self.logger.info("Step 3: Removing bad data files...")
            results['removed_files'] = self.remove_bad_data_files(results['audit_results'])
            
            # Step 4: Delete unnecessary files
            self.logger.info("Step 4: Cleaning unnecessary files...")
            results['deleted_files'] = self.delete_unnecessary_files()
            
            # Step 5: Update ingestion scripts
            self.logger.info("Step 5: Updating ingestion scripts...")
            results['scripts_updated'] = self.update_ingestion_scripts()
            
            # Step 6: Generate report
            self.logger.info("Step 6: Generating report...")
            results['report'] = self.generate_report(
                results['audit_results'],
                results['standardized_data'],
                results['removed_files'],
                results['deleted_files']
            )
            
            # Save report
            report_path = 'DATA_PIPELINE_FIX_REPORT.md'
            with open(report_path, 'w') as f:
                f.write(results['report'])
            
            self.logger.info(f"✅ Complete fix finished. Report saved to: {report_path}")
            
        except Exception as e:
            self.logger.error(f"Error in complete fix: {str(e)}")
            results['error'] = str(e)
        
        return results

def main():
    """Main function"""
    fixer = DataPipelineFixer()
    results = fixer.run_complete_fix()
    
    # Print summary
    print("\n" + "="*60)
    print("📊 DATA PIPELINE FIX SUMMARY")
    print("="*60)
    
    if 'error' in results:
        print(f"❌ Error: {results['error']}")
    else:
        audit = results['audit_results']
        print(f"📁 Files audited: {audit['total_files']}")
        print(f"✅ Valid files: {audit['valid_files']}")
        print(f"❌ Invalid files: {audit['invalid_files']}")
        print(f"🔄 Files standardized: {len(results['standardized_data'])}")
        print(f"🗑️ Files removed: {len(results['removed_files'])}")
        print(f"🧹 Files cleaned: {len(results['deleted_files'])}")
        print(f"🔧 Scripts updated: {'Yes' if results['scripts_updated'] else 'No'}")
    
    print("="*60)

if __name__ == "__main__":
    main() 