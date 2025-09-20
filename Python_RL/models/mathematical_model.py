"""
Enhanced Mathematical Model
Advanced mathematical trading strategies and algorithms for US market trading
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
import asyncio
from dataclasses import dataclass
from scipy import stats
from scipy.optimize import minimize
import warnings
warnings.filterwarnings('ignore')

from utils.logger import get_logger

@dataclass
class MathematicalSignals:
    """Mathematical trading signals"""
    mean_reversion_signal: float
    momentum_signal: float
    volatility_signal: float
    correlation_signal: float
    regime_signal: float
    arbitrage_signal: float
    optimal_position: float
    risk_adjusted_return: float

@dataclass
class MarketRegime:
    """Market regime classification"""
    regime_type: str  # 'trending', 'mean_reverting', 'volatile', 'stable'
    regime_probability: float
    regime_duration: int
    regime_strength: float

@dataclass
class ValuationMetrics:
    """Valuation metrics for mathematical analysis"""
    price_to_cash_flow: float
    ev_to_ebitda: float
    relative_pcf_to_industry: float
    relative_ev_ebitda_to_industry: float
    pe_ratio: float
    pb_ratio: float
    dividend_yield: float
    market_cap: float
    valuation_score: float  # Combined valuation metric

@dataclass
class MacroeconomicMetrics:
    """Macroeconomic indicators for mathematical analysis"""
    cpi: float
    gdp: float
    interest_rate: float
    unemployment_rate: float
    inflation_rate: float
    economic_regime: str  # 'expansion', 'contraction', 'stable'

class MathematicalModel:
    """Enhanced mathematical model with advanced trading strategies and valuation metrics"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.lookback_periods = [5, 10, 20, 50, 100]
        self.regime_memory = []
        
    async def analyze(self, ticker: str, market_data: Dict) -> Dict:
        """Perform comprehensive mathematical analysis with valuation metrics"""
        
        try:
            # Get historical data
            historical_data = market_data.get('historical_data')
            self.logger.debug(f"[DEBUG] {ticker} - historical_data head: {historical_data.head() if historical_data is not None else 'None'}")
            if historical_data is None or historical_data.empty:
                self.logger.warning(f"[DEBUG] {ticker} - No historical data provided.")
                return self._get_default_analysis()
            
            # Calculate mathematical signals
            mathematical_signals = self._calculate_mathematical_signals(historical_data)
            self.logger.debug(f"[DEBUG] {ticker} - mathematical_signals: {mathematical_signals}")
            
            # Calculate valuation metrics
            valuation_metrics = await self._calculate_valuation_metrics(ticker, market_data)
            self.logger.debug(f"[DEBUG] {ticker} - valuation_metrics: {valuation_metrics}")
            
            # Get macroeconomic metrics
            macroeconomic_metrics = await self._get_macroeconomic_metrics()
            self.logger.debug(f"[DEBUG] {ticker} - macroeconomic_metrics: {macroeconomic_metrics}")
            
            # Detect market regime (enhanced with valuation context)
            market_regime = self._detect_market_regime(historical_data, valuation_metrics, macroeconomic_metrics)
            self.logger.debug(f"[DEBUG] {ticker} - market_regime: {market_regime}")
            
            # Calculate optimal position sizing (enhanced with valuation)
            position_sizing = self._calculate_position_sizing(historical_data, mathematical_signals, valuation_metrics)
            self.logger.debug(f"[DEBUG] {ticker} - position_sizing: {position_sizing}")
            
            # Calculate risk metrics (enhanced with valuation)
            risk_metrics = self._calculate_risk_metrics(historical_data, valuation_metrics)
            self.logger.debug(f"[DEBUG] {ticker} - risk_metrics: {risk_metrics}")
            
            # Calculate statistical arbitrage opportunities (enhanced with valuation)
            arbitrage_opportunities = self._calculate_arbitrage_opportunities(historical_data, valuation_metrics)
            self.logger.debug(f"[DEBUG] {ticker} - arbitrage_opportunities: {arbitrage_opportunities}")
            
            # Generate mathematical recommendations (enhanced with valuation)
            recommendations = self._generate_mathematical_recommendations(
                mathematical_signals, market_regime, position_sizing, valuation_metrics, macroeconomic_metrics
            )
            self.logger.debug(f"[DEBUG] {ticker} - recommendations: {recommendations}")
            
            return {
                'ticker': ticker,
                'mathematical_signals': mathematical_signals.__dict__,
                'valuation_metrics': valuation_metrics.__dict__,
                'macroeconomic_metrics': macroeconomic_metrics.__dict__,
                'market_regime': market_regime.__dict__,
                'position_sizing': position_sizing,
                'risk_metrics': risk_metrics,
                'arbitrage_opportunities': arbitrage_opportunities,
                'recommendations': recommendations,
                'analysis_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error in mathematical analysis for {ticker}: {str(e)}")
            return self._get_default_analysis()
    
    def _calculate_mathematical_signals(self, df: pd.DataFrame) -> MathematicalSignals:
        """Calculate mathematical trading signals"""
        
        # Calculate returns
        returns = df['Close'].pct_change().dropna()
        prices = df['Close']
        
        # Force debug output to console
        print(f"[DEBUG] returns.describe(): {returns.describe() if hasattr(returns, 'describe') else returns}")
        print(f"[DEBUG] prices.describe(): {prices.describe() if hasattr(prices, 'describe') else prices}")
        
        self.logger.debug(f"[DEBUG] returns.describe(): {returns.describe() if hasattr(returns, 'describe') else returns}")
        self.logger.debug(f"[DEBUG] prices.describe(): {prices.describe() if hasattr(prices, 'describe') else prices}")
        
        # Ensure we have pandas Series
        if not isinstance(returns, pd.Series):
            returns = pd.Series(returns)
        if not isinstance(prices, pd.Series):
            prices = pd.Series(prices)
        
        # Mean reversion signal (using Hurst exponent)
        hurst_exponent = self._calculate_hurst_exponent(prices)
        print(f"[DEBUG] hurst_exponent: {hurst_exponent}")
        self.logger.debug(f"[DEBUG] hurst_exponent: {hurst_exponent}")
        mean_reversion_signal = 1 - hurst_exponent  # Higher for mean reversion
        print(f"[DEBUG] mean_reversion_signal: {mean_reversion_signal}")
        self.logger.debug(f"[DEBUG] mean_reversion_signal: {mean_reversion_signal}")
        
        # Momentum signal (using autocorrelation)
        momentum_signal = self._calculate_momentum_signal(returns)
        print(f"[DEBUG] momentum_signal: {momentum_signal}")
        self.logger.debug(f"[DEBUG] momentum_signal: {momentum_signal}")
        
        # Volatility signal (using GARCH-like approach)
        volatility_signal = self._calculate_volatility_signal(returns)
        print(f"[DEBUG] volatility_signal: {volatility_signal}")
        self.logger.debug(f"[DEBUG] volatility_signal: {volatility_signal}")
        
        # Correlation signal (using rolling correlations)
        correlation_signal = self._calculate_correlation_signal(returns)
        print(f"[DEBUG] correlation_signal: {correlation_signal}")
        self.logger.debug(f"[DEBUG] correlation_signal: {correlation_signal}")
        
        # Regime signal (using regime detection)
        regime_signal = self._calculate_regime_signal(returns)
        print(f"[DEBUG] regime_signal: {regime_signal}")
        self.logger.debug(f"[DEBUG] regime_signal: {regime_signal}")
        
        # Arbitrage signal (using statistical arbitrage)
        arbitrage_signal = self._calculate_arbitrage_signal(prices)
        print(f"[DEBUG] arbitrage_signal: {arbitrage_signal}")
        self.logger.debug(f"[DEBUG] arbitrage_signal: {arbitrage_signal}")
        
        # Optimal position (using Kelly Criterion)
        optimal_position = self._calculate_kelly_position(returns)
        print(f"[DEBUG] optimal_position: {optimal_position}")
        self.logger.debug(f"[DEBUG] optimal_position: {optimal_position}")
        
        # Risk-adjusted return (using Sharpe ratio)
        risk_adjusted_return = self._calculate_risk_adjusted_return(returns)
        print(f"[DEBUG] risk_adjusted_return: {risk_adjusted_return}")
        self.logger.debug(f"[DEBUG] risk_adjusted_return: {risk_adjusted_return}")
        
        return MathematicalSignals(
            mean_reversion_signal=mean_reversion_signal,
            momentum_signal=momentum_signal,
            volatility_signal=volatility_signal,
            correlation_signal=correlation_signal,
            regime_signal=regime_signal,
            arbitrage_signal=arbitrage_signal,
            optimal_position=optimal_position,
            risk_adjusted_return=risk_adjusted_return
        )
    
    def _detect_market_regime(self, df: pd.DataFrame, valuation_metrics: ValuationMetrics, macroeconomic_metrics: MacroeconomicMetrics) -> MarketRegime:
        """Detect current market regime using statistical methods enhanced with valuation context"""
        
        returns = df['Close'].pct_change().dropna()
        
        # Ensure we have pandas Series
        if not isinstance(returns, pd.Series):
            returns = pd.Series(returns)
        
        # Ensure we have pandas Series for prices
        prices = df['Close']
        if not isinstance(prices, pd.Series):
            prices = pd.Series(prices)
        
        # Calculate regime indicators
        volatility = returns.rolling(window=20).std()
        trend_strength = self._calculate_trend_strength(prices)
        mean_reversion_strength = self._calculate_mean_reversion_strength(returns)
        
        # Handle NaN values in volatility
        if volatility.empty or volatility.isna().all():
            current_vol = 0.02  # Default volatility
            vol_percentile = 0.5
        else:
            current_vol = volatility.iloc[-1] if not np.isnan(volatility.iloc[-1]) else 0.02
            vol_percentile = (volatility < current_vol).mean() if not np.isnan(current_vol) else 0.5
        
        # Enhanced regime detection with valuation context
        valuation_factor = valuation_metrics.valuation_score
        economic_factor = 1.0 if macroeconomic_metrics.economic_regime == 'expansion' else 0.5
        
        # Adjust regime detection based on valuation and economic factors
        if trend_strength > 0.7 and valuation_factor > 0.6:
            regime_type = 'trending'
            regime_probability = trend_strength * valuation_factor
        elif mean_reversion_strength > 0.7 and valuation_factor < 0.4:
            regime_type = 'mean_reverting'
            regime_probability = mean_reversion_strength * (1 - valuation_factor)
        elif vol_percentile > 0.8:
            regime_type = 'volatile'
            regime_probability = vol_percentile
        else:
            regime_type = 'stable'
            regime_probability = 1 - vol_percentile
        
        # Calculate regime duration
        regime_duration = self._calculate_regime_duration(regime_type, returns)
        
        # Calculate regime strength with valuation adjustment
        regime_strength = self._calculate_regime_strength(regime_type, returns) * valuation_factor
        
        return MarketRegime(
            regime_type=regime_type,
            regime_probability=regime_probability,
            regime_duration=regime_duration,
            regime_strength=regime_strength
        )
    
    def _calculate_position_sizing(self, df: pd.DataFrame, signals: MathematicalSignals, valuation_metrics: ValuationMetrics) -> Dict:
        """Calculate optimal position sizing using mathematical methods enhanced with valuation"""
        
        returns = df['Close'].pct_change().dropna()
        
        # Ensure we have pandas Series
        if not isinstance(returns, pd.Series):
            returns = pd.Series(returns)
        
        # Kelly Criterion position with valuation adjustment
        kelly_position = signals.optimal_position * valuation_metrics.valuation_score
        
        # Risk parity position with valuation adjustment
        risk_parity_position = self._calculate_risk_parity_position(returns) * valuation_metrics.valuation_score
        
        # Maximum Sharpe ratio position with valuation adjustment
        max_sharpe_position = self._calculate_max_sharpe_position(returns) * valuation_metrics.valuation_score
        
        # Minimum variance position
        min_variance_position = self._calculate_min_variance_position(returns)
        
        # Valuation-based position adjustment
        valuation_adjustment = valuation_metrics.valuation_score
        if valuation_metrics.relative_pcf_to_industry < 0.8:  # Undervalued relative to industry
            valuation_adjustment *= 1.2
        elif valuation_metrics.relative_pcf_to_industry > 1.2:  # Overvalued relative to industry
            valuation_adjustment *= 0.8
        
        # Combined position (weighted average with valuation adjustment)
        combined_position = (
            kelly_position * 0.3 +
            risk_parity_position * 0.25 +
            max_sharpe_position * 0.25 +
            min_variance_position * 0.2
        ) * valuation_adjustment
        
        return {
            'kelly_position': kelly_position,
            'risk_parity_position': risk_parity_position,
            'max_sharpe_position': max_sharpe_position,
            'min_variance_position': min_variance_position,
            'combined_position': combined_position,
            'recommended_position': np.clip(combined_position, -1, 1),
            'valuation_adjustment': valuation_adjustment
        }
    
    def _calculate_risk_metrics(self, df: pd.DataFrame, valuation_metrics: ValuationMetrics) -> Dict:
        """Calculate comprehensive risk metrics enhanced with valuation"""
        
        returns = df['Close'].pct_change().dropna()
        
        # Ensure we have pandas Series
        if not isinstance(returns, pd.Series):
            returns = pd.Series(returns)
        
        # Basic risk metrics
        volatility = returns.std() * np.sqrt(252)
        var_95 = np.percentile(returns, 5)
        cvar_95 = returns[returns <= var_95].mean()
        
        # Maximum drawdown
        cumulative_returns = (1 + returns).cumprod()
        rolling_max = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - rolling_max) / rolling_max
        max_drawdown = drawdown.min()
        
        # Tail risk metrics
        tail_risk = self._calculate_tail_risk(returns)
        
        # Correlation risk
        correlation_risk = self._calculate_correlation_risk(returns)
        
        # Liquidity risk (simplified)
        volume_volatility = df['Volume'].pct_change().std()
        liquidity_risk = 1 / (1 + volume_volatility)  # Higher volume = lower risk
        
        # Valuation-based risk adjustments
        valuation_risk = 1 - valuation_metrics.valuation_score  # Higher valuation = lower risk
        industry_risk = abs(valuation_metrics.relative_pcf_to_industry - 1.0)  # Deviation from industry average
        
        # Overall risk score with valuation adjustment
        risk_factors = [
            volatility,
            abs(var_95),
            abs(max_drawdown),
            tail_risk,
            correlation_risk,
            liquidity_risk,
            valuation_risk,
            industry_risk
        ]
        
        overall_risk_score = np.mean(risk_factors)
        
        # Risk level classification
        if overall_risk_score > 0.7:
            risk_level = 'high'
        elif overall_risk_score > 0.4:
            risk_level = 'moderate'
        else:
            risk_level = 'low'
        
        return {
            'volatility': volatility,
            'var_95': var_95,
            'cvar_95': cvar_95,
            'max_drawdown': max_drawdown,
            'tail_risk': tail_risk,
            'correlation_risk': correlation_risk,
            'liquidity_risk': liquidity_risk,
            'valuation_risk': valuation_risk,
            'industry_risk': industry_risk,
            'overall_risk_score': overall_risk_score,
            'risk_level': risk_level
        }
    
    def _calculate_arbitrage_opportunities(self, df: pd.DataFrame, valuation_metrics: ValuationMetrics) -> Dict:
        """Calculate statistical arbitrage opportunities enhanced with valuation metrics"""
        
        returns = df['Close'].pct_change().dropna()
        
        # Ensure we have pandas Series
        if not isinstance(returns, pd.Series):
            returns = pd.Series(returns)
        
        # Ensure we have pandas Series for prices
        prices = df['Close']
        if not isinstance(prices, pd.Series):
            prices = pd.Series(prices)
        
        # Pairs trading opportunities (simplified)
        pairs_opportunity = self._calculate_pairs_opportunity(returns)
        
        # Mean reversion opportunities enhanced with valuation
        mean_reversion_opportunity = self._calculate_mean_reversion_opportunity(prices)
        if valuation_metrics.valuation_score < 0.4:  # Undervalued
            mean_reversion_opportunity *= 1.5  # Increase opportunity
        
        # Momentum opportunities
        momentum_opportunity = self._calculate_momentum_opportunity(returns)
        
        # Volatility arbitrage opportunities
        volatility_opportunity = self._calculate_volatility_opportunity(returns)
        
        # Valuation arbitrage opportunities
        valuation_arbitrage = self._calculate_valuation_arbitrage(valuation_metrics)
        
        return {
            'pairs_opportunity': pairs_opportunity,
            'mean_reversion_opportunity': mean_reversion_opportunity,
            'momentum_opportunity': momentum_opportunity,
            'volatility_opportunity': volatility_opportunity,
            'valuation_arbitrage': valuation_arbitrage,
            'total_opportunity': (pairs_opportunity + mean_reversion_opportunity + 
                                momentum_opportunity + volatility_opportunity + valuation_arbitrage) / 5
        }
    
    def _calculate_valuation_arbitrage(self, valuation_metrics: ValuationMetrics) -> float:
        """Calculate valuation-based arbitrage opportunities"""
        
        # Identify valuation discrepancies
        valuation_score = valuation_metrics.valuation_score
        relative_pcf = valuation_metrics.relative_pcf_to_industry
        relative_ev_ebitda = valuation_metrics.relative_ev_ebitda_to_industry
        
        # Calculate arbitrage opportunity based on valuation metrics
        if valuation_score < 0.3 and (relative_pcf < 0.7 or relative_ev_ebitda < 0.7):
            # Significantly undervalued
            return 0.8
        elif valuation_score > 0.7 and (relative_pcf > 1.3 or relative_ev_ebitda > 1.3):
            # Significantly overvalued
            return 0.6
        else:
            # Fairly valued
            return 0.2
    
    def _generate_mathematical_recommendations(self, signals: MathematicalSignals, 
                                             regime: MarketRegime, 
                                             position_sizing: Dict,
                                             valuation_metrics: ValuationMetrics,
                                             macroeconomic_metrics: MacroeconomicMetrics) -> Dict:
        """Generate mathematical trading recommendations enhanced with valuation and macroeconomic context"""
        
        # Determine primary signal with valuation adjustment
        signal_strengths = {
            'mean_reversion': signals.mean_reversion_signal * (1 - valuation_metrics.valuation_score),
            'momentum': signals.momentum_signal * valuation_metrics.valuation_score,
            'volatility': signals.volatility_signal,
            'regime': signals.regime_signal
        }
        
        # Find the signal with maximum strength
        primary_signal = max(signal_strengths.items(), key=lambda x: x[1])[0]
        
        # Generate recommendation based on regime, signals, and valuation
        if regime.regime_type == 'trending' and signals.momentum_signal > 0.6 and valuation_metrics.valuation_score > 0.5:
            action = 'buy'
            confidence = signals.momentum_signal * valuation_metrics.valuation_score
        elif regime.regime_type == 'mean_reverting' and signals.mean_reversion_signal > 0.6 and valuation_metrics.valuation_score < 0.5:
            action = 'sell' if position_sizing['recommended_position'] > 0 else 'buy'
            confidence = signals.mean_reversion_signal * (1 - valuation_metrics.valuation_score)
        elif regime.regime_type == 'volatile':
            action = 'hold'
            confidence = 0.5
        else:
            action = 'hold'
            confidence = 0.3
        
        # Adjust confidence based on macroeconomic factors
        if macroeconomic_metrics.economic_regime == 'expansion':
            confidence *= 1.1
        elif macroeconomic_metrics.economic_regime == 'contraction':
            confidence *= 0.9
        
        # Calculate optimal position size
        optimal_size = position_sizing['recommended_position']
        
        return {
            'action': action,
            'confidence': confidence,
            'optimal_position_size': optimal_size,
            'primary_signal': primary_signal,
            'regime_consideration': regime.regime_type,
            'risk_adjusted_return': signals.risk_adjusted_return,
            'recommendation': f"{action.upper()} with {confidence:.1%} confidence based on {primary_signal} signal",
            'valuation_metrics': valuation_metrics.__dict__,
            'macroeconomic_metrics': macroeconomic_metrics.__dict__
        }
    
    # Mathematical calculation methods
    def _calculate_hurst_exponent(self, prices: pd.Series) -> float:
        """Calculate Hurst exponent for mean reversion detection"""
        try:
            if not isinstance(prices, pd.Series):
                prices = pd.Series(prices)
            if len(prices) < 20:
                return 0.5
            returns = prices.pct_change().dropna()
            if len(returns) < 10:
                return 0.5
            lags = range(2, min(20, len(returns) // 2))
            tau = []
            for lag in lags:
                if lag >= len(returns):
                    break
                diff = returns[lag:] - returns[:-lag]
                if len(diff) > 0:
                    tau.append(np.sqrt(np.var(diff)))
                else:
                    tau.append(1.0)
            lags_array = np.array(list(lags)[:len(tau)])
            tau_array = np.array(tau)
            # Filter out non-positive values
            mask = (lags_array > 0) & (tau_array > 0)
            lags_array = lags_array[mask]
            tau_array = tau_array[mask]
            if len(lags_array) < 2:
                return 0.5
            reg = np.polyfit(np.log(lags_array), np.log(tau_array), 1)
            hurst = reg[0] * 2.0
            return np.clip(hurst, 0.0, 1.0)
        except Exception as e:
            self.logger.warning(f"Error calculating Hurst exponent: {str(e)}")
            return 0.5
    
    def _calculate_momentum_signal(self, returns: pd.Series) -> float:
        """Calculate momentum signal using autocorrelation"""
        try:
            # Calculate autocorrelation at different lags
            autocorr_1 = returns.autocorr(lag=1)
            autocorr_5 = returns.autocorr(lag=5)
            autocorr_10 = returns.autocorr(lag=10)
            
            # Combine autocorrelations
            momentum_signal = (autocorr_1 + autocorr_5 + autocorr_10) / 3
            return max(0, momentum_signal)  # Only positive momentum
        except:
            return 0.0
    
    def _calculate_volatility_signal(self, returns: pd.Series) -> float:
        """Calculate volatility signal using GARCH-like approach"""
        try:
            # Rolling volatility
            rolling_vol = returns.rolling(window=20).std()
            current_vol = rolling_vol.iloc[-1]
            vol_percentile = (rolling_vol < current_vol).mean()
            
            # Volatility clustering
            vol_clustering = rolling_vol.autocorr()
            
            return (vol_percentile + vol_clustering) / 2
        except:
            return 0.5
    
    def _calculate_correlation_signal(self, returns: pd.Series) -> float:
        """Calculate correlation signal"""
        try:
            # Ensure we have a pandas Series
            if not isinstance(returns, pd.Series):
                returns = pd.Series(returns)
            
            # Rolling correlation with market (simplified)
            market_proxy = returns.rolling(window=20).mean()
            
            # Ensure market_proxy is also a Series
            if not isinstance(market_proxy, pd.Series):
                market_proxy = pd.Series(market_proxy)
            
            correlation = returns.corr(market_proxy)
            return abs(correlation) if not np.isnan(correlation) else 0.0
        except:
            return 0.0
    
    def _calculate_regime_signal(self, returns: pd.Series) -> float:
        """Calculate regime signal"""
        try:
            # Regime strength based on multiple factors
            volatility = returns.std()
            trend_strength = self._calculate_trend_strength(returns)
            mean_reversion_strength = self._calculate_mean_reversion_strength(returns)
            
            return (trend_strength + mean_reversion_strength) / 2
        except:
            return 0.5
    
    def _calculate_arbitrage_signal(self, prices: pd.Series) -> float:
        """Calculate arbitrage signal"""
        try:
            # Ensure we have a pandas Series
            if not isinstance(prices, pd.Series):
                prices = pd.Series(prices)
            
            # Price deviation from moving average
            sma_20 = prices.rolling(window=20).mean()
            
            # Handle NaN values
            if sma_20.empty or sma_20.isna().all() or prices.empty:
                return 0.0
            
            # Get last values safely
            current_price = prices.iloc[-1] if len(prices) > 0 else 0.0
            current_sma = sma_20.iloc[-1] if len(sma_20) > 0 else current_price
            
            if current_sma == 0:
                return 0.0
            
            deviation = (current_price - current_sma) / current_sma
            return abs(deviation) if not np.isnan(deviation) else 0.0
        except:
            return 0.0
    
    def _calculate_kelly_position(self, returns: pd.Series) -> float:
        """Calculate optimal position using Kelly Criterion"""
        try:
            win_rate = (returns > 0).mean()
            avg_win = returns[returns > 0].mean()
            avg_loss = abs(returns[returns < 0].mean())
            
            if avg_loss == 0:
                return 0.0
            
            kelly_fraction = (win_rate * avg_win - (1 - win_rate) * avg_loss) / avg_win
            return np.clip(kelly_fraction, -1, 1)
        except:
            return 0.0
    
    def _calculate_risk_adjusted_return(self, returns: pd.Series) -> float:
        """Calculate risk-adjusted return"""
        try:
            if returns.std() == 0:
                return 0.0
            return returns.mean() / returns.std() * np.sqrt(252)
        except:
            return 0.0
    
    def _calculate_trend_strength(self, prices: pd.Series) -> float:
        """Calculate trend strength"""
        try:
            # Ensure we have a pandas Series
            if not isinstance(prices, pd.Series):
                prices = pd.Series(prices)
            
            if len(prices) < 2:
                return 0.0
            
            # Linear regression slope
            x = np.arange(len(prices))
            y = prices.values
            slope, _, r_value, _, _ = stats.linregress(x, y)
            
            # Handle NaN values
            if np.isnan(r_value):
                return 0.0
            
            return abs(float(r_value))  # R-squared as trend strength
        except:
            return 0.0
    
    def _calculate_mean_reversion_strength(self, returns: pd.Series) -> float:
        """Calculate mean reversion strength"""
        try:
            # Ensure we have a pandas Series
            if not isinstance(returns, pd.Series):
                returns = pd.Series(returns)
            
            # Negative autocorrelation indicates mean reversion
            autocorr = returns.autocorr(lag=1)
            if np.isnan(autocorr):
                return 0.0
            return max(0, -float(autocorr)) if autocorr < 0 else 0.0
        except:
            return 0.0
    
    def _calculate_regime_duration(self, regime_type: str, returns: pd.Series) -> int:
        """Calculate current regime duration"""
        # Simplified regime duration calculation
        return 20  # Placeholder
    
    def _calculate_regime_strength(self, regime_type: str, returns: pd.Series) -> float:
        """Calculate regime strength"""
        try:
            if regime_type == 'trending':
                return self._calculate_trend_strength(returns)
            elif regime_type == 'mean_reverting':
                return self._calculate_mean_reversion_strength(returns)
            else:
                return 0.5
        except:
            return 0.5
    
    def _calculate_risk_parity_position(self, returns: pd.Series) -> float:
        """Calculate risk parity position"""
        try:
            volatility = returns.std()
            if volatility == 0:
                return 0.0
            return 1 / volatility  # Inverse volatility weighting
        except:
            return 0.0
    
    def _calculate_max_sharpe_position(self, returns: pd.Series) -> float:
        """Calculate maximum Sharpe ratio position"""
        try:
            if returns.std() == 0:
                return 0.0
            sharpe = returns.mean() / returns.std()
            return np.clip(sharpe, -1, 1)
        except:
            return 0.0
    
    def _calculate_min_variance_position(self, returns: pd.Series) -> float:
        """Calculate minimum variance position"""
        try:
            # For single asset, minimum variance is 0
            return 0.0
        except:
            return 0.0
    
    def _calculate_tail_risk(self, returns: pd.Series) -> float:
        """Calculate tail risk"""
        try:
            # Ensure we have a pandas Series
            if not isinstance(returns, pd.Series):
                returns = pd.Series(returns)
            
            if len(returns) == 0:
                return 0.0
            
            # Expected shortfall at 5% level
            var_95 = np.percentile(returns.values, 5)
            tail_risk = returns[returns <= var_95].mean()
            
            # Handle NaN values
            if np.isnan(tail_risk):
                return 0.0
            
            return abs(float(tail_risk))
        except:
            return 0.0
    
    def _calculate_correlation_risk(self, returns: pd.Series) -> float:
        """Calculate correlation risk"""
        try:
            # Ensure we have a pandas Series
            if not isinstance(returns, pd.Series):
                returns = pd.Series(returns)
            
            # Rolling correlation with market
            market_proxy = returns.rolling(window=20).mean()
            
            # Ensure market_proxy is also a Series
            if not isinstance(market_proxy, pd.Series):
                market_proxy = pd.Series(market_proxy)
            
            correlation = returns.corr(market_proxy)
            if np.isnan(correlation):
                return 0.0
            return abs(float(correlation))
        except:
            return 0.0
    
    def _calculate_pairs_opportunity(self, returns: pd.Series) -> float:
        """Calculate pairs trading opportunity"""
        # Simplified pairs trading opportunity
        return 0.0
    
    def _calculate_mean_reversion_opportunity(self, prices: pd.Series) -> float:
        """Calculate mean reversion opportunity"""
        try:
            # Ensure we have a pandas Series
            if not isinstance(prices, pd.Series):
                prices = pd.Series(prices)
            
            if len(prices) == 0:
                return 0.0
            
            sma_20 = prices.rolling(window=20).mean()
            
            # Handle NaN values
            if len(sma_20) == 0 or sma_20.isna().all():
                return 0.0
            
            # Get last values safely
            current_price = prices.iloc[-1] if len(prices) > 0 else 0.0
            current_sma = sma_20.iloc[-1] if len(sma_20) > 0 else current_price
            
            if current_sma == 0:
                return 0.0
            
            deviation = (current_price - current_sma) / current_sma
            if np.isnan(deviation):
                return 0.0
            return abs(float(deviation))
        except:
            return 0.0
    
    def _calculate_momentum_opportunity(self, returns: pd.Series) -> float:
        """Calculate momentum opportunity"""
        try:
            # Ensure we have a pandas Series
            if not isinstance(returns, pd.Series):
                returns = pd.Series(returns)
            
            if len(returns) == 0:
                return 0.0
            
            momentum_series = returns.rolling(window=20).mean()
            
            # Handle NaN values
            if len(momentum_series) == 0 or momentum_series.isna().all():
                return 0.0
            
            momentum = momentum_series.iloc[-1] if len(momentum_series) > 0 else 0.0
            if np.isnan(momentum):
                return 0.0
            return max(0, float(momentum))
        except:
            return 0.0
    
    def _calculate_volatility_opportunity(self, returns: pd.Series) -> float:
        """Calculate volatility opportunity"""
        try:
            # Ensure we have a pandas Series
            if not isinstance(returns, pd.Series):
                returns = pd.Series(returns)
            
            if len(returns) == 0:
                return 0.0
            
            rolling_vol = returns.rolling(window=20).std()
            if len(rolling_vol) == 0 or rolling_vol.isna().all():
                return 0.0
            
            current_vol = rolling_vol.iloc[-1] if len(rolling_vol) > 0 else 0.0
            if np.isnan(current_vol):
                return 0.0
            
            vol_percentile = (rolling_vol < current_vol).mean()
            if np.isnan(vol_percentile):
                return 0.0
            
            return float(vol_percentile)
        except:
            return 0.0
    
    async def _calculate_valuation_metrics(self, ticker: str, market_data: Dict) -> ValuationMetrics:
        """Calculate valuation metrics for mathematical analysis"""
        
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
            
            # Calculate combined valuation score
            valuation_score = self._calculate_valuation_score(
                price_to_cash_flow, ev_to_ebitda, relative_pcf_to_industry, 
                relative_ev_ebitda_to_industry, pe_ratio, pb_ratio
            )
            
            return ValuationMetrics(
                price_to_cash_flow=price_to_cash_flow or 0.0,
                ev_to_ebitda=ev_to_ebitda or 0.0,
                relative_pcf_to_industry=relative_pcf_to_industry,
                relative_ev_ebitda_to_industry=relative_ev_ebitda_to_industry,
                pe_ratio=pe_ratio or 0.0,
                pb_ratio=pb_ratio or 0.0,
                dividend_yield=dividend_yield or 0.0,
                market_cap=market_cap or 0.0,
                valuation_score=valuation_score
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
                market_cap=0.0,
                valuation_score=0.5
            )

    async def _get_macroeconomic_metrics(self) -> MacroeconomicMetrics:
        """Fetch current macroeconomic indicators"""
        
        try:
            # In a real implementation, this would fetch from economic data APIs
            return MacroeconomicMetrics(
                cpi=3.2,  # Current CPI inflation rate (annual)
                gdp=2.1,  # GDP growth rate (annual)
                interest_rate=5.25,  # Federal Funds Rate
                unemployment_rate=3.7,  # Unemployment rate
                inflation_rate=3.2,  # Inflation rate
                economic_regime='expansion'  # Economic regime classification
            )
            
        except Exception as e:
            self.logger.error(f"Error fetching macroeconomic metrics: {str(e)}")
            return MacroeconomicMetrics(
                cpi=0.0,
                gdp=0.0,
                interest_rate=0.0,
                unemployment_rate=0.0,
                inflation_rate=0.0,
                economic_regime='stable'
            )

    def _calculate_valuation_score(self, pcf: float, ev_ebitda: float, 
                                 relative_pcf: float, relative_ev_ebitda: float,
                                 pe_ratio: float, pb_ratio: float) -> float:
        """Calculate combined valuation score for mathematical analysis"""
        
        try:
            # Normalize each metric to 0-1 scale (lower = better value)
            pcf_score = min(1.0, max(0.0, (pcf - 5.0) / 20.0)) if pcf else 0.5
            ev_ebitda_score = min(1.0, max(0.0, (ev_ebitda - 10.0) / 30.0)) if ev_ebitda else 0.5
            relative_pcf_score = min(1.0, max(0.0, (relative_pcf - 0.5) / 1.0))
            relative_ev_ebitda_score = min(1.0, max(0.0, (relative_ev_ebitda - 0.5) / 1.0))
            pe_score = min(1.0, max(0.0, (pe_ratio - 10.0) / 30.0)) if pe_ratio else 0.5
            pb_score = min(1.0, max(0.0, (pb_ratio - 1.0) / 5.0)) if pb_ratio else 0.5
            
            # Weighted average (lower score = better value)
            weights = [0.2, 0.2, 0.15, 0.15, 0.15, 0.15]
            scores = [pcf_score, ev_ebitda_score, relative_pcf_score, 
                     relative_ev_ebitda_score, pe_score, pb_score]
            
            valuation_score = sum(w * s for w, s in zip(weights, scores))
            
            # Invert so higher score = better value
            return 1.0 - valuation_score
            
        except Exception as e:
            self.logger.error(f"Error calculating valuation score: {str(e)}")
            return 0.5

    async def _get_industry_peers(self, ticker: str) -> List[str]:
        """Get industry peers for relative valuation analysis"""
        
        industry_peers = {
            'AAPL': ['MSFT', 'GOOGL', 'META', 'NVDA', 'TSLA'],
            'MSFT': ['AAPL', 'GOOGL', 'META', 'NVDA', 'ORCL'],
            'GOOGL': ['AAPL', 'MSFT', 'META', 'AMZN', 'NFLX'],
            'TSLA': ['F', 'GM', 'TM', 'NIO', 'XPEV'],
            'NVDA': ['AMD', 'INTC', 'TSM', 'ASML', 'QCOM']
        }
        
        return industry_peers.get(ticker, ['SPY', 'QQQ', 'IWM'])

    async def _calculate_industry_averages(self, peers: List[str]) -> Tuple[float, float]:
        """Calculate average P/CF and EV/EBITDA for industry peers"""
        
        try:
            # In a real implementation, this would fetch data for all peers
            industry_pcf_avg = 15.0  # Average P/CF for technology sector
            industry_ev_ebitda_avg = 20.0  # Average EV/EBITDA for technology sector
            
            return industry_pcf_avg, industry_ev_ebitda_avg
            
        except Exception as e:
            self.logger.error(f"Error calculating industry averages: {str(e)}")
            return 15.0, 20.0

    def _get_default_analysis(self) -> Dict:
        """Return default analysis when data is unavailable"""
        return {
            'mathematical_signals': {},
            'valuation_metrics': {},
            'macroeconomic_metrics': {},
            'market_regime': {},
            'position_sizing': {},
            'risk_metrics': {},
            'arbitrage_opportunities': {},
            'recommendations': {'action': 'hold', 'confidence': 0.0},
            'analysis_timestamp': datetime.now().isoformat()
        }
