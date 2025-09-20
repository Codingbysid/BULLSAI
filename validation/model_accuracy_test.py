#!/usr/bin/env python3
"""
Model Accuracy Validation Framework
Comprehensive testing and validation of all AI models in the trading system
"""

import os
import sys
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any, Optional
import warnings
warnings.filterwarnings('ignore')

# Add parent directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'Python_RL'))
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

try:
    from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, precision_recall_fscore_support
    from sklearn.model_selection import train_test_split, cross_val_score
    from sklearn.preprocessing import StandardScaler
    import matplotlib.pyplot as plt
    import seaborn as sns
    PLOTTING_AVAILABLE = True
except ImportError:
    PLOTTING_AVAILABLE = False
    print("Warning: matplotlib/seaborn not available. Plots will be skipped.")

from utils.logger import get_logger

class ModelAccuracyValidator:
    """Comprehensive model accuracy validation framework"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.results = {}
        self.test_data = {}
        self.validation_results = {}
        
        # Supported tickers for testing
        self.supported_tickers = ['AAPL', 'MSFT', 'TSLA', 'GOOGL', 'AMZN', 'NVDA']
        
        # Performance thresholds
        self.accuracy_threshold = 0.80  # 80% minimum accuracy
        self.precision_threshold = 0.75  # 75% minimum precision
        self.recall_threshold = 0.70    # 70% minimum recall
        
        self.logger.info("Model Accuracy Validator initialized")
    
    def load_test_data(self) -> bool:
        """Load test data from various sources"""
        try:
            self.logger.info("Loading test data...")
            
            # Load historical data from Datasets
            dataset_path = os.path.join(os.path.dirname(__file__), '..', 'Datasets')
            
            # Load CSV files
            csv_files = [f for f in os.listdir(dataset_path) if f.endswith('.csv')]
            
            for csv_file in csv_files:
                ticker = csv_file.replace('.csv', '').upper()
                if ticker in self.supported_tickers:
                    file_path = os.path.join(dataset_path, csv_file)
                    try:
                        df = pd.read_csv(file_path)
                        self.test_data[ticker] = df
                        self.logger.info(f"Loaded {ticker} data: {len(df)} rows")
                    except Exception as e:
                        self.logger.error(f"Error loading {csv_file}: {str(e)}")
            
            # Load Excel files
            excel_files = [f for f in os.listdir(dataset_path) if f.endswith('.xls') or f.endswith('.xlsx')]
            
            for excel_file in excel_files:
                ticker = excel_file.replace('.xls', '').replace('.xlsx', '').upper()
                if ticker in self.supported_tickers:
                    file_path = os.path.join(dataset_path, excel_file)
                    try:
                        df = pd.read_excel(file_path)
                        self.test_data[ticker] = df
                        self.logger.info(f"Loaded {ticker} data: {len(df)} rows")
                    except Exception as e:
                        self.logger.error(f"Error loading {excel_file}: {str(e)}")
            
            # Load the comprehensive dataset
            comprehensive_file = os.path.join(dataset_path, '15 Years Stock Data of NVDA AAPL MSFT GOOGL and AMZN.csv')
            if os.path.exists(comprehensive_file):
                try:
                    df = pd.read_csv(comprehensive_file)
                    self.test_data['comprehensive'] = df
                    self.logger.info(f"Loaded comprehensive data: {len(df)} rows")
                except Exception as e:
                    self.logger.error(f"Error loading comprehensive data: {str(e)}")
            
            return len(self.test_data) > 0
            
        except Exception as e:
            self.logger.error(f"Error loading test data: {str(e)}")
            return False
    
    def prepare_features(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare features and labels for model testing"""
        try:
            # Ensure we have required columns
            required_columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                self.logger.warning(f"Missing columns: {missing_columns}")
                return None, None
            
            # Sort by date
            df = df.sort_values('Date').reset_index(drop=True)
            
            # Calculate technical indicators
            df = self._calculate_technical_indicators(df)
            
            # Create target labels (next day price movement)
            df['Price_Change'] = df['Close'].pct_change()
            df['Target'] = np.where(df['Price_Change'] > 0.02, 'BUY',
                                  np.where(df['Price_Change'] < -0.02, 'SELL', 'HOLD'))
            
            # Remove rows with NaN values
            df = df.dropna()
            
            if len(df) < 100:
                self.logger.warning(f"Insufficient data after preprocessing: {len(df)} rows")
                return None, None
            
            # Select features for model testing
            feature_columns = [
                'SMA_5', 'SMA_10', 'SMA_20', 'EMA_12', 'EMA_26',
                'RSI', 'MACD', 'MACD_Signal', 'MACD_Histogram',
                'BB_Width', 'BB_Position', 'Volatility', 'ATR',
                'Volume_Ratio', 'Price_Change_5', 'Price_Change_10'
            ]
            
            # Filter to available features
            available_features = [col for col in feature_columns if col in df.columns]
            
            if len(available_features) < 10:
                self.logger.warning(f"Insufficient features available: {len(available_features)}")
                return None, None
            
            X = df[available_features].values
            y = df['Target'].values
            
            return X, y
            
        except Exception as e:
            self.logger.error(f"Error preparing features: {str(e)}")
            return None, None
    
    def _calculate_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate technical indicators for feature engineering"""
        try:
            # Simple Moving Averages
            df['SMA_5'] = df['Close'].rolling(window=5).mean()
            df['SMA_10'] = df['Close'].rolling(window=10).mean()
            df['SMA_20'] = df['Close'].rolling(window=20).mean()
            
            # Exponential Moving Averages
            df['EMA_12'] = df['Close'].ewm(span=12).mean()
            df['EMA_26'] = df['Close'].ewm(span=26).mean()
            
            # RSI
            delta = df['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            df['RSI'] = 100 - (100 / (1 + rs))
            
            # MACD
            df['MACD'] = df['EMA_12'] - df['EMA_26']
            df['MACD_Signal'] = df['MACD'].ewm(span=9).mean()
            df['MACD_Histogram'] = df['MACD'] - df['MACD_Signal']
            
            # Bollinger Bands
            df['BB_Middle'] = df['Close'].rolling(window=20).mean()
            bb_std = df['Close'].rolling(window=20).std()
            df['BB_Upper'] = df['BB_Middle'] + (bb_std * 2)
            df['BB_Lower'] = df['BB_Middle'] - (bb_std * 2)
            df['BB_Width'] = (df['BB_Upper'] - df['BB_Lower']) / df['BB_Middle']
            df['BB_Position'] = (df['Close'] - df['BB_Lower']) / (df['BB_Upper'] - df['BB_Lower'])
            
            # Volatility
            df['Volatility'] = df['Close'].rolling(window=20).std()
            
            # ATR (Average True Range)
            high_low = df['High'] - df['Low']
            high_close = np.abs(df['High'] - df['Close'].shift())
            low_close = np.abs(df['Low'] - df['Close'].shift())
            true_range = np.maximum(high_low, np.maximum(high_close, low_close))
            df['ATR'] = true_range.rolling(window=14).mean()
            
            # Volume Ratio
            df['Volume_Ratio'] = df['Volume'] / df['Volume'].rolling(window=20).mean()
            
            # Price Changes
            df['Price_Change_5'] = df['Close'].pct_change(periods=5)
            df['Price_Change_10'] = df['Close'].pct_change(periods=10)
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error calculating technical indicators: {str(e)}")
            return df
    
    def test_model_accuracy(self, model_name: str, X: np.ndarray, y: np.ndarray) -> Dict[str, Any]:
        """Test individual model accuracy"""
        try:
            from sklearn.ensemble import RandomForestClassifier
            from sklearn.linear_model import LogisticRegression
            from sklearn.svm import SVC
            from sklearn.neural_network import MLPClassifier
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            # Scale features
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            
            # Initialize models
            models = {
                'random_forest': RandomForestClassifier(n_estimators=100, random_state=42),
                'logistic_regression': LogisticRegression(random_state=42, max_iter=1000),
                'svm': SVC(random_state=42, probability=True),
                'neural_network': MLPClassifier(hidden_layer_sizes=(100, 50), random_state=42, max_iter=1000)
            }
            
            results = {}
            
            for model_key, model in models.items():
                try:
                    # Train model
                    model.fit(X_train_scaled, y_train)
                    
                    # Make predictions
                    y_pred = model.predict(X_test_scaled)
                    y_pred_proba = model.predict_proba(X_test_scaled)
                    
                    # Calculate metrics
                    accuracy = accuracy_score(y_test, y_pred)
                    precision, recall, f1, _ = precision_recall_fscore_support(y_test, y_pred, average='weighted')
                    
                    # Cross-validation
                    cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5)
                    
                    results[model_key] = {
                        'accuracy': accuracy,
                        'precision': precision,
                        'recall': recall,
                        'f1_score': f1,
                        'cv_mean': cv_scores.mean(),
                        'cv_std': cv_scores.std(),
                        'predictions': y_pred,
                        'probabilities': y_pred_proba,
                        'true_labels': y_test
                    }
                    
                    self.logger.info(f"{model_key} - Accuracy: {accuracy:.3f}, F1: {f1:.3f}")
                    
                except Exception as e:
                    self.logger.error(f"Error testing {model_key}: {str(e)}")
                    results[model_key] = {'error': str(e)}
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error in model accuracy test: {str(e)}")
            return {'error': str(e)}
    
    def validate_ensemble_performance(self, individual_results: Dict[str, Any]) -> Dict[str, Any]:
        """Validate ensemble performance"""
        try:
            # Simple ensemble voting
            predictions = {}
            probabilities = {}
            
            for model_name, result in individual_results.items():
                if 'error' not in result:
                    predictions[model_name] = result['predictions']
                    probabilities[model_name] = result['probabilities']
            
            if not predictions:
                return {'error': 'No valid models for ensemble'}
            
            # Ensemble voting
            ensemble_predictions = []
            for i in range(len(list(predictions.values())[0])):
                votes = {'BUY': 0, 'SELL': 0, 'HOLD': 0}
                for model_preds in predictions.values():
                    votes[model_preds[i]] += 1
                ensemble_predictions.append(max(votes, key=votes.get))
            
            # Calculate ensemble metrics
            true_labels = list(individual_results.values())[0]['true_labels']
            accuracy = accuracy_score(true_labels, ensemble_predictions)
            precision, recall, f1, _ = precision_recall_fscore_support(true_labels, ensemble_predictions, average='weighted')
            
            return {
                'ensemble_accuracy': accuracy,
                'ensemble_precision': precision,
                'ensemble_recall': recall,
                'ensemble_f1': f1,
                'model_count': len(predictions),
                'ensemble_predictions': ensemble_predictions,
                'true_labels': true_labels
            }
            
        except Exception as e:
            self.logger.error(f"Error in ensemble validation: {str(e)}")
            return {'error': str(e)}
    
    def generate_accuracy_report(self) -> Dict[str, Any]:
        """Generate comprehensive accuracy report"""
        try:
            report = {
                'timestamp': datetime.now().isoformat(),
                'summary': {},
                'detailed_results': {},
                'recommendations': []
            }
            
            total_models_tested = 0
            models_passing_threshold = 0
            
            for ticker, data in self.test_data.items():
                self.logger.info(f"Testing models on {ticker} data...")
                
                X, y = self.prepare_features(data)
                if X is None or y is None:
                    continue
                
                # Test individual models
                individual_results = self.test_model_accuracy(f"{ticker}_models", X, y)
                
                # Test ensemble
                ensemble_results = self.validate_ensemble_performance(individual_results)
                
                # Store results
                report['detailed_results'][ticker] = {
                    'individual_models': individual_results,
                    'ensemble': ensemble_results,
                    'data_points': len(X),
                    'feature_count': X.shape[1]
                }
                
                # Count models
                for model_name, result in individual_results.items():
                    if 'error' not in result:
                        total_models_tested += 1
                        if result['accuracy'] >= self.accuracy_threshold:
                            models_passing_threshold += 1
                
                # Check ensemble performance
                if 'error' not in ensemble_results:
                    if ensemble_results['ensemble_accuracy'] >= self.accuracy_threshold:
                        models_passing_threshold += 1
                    total_models_tested += 1
            
            # Generate summary
            report['summary'] = {
                'total_models_tested': total_models_tested,
                'models_passing_threshold': models_passing_threshold,
                'pass_rate': models_passing_threshold / total_models_tested if total_models_tested > 0 else 0,
                'accuracy_threshold': self.accuracy_threshold,
                'precision_threshold': self.precision_threshold,
                'recall_threshold': self.recall_threshold
            }
            
            # Generate recommendations
            if report['summary']['pass_rate'] < 0.8:
                report['recommendations'].append("Model accuracy below target. Consider feature engineering improvements.")
            
            if total_models_tested < 10:
                report['recommendations'].append("Limited model testing. Increase test coverage.")
            
            return report
            
        except Exception as e:
            self.logger.error(f"Error generating accuracy report: {str(e)}")
            return {'error': str(e)}
    
    def save_results(self, results: Dict[str, Any], filename: str = None):
        """Save validation results to file"""
        try:
            if filename is None:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"validation_results_{timestamp}.json"
            
            filepath = os.path.join(os.path.dirname(__file__), filename)
            
            with open(filepath, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            
            self.logger.info(f"Results saved to {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error saving results: {str(e)}")
            return None
    
    def run_full_validation(self) -> Dict[str, Any]:
        """Run complete model validation"""
        try:
            self.logger.info("Starting full model validation...")
            
            # Load test data
            if not self.load_test_data():
                return {'error': 'Failed to load test data'}
            
            # Generate accuracy report
            report = self.generate_accuracy_report()
            
            # Save results
            self.save_results(report)
            
            # Print summary
            self._print_validation_summary(report)
            
            return report
            
        except Exception as e:
            self.logger.error(f"Error in full validation: {str(e)}")
            return {'error': str(e)}
    
    def _print_validation_summary(self, report: Dict[str, Any]):
        """Print validation summary"""
        if 'error' in report:
            print(f"❌ Validation failed: {report['error']}")
            return
        
        summary = report['summary']
        print("\n" + "="*60)
        print("🎯 MODEL ACCURACY VALIDATION RESULTS")
        print("="*60)
        print(f"📊 Total Models Tested: {summary['total_models_tested']}")
        print(f"✅ Models Passing Threshold: {summary['models_passing_threshold']}")
        print(f"📈 Pass Rate: {summary['pass_rate']:.1%}")
        print(f"🎯 Accuracy Threshold: {summary['accuracy_threshold']:.1%}")
        print(f"📋 Datasets Tested: {len(report['detailed_results'])}")
        
        if report['recommendations']:
            print(f"\n💡 Recommendations:")
            for rec in report['recommendations']:
                print(f"   • {rec}")
        
        print("="*60)

def main():
    """Main validation function"""
    validator = ModelAccuracyValidator()
    results = validator.run_full_validation()
    
    if 'error' not in results:
        print("✅ Model validation completed successfully!")
    else:
        print(f"❌ Model validation failed: {results['error']}")

if __name__ == "__main__":
    main() 