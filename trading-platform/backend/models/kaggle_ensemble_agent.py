#!/usr/bin/env python3
"""
Kaggle Ensemble Agent
Advanced ensemble model combining multiple Kaggle competition models
"""

import os
import sys
import asyncio
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any, Optional, Union
import warnings
warnings.filterwarnings('ignore')

# Add parent directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

try:
    from utils.logger import get_logger
    LOGGER_AVAILABLE = True
except ImportError:
    LOGGER_AVAILABLE = False
    print("Warning: Logger not available")

class KaggleEnsembleAgent:
    """Advanced ensemble agent combining multiple Kaggle models"""
    
    def __init__(self):
        self.logger = get_logger(__name__) if LOGGER_AVAILABLE else None
        
        # Ensemble configuration
        self.models = {}
        self.weights = {}
        self.ensemble_method = 'weighted_average'
        
        # Model performance tracking
        self.model_performance = {}
        self.ensemble_performance = {}
        
        # Load pre-trained models
        self._load_kaggle_models()
        
        if self.logger:
            self.logger.info("Kaggle Ensemble Agent initialized")
    
    def _load_kaggle_models(self):
        """Load pre-trained Kaggle models"""
        try:
            # Model paths
            model_path = os.path.join(os.path.dirname(__file__), 'kaggle_models')
            
            if os.path.exists(model_path):
                # Load complete models file
                models_file = os.path.join(model_path, 'complete_95_accuracy_models.pkl')
                
                if os.path.exists(models_file):
                    import pickle
                    with open(models_file, 'rb') as f:
                        self.models = pickle.load(f)
                    
                    # Set equal weights initially
                    num_models = len(self.models)
                    for model_name in self.models.keys():
                        self.weights[model_name] = 1.0 / num_models
                    
                    if self.logger:
                        self.logger.info(f"Loaded {num_models} Kaggle models")
                else:
                    if self.logger:
                        self.logger.warning("Kaggle models file not found")
            else:
                if self.logger:
                    self.logger.warning("Kaggle models directory not found")
                
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error loading Kaggle models: {str(e)}")
    
    def analyze(self, market_data: Dict[str, Any], ticker: str = None) -> Dict[str, Any]:
        """
        Analyze market data using ensemble of Kaggle models
        Note: This is now a synchronous method for compatibility with tests
        """
        try:
            if not market_data or not self.models:
                return self._get_default_analysis(ticker)
            
            # Prepare features
            features = self._prepare_features(market_data)
            
            if features is None or features.empty:
                return self._get_default_analysis(ticker)
            
            # Get predictions from all models
            predictions = {}
            for model_name, model in self.models.items():
                try:
                    # Make prediction (simplified for compatibility)
                    prediction = self._make_model_prediction(model, features)
                    predictions[model_name] = prediction
                except Exception as e:
                    if self.logger:
                        self.logger.warning(f"Error with model {model_name}: {str(e)}")
                    predictions[model_name] = 0.5  # Default neutral prediction
            
            # Combine predictions using ensemble method
            ensemble_prediction = self._combine_predictions(predictions)
            
            # Generate trading signal
            signal = self._generate_trading_signal(ensemble_prediction)
            
            # Calculate confidence
            confidence = self._calculate_confidence(predictions, ensemble_prediction)
            
            return {
                'ticker': ticker,
                'ensemble_prediction': ensemble_prediction,
                'individual_predictions': predictions,
                'signal': signal,
                'confidence': confidence,
                'model_count': len(predictions),
                'ensemble_method': self.ensemble_method,
                'analysis_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in ensemble analysis: {str(e)}")
            
            return self._get_default_analysis(ticker)
    
    async def analyze_async(self, market_data: Dict[str, Any], ticker: str = None) -> Dict[str, Any]:
        """
        Asynchronous version of ensemble analysis for production use
        """
        try:
            # For now, use the synchronous version
            # In production, this could include async model inference
            return self.analyze(market_data, ticker)
            
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in async ensemble analysis: {str(e)}")
            
            return self._get_default_analysis(ticker)
    
    def _prepare_features(self, market_data: Dict[str, Any]) -> Optional[pd.DataFrame]:
        """Prepare features for model input"""
        try:
            # Extract historical data
            if 'historical_data' not in market_data:
                return None
            
            hist_data = market_data['historical_data']
            
            if hist_data is None or hist_data.empty:
                return None
            
            # Ensure required columns
            required_cols = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
            missing_cols = [col for col in required_cols if col not in hist_data.columns]
            
            if missing_cols:
                if self.logger:
                    self.logger.warning(f"Missing required columns: {missing_cols}")
                return None
            
            # Create basic features
            features = pd.DataFrame()
            
            # Price features
            features['returns'] = hist_data['Close'].pct_change()
            features['log_returns'] = np.log(hist_data['Close'] / hist_data['Close'].shift(1))
            
            # Technical indicators
            features['sma_20'] = hist_data['Close'].rolling(window=20).mean()
            features['sma_50'] = hist_data['Close'].rolling(window=50).mean()
            features['rsi'] = self._calculate_rsi(hist_data['Close'])
            
            # Volume features
            features['volume_ratio'] = hist_data['Volume'] / hist_data['Volume'].rolling(window=20).mean()
            
            # Volatility features
            features['volatility'] = features['returns'].rolling(window=20).std()
                
            # Remove NaN values
            features = features.dropna()
            
            # Take the most recent row for prediction
            if not features.empty:
                return features.iloc[-1:].copy()
            
            return None
            
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error preparing features: {str(e)}")
            return None
    
    def _make_model_prediction(self, model: Any, features: pd.DataFrame) -> float:
        """Make prediction using a single model"""
        try:
            # Convert features to numpy array
            feature_array = features.values.flatten()
            
            # Ensure feature array has the right shape
            if len(feature_array) == 0:
                return 0.5
            
            # Reshape for model input (assuming 2D input)
            feature_array = feature_array.reshape(1, -1)
                
            # Make prediction
            if hasattr(model, 'predict'):
                prediction = model.predict(feature_array)[0]
            elif hasattr(model, 'predict_proba'):
                prediction = model.predict_proba(feature_array)[0][1]  # Probability of positive class
            else:
                # Fallback for unknown model types
                prediction = 0.5
            
            # Ensure prediction is between 0 and 1
            prediction = np.clip(prediction, 0.0, 1.0)
            
            return float(prediction)
            
        except Exception as e:
            if self.logger:
                self.logger.warning(f"Error making model prediction: {str(e)}")
            return 0.5
    
    def _combine_predictions(self, predictions: Dict[str, float]) -> float:
        """Combine individual model predictions"""
        try:
            if not predictions:
                return 0.5
            
            if self.ensemble_method == 'weighted_average':
                # Weighted average based on model weights
                weighted_sum = 0.0
                total_weight = 0.0
                
                for model_name, prediction in predictions.items():
                    weight = self.weights.get(model_name, 1.0)
                    weighted_sum += prediction * weight
                    total_weight += weight
                
                if total_weight > 0:
                    return weighted_sum / total_weight
                else:
                    return np.mean(list(predictions.values()))
            
            elif self.ensemble_method == 'simple_average':
                return np.mean(list(predictions.values()))
            
            elif self.ensemble_method == 'median':
                return np.median(list(predictions.values()))
            
            else:
                # Default to simple average
                return np.mean(list(predictions.values()))
                
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error combining predictions: {str(e)}")
            return 0.5
    
    def _generate_trading_signal(self, prediction: float) -> str:
        """Generate trading signal from ensemble prediction"""
        try:
            if prediction > 0.7:
                return 'BUY'
            elif prediction < 0.3:
                return 'SELL'
            else:
                return 'HOLD'
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error generating trading signal: {str(e)}")
            return 'HOLD'
    
    def _calculate_confidence(self, predictions: Dict[str, float], ensemble_prediction: float) -> float:
        """Calculate confidence in ensemble prediction"""
        try:
            if not predictions:
                return 0.5
            
            # Calculate prediction variance
            predictions_list = list(predictions.values())
            variance = np.var(predictions_list)
            
            # Confidence is inverse of variance (more agreement = higher confidence)
            confidence = max(0.1, 1.0 - variance)
            
            # Boost confidence if prediction is extreme
            if ensemble_prediction > 0.8 or ensemble_prediction < 0.2:
                confidence *= 1.2
            
            return min(confidence, 1.0)
            
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error calculating confidence: {str(e)}")
            return 0.5
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate RSI indicator"""
        try:
            delta = prices.diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            rs = gain / loss
            return 100 - (100 / (1 + rs))
        except Exception:
            return pd.Series([50] * len(prices))  # Default neutral RSI
    
    def _get_default_analysis(self, ticker: str = None) -> Dict[str, Any]:
        """Return default analysis when models are unavailable"""
        return {
            'ticker': ticker,
            'ensemble_prediction': 0.5,
            'individual_predictions': {},
            'signal': 'HOLD',
            'confidence': 0.5,
            'model_count': 0,
            'ensemble_method': self.ensemble_method,
            'analysis_timestamp': datetime.now().isoformat(),
            'error': 'No models available'
        }
    
    def update_model_weights(self, performance_data: Dict[str, float]):
        """Update model weights based on recent performance"""
        try:
            if not performance_data:
                return
            
            # Calculate new weights based on performance
            total_performance = sum(performance_data.values())
            
            if total_performance > 0:
                for model_name, performance in performance_data.items():
                    if model_name in self.weights:
                        self.weights[model_name] = performance / total_performance
                
                # Normalize weights
                total_weight = sum(self.weights.values())
                for model_name in self.weights:
                    self.weights[model_name] /= total_weight
                
                if self.logger:
                    self.logger.info("Model weights updated based on performance")
                    
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error updating model weights: {str(e)}")
    
    def get_ensemble_summary(self, ticker: str, analysis_result: Dict[str, Any]) -> str:
        """Generate human-readable ensemble analysis summary"""
        try:
            signal = analysis_result.get('signal', 'HOLD')
            confidence = analysis_result.get('confidence', 0.5)
            model_count = analysis_result.get('model_count', 0)
            prediction = analysis_result.get('ensemble_prediction', 0.5)
            
            summary = f"Ensemble analysis for {ticker}: {signal} signal "
            summary += f"with {confidence:.1%} confidence using {model_count} models. "
            summary += f"Prediction score: {prediction:.2f}"
            
            if signal == 'BUY':
                summary += " The ensemble suggests a bullish outlook."
            elif signal == 'SELL':
                summary += " The ensemble suggests a bearish outlook."
            else:
                summary += " The ensemble suggests a neutral outlook."
            
            return summary
            
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error generating ensemble summary: {str(e)}")
            
            return f"Unable to generate ensemble summary for {ticker} due to error: {str(e)}"

def main():
    """Test Kaggle ensemble agent"""
    agent = KaggleEnsembleAgent()
    
    # Test data
    test_data = {
        'historical_data': pd.DataFrame({
            'Date': pd.date_range('2023-01-01', periods=100),
            'Open': np.random.uniform(100, 200, 100),
            'High': np.random.uniform(150, 250, 100),
            'Low': np.random.uniform(50, 150, 100),
            'Close': np.random.uniform(100, 200, 100),
            'Volume': np.random.uniform(1000000, 5000000, 100)
        })
        }

    # Test ensemble analysis
    result = agent.analyze(test_data, 'AAPL')
    
    print("🤖 Kaggle Ensemble Analysis Results:")
    print(f"Signal: {result['signal']}")
    print(f"Confidence: {result['confidence']:.2f}")
    print(f"Ensemble Prediction: {result['ensemble_prediction']:.2f}")
    print(f"Models Used: {result['model_count']}")
    
    # Test summary
    summary = agent.get_ensemble_summary('AAPL', result)
    print(f"\n📝 Summary: {summary}")

if __name__ == "__main__":
    main() 