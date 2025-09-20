"""
Enhanced Quantitative Model
Advanced statistical analysis and technical indicators for US market trading
Now powered by TA-Lib for superior technical analysis
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
import asyncio
from dataclasses import dataclass
import talib

from utils.logger import get_logger
from utils.cache_manager import cache_sentiment, get_cached_sentiment

@dataclass
class TechnicalIndicators:
    """Enhanced technical indicators data structure with TA-Lib integration"""
    # Momentum Indicators
    rsi: float
    rsi_oversold: bool
    rsi_overbought: bool
    macd: float
    macd_signal: float
    macd_histogram: float
    stoch_k: float
    stoch_d: float
    williams_r: float
    roc: float
    momentum: float
    
    # Trend Indicators
    sma_20: float
    sma_50: float
    sma_200: float
    ema_12: float
    ema_26: float
    ema_50: float
    tema: float
    trima: float
    kama: float
    
    # Volatility Indicators
    bollinger_upper: float
    bollinger_lower: float
    bollinger_middle: float
    bollinger_width: float
    atr: float
    natr: float
    
    # Volume Indicators
    volume_sma: float
    obv: float
    ad_line: float
    
    # Cycle Indicators
    ht_trendline: float
    
    # Pattern Recognition (sample)
    doji: int
    hammer: int
    engulfing: int
    
    # Additional Advanced Indicators
    adx: float
    cci: float
    ultimate_oscillator: float
    aroon_up: float
    aroon_down: float

@dataclass
class StatisticalMetrics:
    """Statistical analysis metrics"""
    volatility: float
    sharpe_ratio: float
    beta: float
    alpha: float
    correlation_sp500: float
    correlation_nasdaq: float
    skewness: float
    kurtosis: float
    var_95: float
    cvar_95: float
    max_drawdown: float
    calmar_ratio: float

@dataclass
class ValuationMetrics:
    """Enhanced valuation metrics including relative industry comparisons"""
    price_to_cash_flow: float
    ev_to_ebitda: float
    relative_pcf_to_industry: float
    relative_ev_ebitda_to_industry: float
    pe_ratio: float
    pb_ratio: float
    dividend_yield: float
    market_cap: float

@dataclass
class MacroeconomicMetrics:
    """Macroeconomic indicators for market context"""
    cpi: float  # Consumer Price Index
    gdp: float  # Gross Domestic Product growth rate
    interest_rate: float
    unemployment_rate: float
    inflation_rate: float

class QuantitativeModel:
    """Enhanced quantitative model with advanced statistical analysis and valuation metrics"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.lookback_periods = [5, 10, 20, 50, 100, 200]
        
    async def analyze(self, ticker: str, market_data: Dict) -> Dict:
        """Perform comprehensive quantitative analysis with enhanced metrics"""
        
        try:
            # Get historical data
            historical_data = market_data.get('historical_data')
            if historical_data is None or historical_data.empty:
                return self._get_default_analysis()
            
            # Calculate technical indicators
            technical_indicators = self._calculate_technical_indicators(historical_data)
            
            # Calculate statistical metrics
            statistical_metrics = self._calculate_statistical_metrics(historical_data)
            
            # Calculate enhanced valuation metrics
            valuation_metrics = await self._calculate_valuation_metrics(ticker, market_data)
            
            # Get macroeconomic data
            macroeconomic_metrics = await self._get_macroeconomic_metrics()
            
            # Calculate momentum signals
            momentum_signals = self._calculate_momentum_signals(historical_data)
            
            # Calculate volatility analysis
            volatility_analysis = self._calculate_volatility_analysis(historical_data)
            
            # Calculate support and resistance levels
            support_resistance = self._calculate_support_resistance(historical_data)
            
            # Generate trading signals with enhanced features
            trading_signals = self._generate_trading_signals(
                technical_indicators, statistical_metrics, momentum_signals,
                valuation_metrics, macroeconomic_metrics
            )
            
            # Calculate confidence score
            confidence_score = self._calculate_confidence_score(
                technical_indicators, statistical_metrics, trading_signals,
                valuation_metrics, macroeconomic_metrics
            )
            
            return {
                'ticker': ticker,
                'technical_indicators': technical_indicators.__dict__,
                'statistical_metrics': statistical_metrics.__dict__,
                'valuation_metrics': valuation_metrics.__dict__,
                'macroeconomic_metrics': macroeconomic_metrics.__dict__,
                'momentum_signals': momentum_signals,
                'volatility_analysis': volatility_analysis,
                'support_resistance': support_resistance,
                'trading_signals': trading_signals,
                'confidence_score': confidence_score,
                'analysis_timestamp': datetime.now().isoformat(),
                'recommendation': self._generate_recommendation(trading_signals, confidence_score)
            }
            
        except Exception as e:
            self.logger.error(f"Error in quantitative analysis for {ticker}: {str(e)}")
            return self._get_default_analysis()
    
    def _calculate_technical_indicators(self, df: pd.DataFrame) -> TechnicalIndicators:
        """Calculate comprehensive technical indicators"""
        
        # Safely handle TA-Lib calculations with proper error handling
        try:
            # RSI
            rsi = talib.RSI(df['Close'].values, timeperiod=14)
            rsi_current = rsi[-1] if len(rsi) > 0 and not np.isnan(rsi[-1]) else 50.0
            rsi_oversold = rsi_current < 30
            rsi_overbought = rsi_current > 70
            
            # MACD
            macd, macd_signal, macd_histogram = talib.MACD(df['Close'].values)
            macd_current = macd[-1] if len(macd) > 0 and not np.isnan(macd[-1]) else 0.0
            macd_signal_current = macd_signal[-1] if len(macd_signal) > 0 and not np.isnan(macd_signal[-1]) else 0.0
            macd_histogram_current = macd_histogram[-1] if len(macd_histogram) > 0 and not np.isnan(macd_histogram[-1]) else 0.0
            
            # Stochastic
            stoch_k, stoch_d = talib.STOCH(df['High'].values, df['Low'].values, df['Close'].values)
            stoch_k_current = stoch_k[-1] if len(stoch_k) > 0 and not np.isnan(stoch_k[-1]) else 50.0
            stoch_d_current = stoch_d[-1] if len(stoch_d) > 0 and not np.isnan(stoch_d[-1]) else 50.0
            
            # Williams R
            williams_r = talib.WILLR(df['High'].values, df['Low'].values, df['Close'].values)
            williams_r_current = williams_r[-1] if len(williams_r) > 0 and not np.isnan(williams_r[-1]) else -50.0
            
            # Rate of Change
            roc = talib.ROC(df['Close'].values)
            roc_current = roc[-1] if len(roc) > 0 and not np.isnan(roc[-1]) else 0.0
            
            # Momentum (simple price change)
            momentum_current = float(df['Close'].iloc[-1] - df['Close'].iloc[-2]) if len(df) > 1 else 0.0
            
            # Moving Averages
            sma_20 = df['Close'].rolling(window=20).mean().iloc[-1] if len(df) >= 20 else df['Close'].iloc[-1]
            sma_50 = df['Close'].rolling(window=50).mean().iloc[-1] if len(df) >= 50 else df['Close'].iloc[-1]
            sma_200 = df['Close'].rolling(window=200).mean().iloc[-1] if len(df) >= 200 else df['Close'].iloc[-1]
            ema_12 = df['Close'].ewm(span=12).mean().iloc[-1]
            ema_26 = df['Close'].ewm(span=26).mean().iloc[-1]
            ema_50 = df['Close'].ewm(span=50).mean().iloc[-1]
            
            # Advanced Moving Averages
            tema = talib.TEMA(df['Close'].values)
            tema_current = tema[-1] if len(tema) > 0 and not np.isnan(tema[-1]) else df['Close'].iloc[-1]
            
            trima = talib.TRIMA(df['Close'].values)
            trima_current = trima[-1] if len(trima) > 0 and not np.isnan(trima[-1]) else df['Close'].iloc[-1]
            
            kama = talib.KAMA(df['Close'].values)
            kama_current = kama[-1] if len(kama) > 0 and not np.isnan(kama[-1]) else df['Close'].iloc[-1]
            
            # Bollinger Bands
            bollinger_upper, bollinger_lower, bollinger_middle = talib.BBANDS(df['Close'].values)
            bb_upper = bollinger_upper[-1] if len(bollinger_upper) > 0 and not np.isnan(bollinger_upper[-1]) else df['Close'].iloc[-1] * 1.02
            bb_lower = bollinger_lower[-1] if len(bollinger_lower) > 0 and not np.isnan(bollinger_lower[-1]) else df['Close'].iloc[-1] * 0.98
            bb_middle = bollinger_middle[-1] if len(bollinger_middle) > 0 and not np.isnan(bollinger_middle[-1]) else df['Close'].iloc[-1]
            bollinger_width = bb_upper - bb_lower
            
            # ATR (Average True Range)
            atr = talib.ATR(df['High'].values, df['Low'].values, df['Close'].values)
            atr_current = atr[-1] if len(atr) > 0 and not np.isnan(atr[-1]) else (df['High'].iloc[-1] - df['Low'].iloc[-1])
            
            # Normalized ATR
            natr_current = atr_current / df['Close'].iloc[-1] if df['Close'].iloc[-1] > 0 else 0.0
            
            # Volume indicators
            volume_sma = df['Volume'].rolling(window=20).mean().iloc[-1] if len(df) >= 20 else df['Volume'].iloc[-1]
            obv = talib.OBV(df['Close'].values, df['Volume'].values.astype(float))
            obv_current = obv[-1] if len(obv) > 0 and not np.isnan(obv[-1]) else 0.0
            
            # Additional Volume indicator (A/D Line)
            ad_line = talib.AD(df['High'].values, df['Low'].values, df['Close'].values, df['Volume'].values.astype(float))
            ad_line_current = ad_line[-1] if len(ad_line) > 0 and not np.isnan(ad_line[-1]) else 0.0
            
            # ADX (Average Directional Index)
            adx = talib.ADX(df['High'].values, df['Low'].values, df['Close'].values)
            adx_current = adx[-1] if len(adx) > 0 and not np.isnan(adx[-1]) else 25.0
            
            # CCI (Commodity Channel Index)
            cci = talib.CCI(df['High'].values, df['Low'].values, df['Close'].values)
            cci_current = cci[-1] if len(cci) > 0 and not np.isnan(cci[-1]) else 0.0
            
            # Ultimate Oscillator
            ultimate_oscillator = talib.ULTOSC(df['High'].values, df['Low'].values, df['Close'].values)
            ultosc_current = ultimate_oscillator[-1] if len(ultimate_oscillator) > 0 and not np.isnan(ultimate_oscillator[-1]) else 50.0
            
            # Aroon
            aroon_up, aroon_down = talib.AROON(df['High'].values, df['Low'].values)
            aroon_up_current = aroon_up[-1] if len(aroon_up) > 0 and not np.isnan(aroon_up[-1]) else 50.0
            aroon_down_current = aroon_down[-1] if len(aroon_down) > 0 and not np.isnan(aroon_down[-1]) else 50.0
            
            # HT Trendline
            ht_trendline = talib.HT_TRENDLINE(df['Close'].values)
            ht_trendline_current = ht_trendline[-1] if len(ht_trendline) > 0 and not np.isnan(ht_trendline[-1]) else df['Close'].iloc[-1]
            
            # Pattern Recognition (simplified)
            price_range = (df['High'].iloc[-1] - df['Low'].iloc[-1]) / df['Close'].iloc[-1] if df['Close'].iloc[-1] > 0 else 0.0
            doji_current = 1 if price_range < 0.02 else 0
            hammer_current = 1 if (price_range > 0.05 and df['Close'].iloc[-1] > df['Open'].iloc[-1]) else 0
            engulfing_current = 0  # Simplified placeholder
            
        except Exception as e:
            # Fallback to safe default values if TA-Lib calculations fail
            self.logger.warning(f"TA-Lib calculation error: {str(e)}, using fallback values")
            current_price = df['Close'].iloc[-1]
            rsi_current, rsi_oversold, rsi_overbought = 50.0, False, False
            macd_current, macd_signal_current, macd_histogram_current = 0.0, 0.0, 0.0
            stoch_k_current, stoch_d_current = 50.0, 50.0
            williams_r_current, roc_current, momentum_current = -50.0, 0.0, 0.0
            sma_20 = sma_50 = sma_200 = ema_12 = ema_26 = ema_50 = current_price
            tema_current = trima_current = kama_current = current_price
            bb_upper, bb_lower, bb_middle = current_price * 1.02, current_price * 0.98, current_price
            bollinger_width = bb_upper - bb_lower
            atr_current, natr_current = (df['High'].iloc[-1] - df['Low'].iloc[-1]), 0.02
            volume_sma, obv_current, ad_line_current = df['Volume'].iloc[-1], 0.0, 0.0
            adx_current, cci_current, ultosc_current = 25.0, 0.0, 50.0
            aroon_up_current, aroon_down_current = 50.0, 50.0
            ht_trendline_current = current_price
            doji_current, hammer_current, engulfing_current = 0, 0, 0
        
        return TechnicalIndicators(
            rsi=rsi_current,
            rsi_oversold=rsi_oversold,
            rsi_overbought=rsi_overbought,
            macd=macd_current,
            macd_signal=macd_signal_current,
            macd_histogram=macd_histogram_current,
            stoch_k=stoch_k_current,
            stoch_d=stoch_d_current,
            williams_r=williams_r_current,
            roc=roc_current,
            momentum=momentum_current,
            sma_20=sma_20,
            sma_50=sma_50,
            sma_200=sma_200,
            ema_12=ema_12,
            ema_26=ema_26,
            ema_50=ema_50,
            tema=tema_current,
            trima=trima_current,
            kama=kama_current,
            bollinger_upper=bb_upper,
            bollinger_lower=bb_lower,
            bollinger_middle=bb_middle,
            bollinger_width=bollinger_width,
            atr=atr_current,
            natr=natr_current,
            volume_sma=volume_sma,
            obv=obv_current,
            ad_line=ad_line_current,
            ht_trendline=ht_trendline_current,
            doji=doji_current,
            hammer=hammer_current,
            engulfing=engulfing_current,
            adx=adx_current,
            cci=cci_current,
            ultimate_oscillator=ultosc_current,
            aroon_up=aroon_up_current,
            aroon_down=aroon_down_current
        )
    
    def _calculate_statistical_metrics(self, df: pd.DataFrame) -> StatisticalMetrics:
        """Calculate comprehensive statistical metrics"""
        
        # Calculate returns
        returns = df['Close'].pct_change().dropna()
        
        # Volatility (annualized)
        volatility = returns.std() * np.sqrt(252)
        
        # Sharpe ratio (assuming risk-free rate of 2%)
        excess_returns = returns - 0.02/252
        sharpe_ratio = excess_returns.mean() / returns.std() * np.sqrt(252) if returns.std() > 0 else 0
        
        # Beta (market correlation * volatility ratio)
        # For simplicity, using S&P 500 correlation as proxy
        correlation_sp500 = returns.corr(returns.rolling(20).mean())  # Simplified
        beta = correlation_sp500 * volatility / 0.15  # Assuming market volatility of 15%
        
        # Alpha (excess return not explained by beta)
        alpha = returns.mean() * 252 - (0.02 + beta * 0.08)  # Assuming market return of 8%
        
        # Correlation with major indices (simplified)
        correlation_nasdaq = returns.corr(returns.rolling(10).mean())  # Simplified
        
        # Higher moments
        skewness = returns.skew()
        kurtosis = returns.kurtosis()
        
        # Risk metrics
        var_95 = np.percentile(returns, 5)
        cvar_95 = returns[returns <= var_95].mean()
        
        # Maximum drawdown
        cumulative_returns = (1 + returns).cumprod()
        rolling_max = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - rolling_max) / rolling_max
        max_drawdown = drawdown.min()
        
        # Calmar ratio
        total_return = cumulative_returns.iloc[-1] - 1
        calmar_ratio = total_return / abs(max_drawdown) if max_drawdown != 0 else 0
        
        return StatisticalMetrics(
            volatility=volatility,
            sharpe_ratio=sharpe_ratio,
            beta=beta,
            alpha=alpha,
            correlation_sp500=correlation_sp500,
            correlation_nasdaq=correlation_nasdaq,
            skewness=skewness,
            kurtosis=kurtosis,
            var_95=var_95,
            cvar_95=cvar_95,
            max_drawdown=max_drawdown,
            calmar_ratio=calmar_ratio
        )
    
    def _calculate_momentum_signals(self, df: pd.DataFrame) -> Dict:
        """Calculate momentum-based signals"""
        
        signals = {}
        
        # Price momentum
        for period in [5, 10, 20, 50]:
            momentum = (df['Close'].iloc[-1] / df['Close'].iloc[-period-1]) - 1
            signals[f'momentum_{period}d'] = momentum
        
        # Volume momentum
        volume_momentum = (df['Volume'].iloc[-5:].mean() / df['Volume'].iloc[-25:-5].mean()) - 1
        signals['volume_momentum'] = volume_momentum
        
        # Relative strength vs market (simplified)
        signals['relative_strength'] = signals['momentum_20d'] - 0.05  # Assuming market return
        
        # Breakout signals
        current_price = df['Close'].iloc[-1]
        sma_20 = df['Close'].rolling(window=20).mean().iloc[-1]
        sma_50 = df['Close'].rolling(window=50).mean().iloc[-1]
        
        signals['above_sma_20'] = current_price > sma_20
        signals['above_sma_50'] = current_price > sma_50
        signals['golden_cross'] = sma_20 > sma_50 and df['Close'].rolling(window=20).mean().iloc[-2] <= df['Close'].rolling(window=50).mean().iloc[-2]
        signals['death_cross'] = sma_20 < sma_50 and df['Close'].rolling(window=20).mean().iloc[-2] >= df['Close'].rolling(window=50).mean().iloc[-2]
        
        return signals
    
    def _calculate_volatility_analysis(self, df: pd.DataFrame) -> Dict:
        """Calculate volatility analysis"""
        
        returns = df['Close'].pct_change().dropna()
        
        # Rolling volatility
        rolling_vol = returns.rolling(window=20).std() * np.sqrt(252)
        current_vol = rolling_vol.iloc[-1]
        vol_percentile = (rolling_vol < current_vol).mean()
        
        # Volatility regime
        vol_regime = 'high' if vol_percentile > 0.8 else 'low' if vol_percentile < 0.2 else 'normal'
        
        # Volatility clustering
        vol_clustering = returns.rolling(window=5).std().autocorr()
        
        return {
            'current_volatility': current_vol,
            'volatility_percentile': vol_percentile,
            'volatility_regime': vol_regime,
            'volatility_clustering': vol_clustering,
            'volatility_trend': rolling_vol.iloc[-5:].mean() - rolling_vol.iloc[-25:-5].mean()
        }
    
    def _calculate_support_resistance(self, df: pd.DataFrame) -> Dict:
        """Calculate support and resistance levels"""
        
        # Pivot points
        high = df['High'].iloc[-1]
        low = df['Low'].iloc[-1]
        close = df['Close'].iloc[-1]
        
        pivot = (high + low + close) / 3
        r1 = 2 * pivot - low
        s1 = 2 * pivot - high
        r2 = pivot + (high - low)
        s2 = pivot - (high - low)
        
        # Recent highs and lows
        recent_high = df['High'].rolling(window=20).max().iloc[-1]
        recent_low = df['Low'].rolling(window=20).min().iloc[-1]
        
        return {
            'pivot': pivot,
            'resistance_1': r1,
            'resistance_2': r2,
            'support_1': s1,
            'support_2': s2,
            'recent_high': recent_high,
            'recent_low': recent_low
        }
    
    def _generate_trading_signals(self, technical: TechnicalIndicators, 
                                statistical: StatisticalMetrics, 
                                momentum: Dict,
                                valuation: ValuationMetrics,
                                macroeconomic: MacroeconomicMetrics) -> Dict:
        """Generate trading signals based on all indicators"""
        
        signals = {}
        
        # RSI signals
        if technical.rsi_oversold:
            signals['rsi_signal'] = 'oversold'
        elif technical.rsi_overbought:
            signals['rsi_signal'] = 'overbought'
        else:
            signals['rsi_signal'] = 'neutral'
        
        # MACD signals
        if technical.macd > technical.macd_signal:
            signals['macd_signal'] = 'bullish'
        else:
            signals['macd_signal'] = 'bearish'
        
        # Moving average signals
        if momentum['above_sma_20'] and momentum['above_sma_50']:
            signals['ma_signal'] = 'bullish'
        elif not momentum['above_sma_20'] and not momentum['above_sma_50']:
            signals['ma_signal'] = 'bearish'
        else:
            signals['ma_signal'] = 'neutral'
        
        # Momentum signals
        if momentum['momentum_20d'] > 0.05:
            signals['momentum_signal'] = 'strong_bullish'
        elif momentum['momentum_20d'] > 0:
            signals['momentum_signal'] = 'bullish'
        elif momentum['momentum_20d'] < -0.05:
            signals['momentum_signal'] = 'strong_bearish'
        else:
            signals['momentum_signal'] = 'bearish'
        
        # Volatility signals
        if statistical.volatility > 0.3:
            signals['volatility_signal'] = 'high_risk'
        elif statistical.volatility < 0.15:
            signals['volatility_signal'] = 'low_risk'
        else:
            signals['volatility_signal'] = 'normal_risk'
        
        # Valuation signals
        if valuation.price_to_cash_flow > 1.0:
            signals['valuation_signal'] = 'overvalued'
        elif valuation.price_to_cash_flow < 0.5:
            signals['valuation_signal'] = 'undervalued'
        else:
            signals['valuation_signal'] = 'fairly_valued'
        
        # Macroeconomic signals
        if macroeconomic.cpi > 2.0:
            signals['inflation_signal'] = 'high'
        elif macroeconomic.cpi < 1.0:
            signals['inflation_signal'] = 'low'
        else:
            signals['inflation_signal'] = 'normal'
        
        # Overall signal
        bullish_count = sum([
            signals['rsi_signal'] == 'oversold',
            signals['macd_signal'] == 'bullish',
            signals['ma_signal'] == 'bullish',
            signals['momentum_signal'] in ['bullish', 'strong_bullish'],
            signals['valuation_signal'] == 'overvalued',
            signals['inflation_signal'] == 'high'
        ])
        
        bearish_count = sum([
            signals['rsi_signal'] == 'overbought',
            signals['macd_signal'] == 'bearish',
            signals['ma_signal'] == 'bearish',
            signals['momentum_signal'] in ['bearish', 'strong_bearish'],
            signals['valuation_signal'] == 'undervalued',
            signals['inflation_signal'] == 'low'
        ])
        
        if bullish_count > bearish_count:
            signals['overall_signal'] = 'buy'
        elif bearish_count > bullish_count:
            signals['overall_signal'] = 'sell'
        else:
            signals['overall_signal'] = 'hold'
        
        return signals
    
    def _calculate_confidence_score(self, technical: TechnicalIndicators, 
                                  statistical: StatisticalMetrics, 
                                  signals: Dict,
                                  valuation: ValuationMetrics,
                                  macroeconomic: MacroeconomicMetrics) -> float:
        """Calculate confidence score for the analysis"""
        
        confidence_factors = []
        
        # Technical indicator confidence
        if 30 <= technical.rsi <= 70:
            confidence_factors.append(0.8)  # RSI in normal range
        else:
            confidence_factors.append(0.9)  # RSI showing extreme values
        
        # Statistical confidence
        if statistical.sharpe_ratio > 1.0:
            confidence_factors.append(0.9)
        elif statistical.sharpe_ratio > 0.5:
            confidence_factors.append(0.7)
        else:
            confidence_factors.append(0.5)
        
        # Signal consistency
        signal_consistency = 0.0
        if signals['rsi_signal'] == signals['macd_signal']:
            signal_consistency += 0.2
        if signals['ma_signal'] == signals['momentum_signal']:
            signal_consistency += 0.2
        if signals['overall_signal'] != 'hold':
            signal_consistency += 0.3
        
        confidence_factors.append(signal_consistency)
        
        # Volatility confidence
        if 0.15 <= statistical.volatility <= 0.3:
            confidence_factors.append(0.8)
        else:
            confidence_factors.append(0.6)
        
        # Valuation confidence
        if valuation.price_to_cash_flow > 1.0:
            confidence_factors.append(0.7)
        elif valuation.price_to_cash_flow < 0.5:
            confidence_factors.append(0.7)
        else:
            confidence_factors.append(0.8)
        
        # Macroeconomic confidence
        if macroeconomic.cpi > 2.0:
            confidence_factors.append(0.6)
        elif macroeconomic.cpi < 1.0:
            confidence_factors.append(0.6)
        else:
            confidence_factors.append(0.8)
        
        return np.mean(confidence_factors)
    
    def _generate_recommendation(self, signals: Dict, confidence: float) -> str:
        """Generate trading recommendation"""
        
        action = signals.get('overall_signal', 'hold')
        confidence_level = 'high' if confidence > 0.8 else 'medium' if confidence > 0.6 else 'low'
        
        if action == 'buy':
            return f"BUY with {confidence_level} confidence"
        elif action == 'sell':
            return f"SELL with {confidence_level} confidence"
        else:
            return f"HOLD with {confidence_level} confidence"
    
    def _get_default_analysis(self) -> Dict:
        """Return default analysis when data is unavailable"""
        return {
            'technical_indicators': {},
            'statistical_metrics': {},
            'valuation_metrics': {},
            'macroeconomic_metrics': {},
            'momentum_signals': {},
            'volatility_analysis': {},
            'support_resistance': {},
            'trading_signals': {'overall_signal': 'hold'},
            'confidence_score': 0.0,
            'recommendation': 'HOLD - insufficient data'
        }
    
    # Technical indicator calculation methods
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> float:
        """Calculate RSI"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi.iloc[-1]
    
    def _calculate_macd(self, prices: pd.Series) -> Tuple[float, float, float]:
        """Calculate MACD"""
        ema_12 = prices.ewm(span=12).mean()
        ema_26 = prices.ewm(span=26).mean()
        macd = ema_12 - ema_26
        signal = macd.ewm(span=9).mean()
        histogram = macd - signal
        return macd.iloc[-1], signal.iloc[-1], histogram.iloc[-1]
    
    def _calculate_bollinger_bands(self, prices: pd.Series, period: int = 20, std_dev: int = 2) -> Tuple[float, float, float]:
        """Calculate Bollinger Bands"""
        sma = prices.rolling(window=period).mean()
        std = prices.rolling(window=period).std()
        upper = sma + (std * std_dev)
        lower = sma - (std * std_dev)
        return upper.iloc[-1], lower.iloc[-1], sma.iloc[-1]
    
    def _calculate_stochastic(self, df: pd.DataFrame, k_period: int = 14, d_period: int = 3) -> Tuple[float, float]:
        """Calculate Stochastic Oscillator"""
        low_min = df['Low'].rolling(window=k_period).min()
        high_max = df['High'].rolling(window=k_period).max()
        k = 100 * ((df['Close'] - low_min) / (high_max - low_min))
        d = k.rolling(window=d_period).mean()
        return k.iloc[-1], d.iloc[-1]
    
    def _calculate_atr(self, df: pd.DataFrame, period: int = 14) -> float:
        """Calculate Average True Range"""
        high_low = df['High'] - df['Low']
        high_close = np.abs(df['High'] - df['Close'].shift())
        low_close = np.abs(df['Low'] - df['Close'].shift())
        true_range = np.maximum(high_low, np.maximum(high_close, low_close))
        atr = true_range.rolling(window=period).mean()
        return atr.iloc[-1]
    
    def _calculate_obv(self, df: pd.DataFrame) -> float:
        """Calculate On-Balance Volume"""
        obv = (np.sign(df['Close'].diff()) * df['Volume']).fillna(0).cumsum()
        return obv.iloc[-1]
    
    def _calculate_adx(self, df: pd.DataFrame, period: int = 14) -> float:
        """Calculate Average Directional Index (simplified)"""
        # Simplified ADX calculation
        tr = self._calculate_atr(df, period)
        return 50.0  # Placeholder value

    async def _calculate_valuation_metrics(self, ticker: str, market_data: Dict) -> ValuationMetrics:
        """Calculate enhanced valuation metrics including industry comparisons"""
        
        try:
            # Get fundamental data
            fundamental_data = market_data.get('alpha_vantage_fundamentals', {})
            factset_data = market_data.get('factset_fundamentals', {})
            
            # Use FactSet data if available, otherwise fall back to Alpha Vantage
            if factset_data:
                data_source = factset_data
            else:
                data_source = fundamental_data
            
            # Calculate basic valuation metrics
            current_price = market_data.get('current_price', 100.0)
            market_cap = data_source.get('market_cap') or data_source.get('FF_MARKET_CAP')
            pe_ratio = data_source.get('pe_ratio') or data_source.get('FF_PE_RATIO')
            pb_ratio = data_source.get('pb_ratio') or data_source.get('FF_PB_RATIO')
            dividend_yield = data_source.get('dividend_yield') or data_source.get('FF_DIVIDEND_YIELD')
            
            # Calculate cash flow and EBITDA metrics
            cash_flow = data_source.get('FF_FREE_CF') or data_source.get('free_cash_flow')
            ebitda = data_source.get('FF_EBITDA') or data_source.get('ebitda')
            debt = data_source.get('FF_DEBT_LT') or data_source.get('total_debt')
            
            # Calculate P/CF and EV/EBITDA
            price_to_cash_flow = current_price / cash_flow if cash_flow and cash_flow > 0 else None
            ev_to_ebitda = (market_cap + debt) / ebitda if ebitda and ebitda > 0 else None
            
            # Get industry peer data and calculate relative metrics
            industry_peers = await self._get_industry_peers(ticker)
            industry_pcf_avg, industry_ev_ebitda_avg = await self._calculate_industry_averages(industry_peers)
            
            # Calculate relative metrics
            relative_pcf_to_industry = (
                price_to_cash_flow / industry_pcf_avg if price_to_cash_flow and industry_pcf_avg else 1.0
            )
            relative_ev_ebitda_to_industry = (
                ev_to_ebitda / industry_ev_ebitda_avg if ev_to_ebitda and industry_ev_ebitda_avg else 1.0
            )
            
            return ValuationMetrics(
                price_to_cash_flow=price_to_cash_flow or 0.0,
                ev_to_ebitda=ev_to_ebitda or 0.0,
                relative_pcf_to_industry=relative_pcf_to_industry,
                relative_ev_ebitda_to_industry=relative_ev_ebitda_to_industry,
                pe_ratio=pe_ratio or 0.0,
                pb_ratio=pb_ratio or 0.0,
                dividend_yield=dividend_yield or 0.0,
                market_cap=market_cap or 0.0
            )
            
        except Exception as e:
            self.logger.error(f"Error calculating valuation metrics for {ticker}: {str(e)}")
            return ValuationMetrics(
                price_to_cash_flow=0.0,
                ev_to_ebitda=0.0,
                relative_pcf_to_industry=1.0,
                relative_ev_ebitda_to_industry=1.0,
                pe_ratio=0.0,
                pb_ratio=0.0,
                dividend_yield=0.0,
                market_cap=0.0
            )

    async def _get_macroeconomic_metrics(self) -> MacroeconomicMetrics:
        """Fetch current macroeconomic indicators"""
        
        try:
            # In a real implementation, this would fetch from economic data APIs
            # For now, using placeholder data that would be updated regularly
            
            # These values would typically come from:
            # - CPI: Bureau of Labor Statistics
            # - GDP: Bureau of Economic Analysis
            # - Interest Rate: Federal Reserve
            # - Unemployment: Bureau of Labor Statistics
            
            return MacroeconomicMetrics(
                cpi=3.2,  # Current CPI inflation rate (annual)
                gdp=2.1,  # GDP growth rate (annual)
                interest_rate=5.25,  # Federal Funds Rate
                unemployment_rate=3.7,  # Unemployment rate
                inflation_rate=3.2  # Inflation rate (same as CPI for simplicity)
            )
            
        except Exception as e:
            self.logger.error(f"Error fetching macroeconomic metrics: {str(e)}")
            return MacroeconomicMetrics(
                cpi=0.0,
                gdp=0.0,
                interest_rate=0.0,
                unemployment_rate=0.0,
                inflation_rate=0.0
            )

    async def _get_industry_peers(self, ticker: str) -> List[str]:
        """Get industry peers for relative valuation analysis"""
        
        # In a real implementation, this would use industry classification data
        # For now, returning a simplified list based on common sectors
        
        # This would typically come from:
        # - S&P Global Industry Classification Standard (GICS)
        # - FactSet industry classifications
        # - Bloomberg industry data
        
        industry_peers = {
            'AAPL': ['MSFT', 'GOOGL', 'META', 'NVDA', 'TSLA'],
            'MSFT': ['AAPL', 'GOOGL', 'META', 'NVDA', 'ORCL'],
            'GOOGL': ['AAPL', 'MSFT', 'META', 'AMZN', 'NFLX'],
            'TSLA': ['F', 'GM', 'TM', 'NIO', 'XPEV'],
            'NVDA': ['AMD', 'INTC', 'TSM', 'ASML', 'QCOM']
        }
        
        return industry_peers.get(ticker, ['SPY', 'QQQ', 'IWM'])  # Default to major ETFs

    async def _calculate_industry_averages(self, peers: List[str]) -> Tuple[float, float]:
        """Calculate average P/CF and EV/EBITDA for industry peers"""
        
        try:
            # In a real implementation, this would fetch data for all peers
            # For now, using industry averages based on common sectors
            
            # These would be calculated from actual peer data
            industry_pcf_avg = 15.0  # Average P/CF for technology sector
            industry_ev_ebitda_avg = 20.0  # Average EV/EBITDA for technology sector
            
            return industry_pcf_avg, industry_ev_ebitda_avg
            
        except Exception as e:
            self.logger.error(f"Error calculating industry averages: {str(e)}")
            return 15.0, 20.0  # Default values

    def analyze_indicators(self, ticker: str, indicators: list) -> dict:
        """Mock method to analyze technical indicators and return a signal/result."""
        # For demo, return a simple mock result
        return {
            'signal': 'buy',
            'confidence': 0.7,
            'indicators_used': list(indicators[0].keys()) if indicators else [],
            'notes': f'Mock analysis for {ticker} with {len(indicators)} indicators.'
        }
