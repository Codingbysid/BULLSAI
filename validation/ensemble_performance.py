#!/usr/bin/env python3
"""
Ensemble Performance Validation Framework
Comprehensive testing and validation of ensemble model performance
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
    from sklearn.ensemble import RandomForestClassifier, VotingClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.svm import SVC
    from sklearn.neural_network import MLPClassifier
    from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
    from sklearn.model_selection import cross_val_score, StratifiedKFold
    from sklearn.preprocessing import StandardScaler
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    print("Warning: scikit-learn not available. ML functionality will be limited.")

from utils.logger import get_logger

class EnsemblePerformanceValidator:
    """Comprehensive ensemble performance validation framework"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.ensemble_results = {}
        self.individual_model_results = {}
        self.performance_metrics = {}
        
        # Ensemble configuration
        self.ensemble_methods = ['voting', 'stacking', 'weighted_average']
        self.cross_validation_folds = 5
        
        # Performance thresholds
        self.min_ensemble_accuracy = 0.85  # 85% minimum accuracy
        self.min_ensemble_improvement = 0.05  # 5% improvement over best individual model
        self.max_ensemble_variance = 0.10  # 10% maximum variance in predictions
        
        self.logger.info("Ensemble Performance Validator initialized")
    
    def load_test_data(self) -> Tuple[np.ndarray, np.ndarray]:
        """Load and prepare test data for ensemble validation"""
        try:
            self.logger.info("Loading test data for ensemble validation...")
            
            # Load comprehensive dataset
            dataset_path = os.path.join(os.path.dirname(__file__), '..', 'Datasets')
            comprehensive_file = os.path.join(dataset_path, '15 Years Stock Data of NVDA AAPL MSFT GOOGL and AMZN.csv')
            
            if os.path.exists(comprehensive_file):
                df = pd.read_csv(comprehensive_file)
                self.logger.info(f"Loaded comprehensive dataset: {len(df)} rows")
            else:
                # Fallback to individual files
                df = self._load_combined_datasets(dataset_path)
            
            if df is None or len(df) == 0:
                return None, None
            
            # Prepare features and labels
            X, y = self._prepare_ensemble_features(df)
            
            return X, y
            
        except Exception as e:
            self.logger.error(f"Error loading test data: {str(e)}")
            return None, None
    
    def _load_combined_datasets(self, dataset_path: str) -> pd.DataFrame:
        """Load and combine multiple datasets"""
        try:
            combined_data = []
            
            # Load CSV files
            csv_files = [f for f in os.listdir(dataset_path) if f.endswith('.csv')]
            
            for csv_file in csv_files:
                file_path = os.path.join(dataset_path, csv_file)
                try:
                    df = pd.read_csv(file_path)
                    df['Source'] = csv_file.replace('.csv', '')
                    combined_data.append(df)
                except Exception as e:
                    self.logger.error(f"Error loading {csv_file}: {str(e)}")
            
            if combined_data:
                return pd.concat(combined_data, ignore_index=True)
            else:
                return None
                
        except Exception as e:
            self.logger.error(f"Error combining datasets: {str(e)}")
            return None
    
    def _prepare_ensemble_features(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare features and labels for ensemble validation"""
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
            df = self._calculate_ensemble_indicators(df)
            
            # Create target labels (next day price movement)
            df['Price_Change'] = df['Close'].pct_change()
            df['Target'] = np.where(df['Price_Change'] > 0.02, 'BUY',
                                  np.where(df['Price_Change'] < -0.02, 'SELL', 'HOLD'))
            
            # Remove rows with NaN values
            df = df.dropna()
            
            if len(df) < 1000:
                self.logger.warning(f"Insufficient data after preprocessing: {len(df)} rows")
                return None, None
            
            # Select features for ensemble testing
            feature_columns = [
                'SMA_5', 'SMA_10', 'SMA_20', 'EMA_12', 'EMA_26',
                'RSI', 'MACD', 'MACD_Signal', 'MACD_Histogram',
                'BB_Width', 'BB_Position', 'Volatility', 'ATR',
                'Volume_Ratio', 'Price_Change_5', 'Price_Change_10',
                'Price_Position', 'Volume_Spike', 'RSI_Extreme'
            ]
            
            # Filter to available features
            available_features = [col for col in feature_columns if col in df.columns]
            
            if len(available_features) < 10:
                self.logger.warning(f"Insufficient features available: {len(available_features)}")
                return None, None
            
            X = df[available_features].values
            y = df['Target'].values
            
            self.logger.info(f"Prepared features: {X.shape[0]} samples, {X.shape[1]} features")
            self.logger.info(f"Target distribution: {np.bincount(pd.Categorical(y).codes)}")
            
            return X, y
            
        except Exception as e:
            self.logger.error(f"Error preparing ensemble features: {str(e)}")
            return None, None
    
    def _calculate_ensemble_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate comprehensive technical indicators for ensemble"""
        try:
            # Copy dataframe to avoid modifying original
            indicators = df.copy()
            
            # Basic moving averages
            indicators['SMA_5'] = indicators['Close'].rolling(window=5).mean()
            indicators['SMA_10'] = indicators['Close'].rolling(window=10).mean()
            indicators['SMA_20'] = indicators['Close'].rolling(window=20).mean()
            indicators['EMA_12'] = indicators['Close'].ewm(span=12).mean()
            indicators['EMA_26'] = indicators['Close'].ewm(span=26).mean()
            
            # RSI
            delta = indicators['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            indicators['RSI'] = 100 - (100 / (1 + rs))
            
            # RSI extremes
            indicators['RSI_Extreme'] = np.where(
                (indicators['RSI'] < 30) | (indicators['RSI'] > 70), 1, 0
            )
            
            # MACD
            indicators['MACD'] = indicators['EMA_12'] - indicators['EMA_26']
            indicators['MACD_Signal'] = indicators['MACD'].ewm(span=9).mean()
            indicators['MACD_Histogram'] = indicators['MACD'] - indicators['MACD_Signal']
            
            # Bollinger Bands
            indicators['BB_Middle'] = indicators['Close'].rolling(window=20).mean()
            bb_std = indicators['Close'].rolling(window=20).std()
            indicators['BB_Upper'] = indicators['BB_Middle'] + (bb_std * 2)
            indicators['BB_Lower'] = indicators['BB_Middle'] - (bb_std * 2)
            indicators['BB_Width'] = (indicators['BB_Upper'] - indicators['BB_Lower']) / indicators['BB_Middle']
            indicators['BB_Position'] = (indicators['Close'] - indicators['BB_Lower']) / (indicators['BB_Upper'] - indicators['BB_Lower'])
            
            # Volatility
            indicators['Volatility'] = indicators['Close'].rolling(window=20).std()
            
            # ATR
            high_low = indicators['High'] - indicators['Low']
            high_close = np.abs(indicators['High'] - indicators['Close'].shift())
            low_close = np.abs(indicators['Low'] - indicators['Close'].shift())
            true_range = np.maximum(high_low, np.maximum(high_close, low_close))
            indicators['ATR'] = true_range.rolling(window=14).mean()
            
            # Volume indicators
            indicators['Volume_Ratio'] = indicators['Volume'] / indicators['Volume'].rolling(window=20).mean()
            indicators['Volume_Spike'] = np.where(indicators['Volume_Ratio'] > 2.0, 1, 0)
            
            # Price changes
            indicators['Price_Change_5'] = indicators['Close'].pct_change(periods=5)
            indicators['Price_Change_10'] = indicators['Close'].pct_change(periods=10)
            
            # Price position within daily range
            indicators['Price_Position'] = (indicators['Close'] - indicators['Low']) / (indicators['High'] - indicators['Low'])
            
            return indicators
            
        except Exception as e:
            self.logger.error(f"Error calculating ensemble indicators: {str(e)}")
            return df
    
    def create_individual_models(self) -> Dict[str, Any]:
        """Create individual models for ensemble"""
        try:
            if not ML_AVAILABLE:
                return {'error': 'scikit-learn not available'}
            
            models = {
                'random_forest': RandomForestClassifier(
                    n_estimators=200, 
                    max_depth=15, 
                    random_state=42,
                    class_weight='balanced'
                ),
                'extra_trees': RandomForestClassifier(
                    n_estimators=150,
                    max_depth=20,
                    random_state=42,
                    class_weight='balanced',
                    bootstrap=False
                ),
                'logistic_regression': LogisticRegression(
                    random_state=42,
                    max_iter=1000,
                    class_weight='balanced'
                ),
                'svm': SVC(
                    random_state=42,
                    probability=True,
                    class_weight='balanced'
                ),
                'neural_network': MLPClassifier(
                    hidden_layer_sizes=(100, 50),
                    random_state=42,
                    max_iter=1000
                )
            }
            
            return models
            
        except Exception as e:
            self.logger.error(f"Error creating individual models: {str(e)}")
            return {'error': str(e)}
    
    def test_individual_models(self, X: np.ndarray, y: np.ndarray, models: Dict[str, Any]) -> Dict[str, Any]:
        """Test individual model performance"""
        try:
            if 'error' in models:
                return models
            
            self.logger.info("Testing individual model performance...")
            
            # Scale features
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
            
            individual_results = {}
            
            for model_name, model in models.items():
                try:
                    # Cross-validation
                    cv_scores = cross_val_score(model, X_scaled, y, cv=self.cross_validation_folds, scoring='accuracy')
                    
                    # Train on full dataset
                    model.fit(X_scaled, y)
                    
                    # Make predictions
                    y_pred = model.predict(X_scaled)
                    y_pred_proba = model.predict_proba(X_scaled)
                    
                    # Calculate metrics
                    accuracy = accuracy_score(y, y_pred)
                    
                    individual_results[model_name] = {
                        'accuracy': accuracy,
                        'cv_mean': cv_scores.mean(),
                        'cv_std': cv_scores.std(),
                        'predictions': y_pred,
                        'probabilities': y_pred_proba,
                        'model': model
                    }
                    
                    self.logger.info(f"{model_name}: Accuracy={accuracy:.3f}, CV={cv_scores.mean():.3f}±{cv_scores.std():.3f}")
                    
                except Exception as e:
                    self.logger.error(f"Error testing {model_name}: {str(e)}")
                    individual_results[model_name] = {'error': str(e)}
            
            return individual_results
            
        except Exception as e:
            self.logger.error(f"Error testing individual models: {str(e)}")
            return {'error': str(e)}
    
    def create_ensembles(self, individual_results: Dict[str, Any]) -> Dict[str, Any]:
        """Create ensemble models"""
        try:
            if 'error' in individual_results:
                return individual_results
            
            self.logger.info("Creating ensemble models...")
            
            # Get valid models
            valid_models = {}
            for model_name, result in individual_results.items():
                if 'error' not in result:
                    valid_models[model_name] = result['model']
            
            if len(valid_models) < 2:
                return {'error': 'Insufficient valid models for ensemble'}
            
            ensemble_results = {}
            
            # Voting ensemble
            try:
                voting_ensemble = VotingClassifier(
                    estimators=[(name, model) for name, model in valid_models.items()],
                    voting='soft'
                )
                ensemble_results['voting'] = voting_ensemble
            except Exception as e:
                self.logger.error(f"Error creating voting ensemble: {str(e)}")
            
            # Weighted average ensemble
            try:
                weights = {}
                for model_name in valid_models.keys():
                    if model_name in individual_results:
                        weights[model_name] = individual_results[model_name]['accuracy']
                
                # Normalize weights
                total_weight = sum(weights.values())
                if total_weight > 0:
                    weights = {k: v/total_weight for k, v in weights.items()}
                    ensemble_results['weighted_average'] = {
                        'weights': weights,
                        'models': valid_models
                    }
            except Exception as e:
                self.logger.error(f"Error creating weighted ensemble: {str(e)}")
            
            return ensemble_results
            
        except Exception as e:
            self.logger.error(f"Error creating ensembles: {str(e)}")
            return {'error': str(e)}
    
    def test_ensemble_performance(self, X: np.ndarray, y: np.ndarray, 
                                individual_results: Dict[str, Any], 
                                ensemble_results: Dict[str, Any]) -> Dict[str, Any]:
        """Test ensemble performance"""
        try:
            if 'error' in ensemble_results:
                return ensemble_results
            
            self.logger.info("Testing ensemble performance...")
            
            # Scale features
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
            
            ensemble_performance = {}
            
            # Test voting ensemble
            if 'voting' in ensemble_results:
                try:
                    voting_ensemble = ensemble_results['voting']
                    
                    # Cross-validation
                    cv_scores = cross_val_score(voting_ensemble, X_scaled, y, cv=self.cross_validation_folds, scoring='accuracy')
                    
                    # Train and predict
                    voting_ensemble.fit(X_scaled, y)
                    y_pred_voting = voting_ensemble.predict(X_scaled)
                    y_pred_proba_voting = voting_ensemble.predict_proba(X_scaled)
                    
                    accuracy_voting = accuracy_score(y, y_pred_voting)
                    
                    ensemble_performance['voting'] = {
                        'accuracy': accuracy_voting,
                        'cv_mean': cv_scores.mean(),
                        'cv_std': cv_scores.std(),
                        'predictions': y_pred_voting,
                        'probabilities': y_pred_proba_voting
                    }
                    
                    self.logger.info(f"Voting ensemble: Accuracy={accuracy_voting:.3f}, CV={cv_scores.mean():.3f}±{cv_scores.std():.3f}")
                    
                except Exception as e:
                    self.logger.error(f"Error testing voting ensemble: {str(e)}")
            
            # Test weighted average ensemble
            if 'weighted_average' in ensemble_results:
                try:
                    weighted_info = ensemble_results['weighted_average']
                    weights = weighted_info['weights']
                    models = weighted_info['models']
                    
                    # Get predictions from all models
                    all_predictions = []
                    all_probabilities = []
                    
                    for model_name, model in models.items():
                        if model_name in individual_results:
                            pred = individual_results[model_name]['predictions']
                            proba = individual_results[model_name]['probabilities']
                            all_predictions.append(pred)
                            all_probabilities.append(proba)
                    
                    if all_predictions and all_probabilities:
                        # Weighted average of probabilities
                        weighted_proba = np.zeros_like(all_probabilities[0])
                        for i, proba in enumerate(all_probabilities):
                            weight = list(weights.values())[i]
                            weighted_proba += weight * proba
                        
                        # Get predictions from weighted probabilities
                        y_pred_weighted = np.argmax(weighted_proba, axis=1)
                        y_pred_weighted = [['HOLD', 'BUY', 'SELL'][pred] for pred in y_pred_weighted]
                        
                        accuracy_weighted = accuracy_score(y, y_pred_weighted)
                        
                        ensemble_performance['weighted_average'] = {
                            'accuracy': accuracy_weighted,
                            'weights': weights,
                            'predictions': y_pred_weighted,
                            'probabilities': weighted_proba
                        }
                        
                        self.logger.info(f"Weighted ensemble: Accuracy={accuracy_weighted:.3f}")
                        
                except Exception as e:
                    self.logger.error(f"Error testing weighted ensemble: {str(e)}")
            
            return ensemble_performance
            
        except Exception as e:
            self.logger.error(f"Error testing ensemble performance: {str(e)}")
            return {'error': str(e)}
    
    def validate_ensemble_improvement(self, individual_results: Dict[str, Any], 
                                    ensemble_results: Dict[str, Any]) -> Dict[str, Any]:
        """Validate ensemble improvement over individual models"""
        try:
            if 'error' in individual_results or 'error' in ensemble_results:
                return {'error': 'Invalid results for validation'}
            
            validation_results = {}
            
            # Find best individual model
            best_individual_accuracy = 0
            best_individual_model = None
            
            for model_name, result in individual_results.items():
                if 'error' not in result:
                    if result['accuracy'] > best_individual_accuracy:
                        best_individual_accuracy = result['accuracy']
                        best_individual_model = model_name
            
            validation_results['best_individual'] = {
                'model': best_individual_model,
                'accuracy': best_individual_accuracy
            }
            
            # Check ensemble improvements
            ensemble_improvements = {}
            
            for ensemble_name, ensemble_result in ensemble_results.items():
                if 'error' not in ensemble_result:
                    ensemble_accuracy = ensemble_result['accuracy']
                    improvement = ensemble_accuracy - best_individual_accuracy
                    
                    ensemble_improvements[ensemble_name] = {
                        'accuracy': ensemble_accuracy,
                        'improvement': improvement,
                        'improvement_percentage': (improvement / best_individual_accuracy) * 100 if best_individual_accuracy > 0 else 0,
                        'passes_threshold': improvement >= self.min_ensemble_improvement
                    }
            
            validation_results['ensemble_improvements'] = ensemble_improvements
            
            # Overall validation
            all_ensembles_pass = all(
                info['passes_threshold'] 
                for info in ensemble_improvements.values()
            )
            
            validation_results['overall_validation'] = {
                'all_ensembles_pass': all_ensembles_pass,
                'improvement_threshold': self.min_ensemble_improvement,
                'recommendations': self._generate_ensemble_recommendations(ensemble_improvements)
            }
            
            return validation_results
            
        except Exception as e:
            self.logger.error(f"Error validating ensemble improvement: {str(e)}")
            return {'error': str(e)}
    
    def _generate_ensemble_recommendations(self, ensemble_improvements: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on ensemble performance"""
        recommendations = []
        
        for ensemble_name, info in ensemble_improvements.items():
            if not info['passes_threshold']:
                recommendations.append(f"{ensemble_name} ensemble improvement below threshold.")
            
            if info['improvement'] < 0:
                recommendations.append(f"{ensemble_name} ensemble performs worse than individual models.")
        
        if not recommendations:
            recommendations.append("All ensembles show satisfactory improvement over individual models.")
        
        return recommendations
    
    def run_comprehensive_ensemble_validation(self) -> Dict[str, Any]:
        """Run comprehensive ensemble validation"""
        try:
            self.logger.info("Starting comprehensive ensemble validation...")
            
            # Load test data
            X, y = self.load_test_data()
            
            if X is None or y is None:
                return {'error': 'Failed to load test data'}
            
            # Create individual models
            models = self.create_individual_models()
            
            # Test individual models
            individual_results = self.test_individual_models(X, y, models)
            
            # Create ensembles
            ensemble_results = self.create_ensembles(individual_results)
            
            # Test ensemble performance
            ensemble_performance = self.test_ensemble_performance(X, y, individual_results, ensemble_results)
            
            # Validate ensemble improvement
            validation_results = self.validate_ensemble_improvement(individual_results, ensemble_performance)
            
            # Generate summary
            summary = self._generate_ensemble_summary(individual_results, ensemble_performance, validation_results)
            
            # Save results
            self._save_ensemble_results({
                'individual_results': individual_results,
                'ensemble_performance': ensemble_performance,
                'validation_results': validation_results,
                'summary': summary,
                'timestamp': datetime.now().isoformat()
            })
            
            # Print summary
            self._print_ensemble_summary(summary)
            
            return {
                'individual_results': individual_results,
                'ensemble_performance': ensemble_performance,
                'validation_results': validation_results,
                'summary': summary
            }
            
        except Exception as e:
            self.logger.error(f"Error in comprehensive ensemble validation: {str(e)}")
            return {'error': str(e)}
    
    def _generate_ensemble_summary(self, individual_results: Dict[str, Any], 
                                 ensemble_performance: Dict[str, Any], 
                                 validation_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate ensemble validation summary"""
        try:
            # Count models
            individual_count = sum(1 for result in individual_results.values() if 'error' not in result)
            ensemble_count = len(ensemble_performance)
            
            # Calculate average individual accuracy
            individual_accuracies = [
                result['accuracy'] 
                for result in individual_results.values() 
                if 'error' not in result
            ]
            avg_individual_accuracy = np.mean(individual_accuracies) if individual_accuracies else 0
            
            # Calculate average ensemble accuracy
            ensemble_accuracies = [
                result['accuracy'] 
                for result in ensemble_performance.values() 
                if 'error' not in result
            ]
            avg_ensemble_accuracy = np.mean(ensemble_accuracies) if ensemble_accuracies else 0
            
            # Overall improvement
            overall_improvement = avg_ensemble_accuracy - avg_individual_accuracy
            
            return {
                'individual_count': individual_count,
                'ensemble_count': ensemble_count,
                'avg_individual_accuracy': avg_individual_accuracy,
                'avg_ensemble_accuracy': avg_ensemble_accuracy,
                'overall_improvement': overall_improvement,
                'improvement_percentage': (overall_improvement / avg_individual_accuracy) * 100 if avg_individual_accuracy > 0 else 0,
                'validation_passed': validation_results.get('overall_validation', {}).get('all_ensembles_pass', False)
            }
            
        except Exception as e:
            self.logger.error(f"Error generating ensemble summary: {str(e)}")
            return {'error': str(e)}
    
    def _save_ensemble_results(self, results: Dict[str, Any]):
        """Save ensemble validation results to file"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"ensemble_validation_{timestamp}.json"
            filepath = os.path.join(os.path.dirname(__file__), filename)
            
            with open(filepath, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            
            self.logger.info(f"Ensemble validation results saved to {filepath}")
            
        except Exception as e:
            self.logger.error(f"Error saving ensemble results: {str(e)}")
    
    def _print_ensemble_summary(self, summary: Dict[str, Any]):
        """Print ensemble validation summary"""
        if 'error' in summary:
            print(f"❌ Ensemble validation failed: {summary['error']}")
            return
        
        print("\n" + "="*60)
        print("🎯 ENSEMBLE PERFORMANCE VALIDATION RESULTS")
        print("="*60)
        print(f"📊 Individual Models Tested: {summary['individual_count']}")
        print(f"🎪 Ensemble Methods Tested: {summary['ensemble_count']}")
        print(f"📈 Average Individual Accuracy: {summary['avg_individual_accuracy']:.3f}")
        print(f"🎯 Average Ensemble Accuracy: {summary['avg_ensemble_accuracy']:.3f}")
        print(f"📊 Overall Improvement: {summary['overall_improvement']:.3f}")
        print(f"📈 Improvement Percentage: {summary['improvement_percentage']:.1f}%")
        print(f"✅ Validation Passed: {'Yes' if summary['validation_passed'] else 'No'}")
        print("="*60)

def main():
    """Main ensemble validation function"""
    validator = EnsemblePerformanceValidator()
    results = validator.run_comprehensive_ensemble_validation()
    
    if 'error' not in results:
        print("✅ Ensemble validation completed successfully!")
    else:
        print(f"❌ Ensemble validation failed: {results['error']}")

if __name__ == "__main__":
    main() 