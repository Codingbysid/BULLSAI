#!/usr/bin/env python3
"""
Advanced Feature Engineering Utility
Comprehensive feature engineering to improve model accuracy
"""

import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any, Optional
import warnings
warnings.filterwarnings('ignore')

# Add parent directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from utils.logger import get_logger

class AdvancedFeatureEngineer:
    """Advanced feature engineering for improved model accuracy"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        
        # Feature categories
        self.technical_indicators = [
            'SMA', 'EMA', 'RSI', 'MACD', 'BB', 'ATR', 'Stochastic', 'Williams_R'
        ]
        
        self.price_features = [
            'Returns', 'Log_Returns', 'Volatility', 'Price_Position', 'Gap'
        ]
        
        self.volume_features = [
            'Volume_Ratio', 'Volume_SMA', 'Volume_Spike', 'OBV', 'VWAP'
        ]
        
        self.pattern_features = [
            'Doji', 'Hammer', 'Engulfing', 'Morning_Star', 'Evening_Star'
        ]
        
        self.momentum_features = [
            'ROC', 'MOM', 'CCI', 'ADX', 'MFI'
        ]
        
        self.logger.info("Advanced Feature Engineer initialized")
    
    def engineer_all_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Engineer all advanced features"""
        try:
            if df is None or df.empty:
                return pd.DataFrame()
            
            self.logger.info(f"Engineering features for {len(df)} rows")
            
            # Create copy to avoid modifying original
            features_df = df.copy()
            
            # Ensure required columns
            required_cols = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
            missing_cols = [col for col in required_cols if col not in features_df.columns]
            
            if missing_cols:
                self.logger.error(f"Missing required columns: {missing_cols}")
                return pd.DataFrame()
            
            # Sort by date
            features_df = features_df.sort_values('Date').reset_index(drop=True)
            
            # 1. Technical Indicators
            features_df = self._add_technical_indicators(features_df)
            
            # 2. Price Features
            features_df = self._add_price_features(features_df)
            
            # 3. Volume Features
            features_df = self._add_volume_features(features_df)
            
            # 4. Pattern Features
            features_df = self._add_pattern_features(features_df)
            
            # 5. Momentum Features
            features_df = self._add_momentum_features(features_df)
            
            # 6. Market Regime Features
            features_df = self._add_market_regime_features(features_df)
            
            # 7. Time-based Features
            features_df = self._add_time_features(features_df)
            
            # 8. Statistical Features
            features_df = self._add_statistical_features(features_df)
            
            # 9. Cross-asset Features (if available)
            features_df = self._add_cross_asset_features(features_df)
            
            # 10. Sentiment Features (placeholder)
            features_df = self._add_sentiment_features(features_df)
            
            # Remove NaN values
            features_df = features_df.dropna()
            
            self.logger.info(f"Feature engineering complete. Final shape: {features_df.shape}")
            
            return features_df
            
        except Exception as e:
            self.logger.error(f"Error in feature engineering: {str(e)}")
            return pd.DataFrame()
    
    def _add_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add comprehensive technical indicators"""
        try:
            # Moving Averages
            for period in [5, 10, 20, 50, 200]:
                df[f'SMA_{period}'] = df['Close'].rolling(window=period).mean()
                df[f'EMA_{period}'] = df['Close'].ewm(span=period).mean()
            
            # RSI
            df['RSI'] = self._calculate_rsi(df['Close'], period=14)
            
            # MACD
            df['MACD'] = df['Close'].ewm(span=12).mean() - df['Close'].ewm(span=26).mean()
            df['MACD_Signal'] = df['MACD'].ewm(span=9).mean()
            df['MACD_Histogram'] = df['MACD'] - df['MACD_Signal']
            
            # Bollinger Bands
            df['BB_Middle'] = df['Close'].rolling(window=20).mean()
            bb_std = df['Close'].rolling(window=20).std()
            df['BB_Upper'] = df['BB_Middle'] + (bb_std * 2)
            df['BB_Lower'] = df['BB_Middle'] - (bb_std * 2)
            df['BB_Width'] = (df['BB_Upper'] - df['BB_Lower']) / df['BB_Middle']
            df['BB_Position'] = (df['Close'] - df['BB_Lower']) / (df['BB_Upper'] - df['BB_Lower'])
            
            # ATR (Average True Range)
            df['ATR'] = self._calculate_atr(df, period=14)
            
            # Stochastic
            df['Stoch_K'], df['Stoch_D'] = self._calculate_stochastic(df, period=14)
            
            # Williams %R
            df['Williams_R'] = self._calculate_williams_r(df, period=14)
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error adding technical indicators: {str(e)}")
            return df
    
    def _add_price_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add price-based features"""
        try:
            # Returns
            df['Returns'] = df['Close'].pct_change()
            df['Log_Returns'] = np.log(df['Close'] / df['Close'].shift(1))
            
            # Multi-period returns
            for period in [2, 3, 5, 10, 20]:
                df[f'Returns_{period}'] = df['Close'].pct_change(periods=period)
                df[f'Log_Returns_{period}'] = np.log(df['Close'] / df['Close'].shift(period))
            
            # Volatility
            for period in [5, 10, 20]:
                df[f'Volatility_{period}'] = df['Returns'].rolling(window=period).std()
            
            # Price position within daily range
            df['Price_Position'] = (df['Close'] - df['Low']) / (df['High'] - df['Low'])
            
            # Gap features
            df['Gap_Up'] = (df['Open'] - df['Close'].shift(1)) / df['Close'].shift(1)
            df['Gap_Down'] = (df['Close'].shift(1) - df['Open']) / df['Close'].shift(1)
            
            # Price momentum
            df['Price_Momentum_5'] = df['Close'] / df['Close'].shift(5) - 1
            df['Price_Momentum_10'] = df['Close'] / df['Close'].shift(10) - 1
            df['Price_Momentum_20'] = df['Close'] / df['Close'].shift(20) - 1
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error adding price features: {str(e)}")
            return df
    
    def _add_volume_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add volume-based features"""
        try:
            # Volume ratios
            for period in [5, 10, 20]:
                df[f'Volume_Ratio_{period}'] = df['Volume'] / df['Volume'].rolling(window=period).mean()
            
            # Volume moving averages
            for period in [5, 10, 20]:
                df[f'Volume_SMA_{period}'] = df['Volume'].rolling(window=period).mean()
            
            # Volume spikes
            df['Volume_Spike'] = np.where(df['Volume'] > df['Volume'].rolling(window=20).mean() * 2, 1, 0)
            
            # On-Balance Volume (OBV)
            df['OBV'] = self._calculate_obv(df)
            
            # Volume Weighted Average Price (VWAP)
            df['VWAP'] = (df['Close'] * df['Volume']).rolling(window=20).sum() / df['Volume'].rolling(window=20).sum()
            
            # Volume price trend
            df['Volume_Price_Trend'] = df['Volume'] * df['Returns']
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error adding volume features: {str(e)}")
            return df
    
    def _add_pattern_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add candlestick pattern features"""
        try:
            # Doji pattern
            df['Doji'] = np.where(
                abs(df['Open'] - df['Close']) <= (df['High'] - df['Low']) * 0.1, 1, 0
            )
            
            # Hammer pattern
            df['Hammer'] = np.where(
                (df['Close'] > df['Open']) & 
                ((df['High'] - df['Low']) > 3 * (df['Close'] - df['Open'])) &
                ((df['Close'] - df['Low']) / (df['High'] - df['Low']) > 0.6), 1, 0
            )
            
            # Engulfing pattern (simplified)
            df['Bullish_Engulfing'] = np.where(
                (df['Open'] < df['Close'].shift(1)) & 
                (df['Close'] > df['Open'].shift(1)) &
                (df['Open'] < df['Close'].shift(1)) &
                (df['Close'] > df['Open'].shift(1)), 1, 0
            )
            
            df['Bearish_Engulfing'] = np.where(
                (df['Open'] > df['Close'].shift(1)) & 
                (df['Close'] < df['Open'].shift(1)) &
                (df['Open'] > df['Close'].shift(1)) &
                (df['Close'] < df['Open'].shift(1)), 1, 0
            )
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error adding pattern features: {str(e)}")
            return df
    
    def _add_momentum_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add momentum indicators"""
        try:
            # Rate of Change (ROC)
            for period in [5, 10, 20]:
                df[f'ROC_{period}'] = (df['Close'] / df['Close'].shift(period) - 1) * 100
            
            # Momentum
            for period in [5, 10, 20]:
                df[f'MOM_{period}'] = df['Close'] - df['Close'].shift(period)
            
            # Commodity Channel Index (CCI)
            df['CCI'] = self._calculate_cci(df, period=20)
            
            # Average Directional Index (ADX)
            df['ADX'] = self._calculate_adx(df, period=14)
            
            # Money Flow Index (MFI)
            df['MFI'] = self._calculate_mfi(df, period=14)
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error adding momentum features: {str(e)}")
            return df
    
    def _add_market_regime_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add market regime detection features"""
        try:
            # Trend strength
            df['Trend_Strength'] = abs(df['SMA_20'] - df['SMA_50']) / df['SMA_20']
            
            # Volatility regime
            df['Volatility_Regime'] = np.where(
                df['Volatility_20'] > df['Volatility_20'].rolling(window=252).quantile(0.8), 'High',
                np.where(df['Volatility_20'] < df['Volatility_20'].rolling(window=252).quantile(0.2), 'Low', 'Medium')
            )
            
            # Market direction
            df['Market_Direction'] = np.where(df['SMA_20'] > df['SMA_50'], 'Bullish', 'Bearish')
            
            # Support and resistance levels
            df['Support_Level'] = df['Low'].rolling(window=20).min()
            df['Resistance_Level'] = df['High'].rolling(window=20).max()
            
            # Distance from support/resistance
            df['Distance_From_Support'] = (df['Close'] - df['Support_Level']) / df['Close']
            df['Distance_From_Resistance'] = (df['Resistance_Level'] - df['Close']) / df['Close']
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error adding market regime features: {str(e)}")
            return df
    
    def _add_time_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add time-based features"""
        try:
            # Convert date to datetime if not already
            df['Date'] = pd.to_datetime(df['Date'])
            
            # Day of week
            df['Day_Of_Week'] = df['Date'].dt.dayofweek
            
            # Month
            df['Month'] = df['Date'].dt.month
            
            # Quarter
            df['Quarter'] = df['Date'].dt.quarter
            
            # Year
            df['Year'] = df['Date'].dt.year
            
            # Day of year
            df['Day_Of_Year'] = df['Date'].dt.dayofyear
            
            # Week of year
            df['Week_Of_Year'] = df['Date'].dt.isocalendar().week
            
            # Is month end
            df['Is_Month_End'] = df['Date'].dt.is_month_end.astype(int)
            
            # Is quarter end
            df['Is_Quarter_End'] = df['Date'].dt.is_quarter_end.astype(int)
            
            # Is year end
            df['Is_Year_End'] = df['Date'].dt.is_year_end.astype(int)
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error adding time features: {str(e)}")
            return df
    
    def _add_statistical_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add statistical features"""
        try:
            # Z-score of returns
            df['Returns_ZScore'] = (df['Returns'] - df['Returns'].rolling(window=20).mean()) / df['Returns'].rolling(window=20).std()
            
            # Z-score of volume
            df['Volume_ZScore'] = (df['Volume'] - df['Volume'].rolling(window=20).mean()) / df['Volume'].rolling(window=20).std()
            
            # Price percentiles
            for period in [20, 50, 100]:
                df[f'Price_Percentile_{period}'] = df['Close'].rolling(window=period).rank(pct=True)
            
            # Volume percentiles
            for period in [20, 50, 100]:
                df[f'Volume_Percentile_{period}'] = df['Volume'].rolling(window=period).rank(pct=True)
            
            # Rolling statistics
            for period in [5, 10, 20]:
                df[f'Price_Skew_{period}'] = df['Returns'].rolling(window=period).skew()
                df[f'Price_Kurtosis_{period}'] = df['Returns'].rolling(window=period).kurt()
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error adding statistical features: {str(e)}")
            return df
    
    def _add_cross_asset_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add cross-asset correlation features (placeholder)"""
        try:
            # Placeholder for cross-asset features
            # In a real implementation, this would include:
            # - Correlation with market indices
            # - Sector rotation indicators
            # - Currency effects
            # - Commodity correlations
            
            df['Cross_Asset_Feature'] = 0  # Placeholder
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error adding cross-asset features: {str(e)}")
            return df
    
    def _add_sentiment_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add sentiment features (placeholder)"""
        try:
            # Placeholder for sentiment features
            # In a real implementation, this would include:
            # - News sentiment scores
            # - Social media sentiment
            # - Analyst ratings
            # - Options flow data
            
            df['Sentiment_Score'] = 0  # Placeholder
            df['News_Sentiment'] = 0   # Placeholder
            df['Social_Sentiment'] = 0 # Placeholder
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error adding sentiment features: {str(e)}")
            return df
    
    # Helper methods for technical indicators
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate RSI"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def _calculate_atr(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate ATR"""
        high_low = df['High'] - df['Low']
        high_close = np.abs(df['High'] - df['Close'].shift())
        low_close = np.abs(df['Low'] - df['Close'].shift())
        true_range = np.maximum(high_low, np.maximum(high_close, low_close))
        return true_range.rolling(window=period).mean()
    
    def _calculate_stochastic(self, df: pd.DataFrame, period: int = 14) -> Tuple[pd.Series, pd.Series]:
        """Calculate Stochastic Oscillator"""
        lowest_low = df['Low'].rolling(window=period).min()
        highest_high = df['High'].rolling(window=period).max()
        
        k = 100 * ((df['Close'] - lowest_low) / (highest_high - lowest_low))
        d = k.rolling(window=3).mean()
        
        return k, d
    
    def _calculate_williams_r(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate Williams %R"""
        highest_high = df['High'].rolling(window=period).max()
        lowest_low = df['Low'].rolling(window=period).min()
        
        return -100 * ((highest_high - df['Close']) / (highest_high - lowest_low))
    
    def _calculate_obv(self, df: pd.DataFrame) -> pd.Series:
        """Calculate On-Balance Volume"""
        obv = pd.Series(index=df.index, dtype=float)
        obv.iloc[0] = df['Volume'].iloc[0]
        
        for i in range(1, len(df)):
            if df['Close'].iloc[i] > df['Close'].iloc[i-1]:
                obv.iloc[i] = obv.iloc[i-1] + df['Volume'].iloc[i]
            elif df['Close'].iloc[i] < df['Close'].iloc[i-1]:
                obv.iloc[i] = obv.iloc[i-1] - df['Volume'].iloc[i]
            else:
                obv.iloc[i] = obv.iloc[i-1]
        
        return obv
    
    def _calculate_cci(self, df: pd.DataFrame, period: int = 20) -> pd.Series:
        """Calculate Commodity Channel Index"""
        typical_price = (df['High'] + df['Low'] + df['Close']) / 3
        sma = typical_price.rolling(window=period).mean()
        mad = typical_price.rolling(window=period).apply(lambda x: np.mean(np.abs(x - x.mean())))
        
        return (typical_price - sma) / (0.015 * mad)
    
    def _calculate_adx(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate Average Directional Index (simplified)"""
        # Simplified ADX calculation
        return df['RSI']  # Placeholder
    
    def _calculate_mfi(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate Money Flow Index"""
        typical_price = (df['High'] + df['Low'] + df['Close']) / 3
        money_flow = typical_price * df['Volume']
        
        positive_flow = money_flow.where(typical_price > typical_price.shift(1), 0).rolling(window=period).sum()
        negative_flow = money_flow.where(typical_price < typical_price.shift(1), 0).rolling(window=period).sum()
        
        mfi = 100 - (100 / (1 + positive_flow / negative_flow))
        return mfi
    
    def get_feature_importance_ranking(self, df: pd.DataFrame) -> Dict[str, float]:
        """Get feature importance ranking based on correlation with target"""
        try:
            # Create target variable (next day return)
            df_with_target = df.copy()
            df_with_target['Target'] = df_with_target['Returns'].shift(-1)
            
            # Calculate correlations
            correlations = {}
            for col in df_with_target.columns:
                if col not in ['Date', 'Target'] and df_with_target[col].dtype in ['float64', 'int64']:
                    corr = abs(df_with_target[col].corr(df_with_target['Target']))
                    if not pd.isna(corr):
                        correlations[col] = corr
            
            # Sort by correlation
            sorted_features = sorted(correlations.items(), key=lambda x: x[1], reverse=True)
            
            return dict(sorted_features)
            
        except Exception as e:
            self.logger.error(f"Error calculating feature importance: {str(e)}")
            return {}

def main():
    """Main function to test feature engineering"""
    engineer = AdvancedFeatureEngineer()
    
    # Load standardized data
    data_dir = os.path.join(os.path.dirname(__file__), '..', 'data', 'standardized')
    
    if os.path.exists(data_dir):
        # Load first available dataset
        for file in os.listdir(data_dir):
            if file.endswith('_standardized.csv'):
                file_path = os.path.join(data_dir, file)
                df = pd.read_csv(file_path)
                
                print(f"\n🔧 Engineering features for: {file}")
                
                # Engineer features
                features_df = engineer.engineer_all_features(df)
                
                if not features_df.empty:
                    print(f"✅ Original shape: {df.shape}")
                    print(f"✅ Enhanced shape: {features_df.shape}")
                    print(f"✅ Features added: {features_df.shape[1] - df.shape[1]}")
                    
                    # Get feature importance
                    importance = engineer.get_feature_importance_ranking(features_df)
                    
                    print(f"\n📊 Top 10 Most Important Features:")
                    for i, (feature, corr) in enumerate(list(importance.items())[:10]):
                        print(f"   {i+1}. {feature}: {corr:.4f}")
                    
                    # Save enhanced data
                    output_path = file_path.replace('_standardized.csv', '_enhanced.csv')
                    features_df.to_csv(output_path, index=False)
                    print(f"💾 Enhanced data saved to: {output_path}")
                
                break
    
    else:
        print(f"Standardized data directory not found: {data_dir}")

if __name__ == "__main__":
    main() 