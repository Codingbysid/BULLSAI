#!/usr/bin/env python3
"""
Enhanced Trading Assistant with News API and Alpaca Integration
AI-powered trading assistant that provides intelligent suggestions and analysis
"""

import asyncio
import json
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import warnings
import sys
import os
warnings.filterwarnings('ignore')

# Add parent directory to path for utils imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from utils.logger import get_logger
from config import Config
from enhanced_data_pipeline import EnhancedDataPipeline
from models.baseline_rl_agent import BaselineRLAgent
from models.quantitative_model import QuantitativeModel
from portfolio_manager import PortfolioManager
from profile_manager import ProfileManager

class EnhancedTradingAssistant:
    """Enhanced trading assistant with comprehensive data analysis and AI-powered suggestions"""
    
    def __init__(self):
        self.config = Config()
        self.logger = get_logger(__name__)
        
        # Initialize components
        self.data_pipeline = EnhancedDataPipeline()
        self.rl_agent = BaselineRLAgent()
        self.quantitative_model = QuantitativeModel()
        self.portfolio_manager = PortfolioManager()
        self.profile_manager = ProfileManager()
        
        # Assistant state
        self.conversation_history = []
        self.user_preferences = {}
        self.analysis_cache = {}
        
        self.logger.info("Enhanced Trading Assistant initialized")

    async def get_trading_analysis(self, ticker: str, user_id: str = None, 
                                 analysis_type: str = "comprehensive") -> Dict:
        """Get comprehensive trading analysis and suggestions"""
        
        try:
            self.logger.info(f"Getting trading analysis for {ticker}")
            
            # Get user preferences if available
            user_prefs = self.profile_manager.get_user_preferences(str(user_id) if user_id is not None else "")
            
            # Get comprehensive data analysis
            data_analysis = await self.data_pipeline.get_comprehensive_analysis(ticker)
            
            # Generate AI-powered insights
            ai_insights = await self._generate_ai_insights(ticker, data_analysis, user_prefs)
            
            # Create trading suggestions
            trading_suggestions = self._create_trading_suggestions(
                ticker, data_analysis, ai_insights, user_prefs
            )
            
            # Format response for assistant
            response = {
                'ticker': ticker,
                'timestamp': datetime.now().isoformat(),
                'analysis_type': analysis_type,
                'market_overview': self._create_market_overview(data_analysis),
                'technical_analysis': self._create_technical_analysis(data_analysis),
                'sentiment_analysis': self._create_sentiment_analysis(data_analysis),
                'ai_insights': ai_insights,
                'trading_suggestions': trading_suggestions,
                'risk_assessment': self._assess_risks(data_analysis, ai_insights),
                'data_quality': data_analysis.get('data_quality', {}),
                'confidence_score': self._calculate_confidence(data_analysis, ai_insights)
            }
            
            # Cache the analysis
            self.analysis_cache[ticker] = {
                'data': response,
                'timestamp': datetime.now(),
                'expires': datetime.now() + timedelta(minutes=30)
            }
            
            return response
            
        except Exception as e:
            self.logger.error(f"Error getting trading analysis for {ticker}: {str(e)}")
            return self._get_error_response(ticker, str(e))

    async def _generate_ai_insights(self, ticker: str, data_analysis: Dict, 
                                  user_prefs: Dict) -> Dict:
        """Generate AI-powered insights using multiple models"""
        
        try:
            insights = {
                'rl_agent_insights': {},
                'sentiment_insights': {},
                'quantitative_insights': {},
                'combined_analysis': {}
            }
            
            # RL Agent insights
            if data_analysis.get('technical_indicators') is not None:
                market_data = data_analysis.get('market_data', {})
                technical_indicators = data_analysis.get('technical_indicators', {})
                insights['rl_agent_insights'] = await self.rl_agent.analyze(
                    ticker, market_data, technical_indicators
                )
            
            # Sentiment insights (removed for baseline model)
            insights['sentiment_insights'] = {
                'status': 'disabled',
                'message': 'Sentiment analysis disabled in baseline model'
            }
            
            # Quantitative insights
            if data_analysis.get('technical_indicators'):
                tech_data = data_analysis['technical_indicators']
                insights['quantitative_insights'] = self.quantitative_model.analyze_indicators(
                    ticker, tech_data
                )
            
            # Combine insights
            insights['combined_analysis'] = self._combine_ai_insights(insights, user_prefs)
            
            return insights
            
        except Exception as e:
            self.logger.error(f"Error generating AI insights: {str(e)}")
            return {
                'rl_agent_insights': {'error': str(e)},
                'sentiment_insights': {'error': str(e)},
                'quantitative_insights': {'error': str(e)},
                'combined_analysis': {'error': str(e)}
            }

    # Note: _prepare_rl_data method removed as baseline RL agent uses direct market_data and technical_indicators

    def _combine_ai_insights(self, insights: Dict, user_prefs: Dict) -> Dict:
        """Combine insights from multiple AI models"""
        
        try:
            combined = {
                'overall_signal': 'neutral',
                'confidence': 0.5,
                'key_factors': [],
                'model_agreement': 0.5,
                'recommendations': []
            }
            
            # Extract signals from each model
            signals = []
            weights = []
            
            # RL Agent signal
            rl_insights = insights.get('rl_agent_insights', {})
            if 'signal' in rl_insights:
                signals.append(rl_insights['signal'])
                weights.append(0.4)  # RL agent gets highest weight
            
            # Sentiment signal
            sentiment_insights = insights.get('sentiment_insights', {})
            if 'signal' in sentiment_insights:
                signals.append(sentiment_insights['signal'])
                weights.append(0.3)
            
            # Quantitative signal
            quant_insights = insights.get('quantitative_insights', {})
            if 'signal' in quant_insights:
                signals.append(quant_insights['signal'])
                weights.append(0.3)
            
            if signals and weights:
                # Calculate weighted signal
                signal_mapping = {'buy': 1, 'sell': -1, 'hold': 0, 'neutral': 0}
                numeric_signals = [signal_mapping.get(s.lower(), 0) for s in signals]
                
                weighted_signal = sum(s * w for s, w in zip(numeric_signals, weights))
                
                # Determine overall signal
                if weighted_signal > 0.3:
                    combined['overall_signal'] = 'buy'
                elif weighted_signal < -0.3:
                    combined['overall_signal'] = 'sell'
                else:
                    combined['overall_signal'] = 'hold'
                
                # Calculate confidence and agreement
                combined['confidence'] = min(0.9, 0.5 + abs(weighted_signal) * 0.4)
                
                # Model agreement (how many models agree)
                unique_signals = set(s.lower() for s in signals)
                if len(unique_signals) == 1:
                    combined['model_agreement'] = 1.0
                elif len(unique_signals) == 2:
                    combined['model_agreement'] = 0.7
                else:
                    combined['model_agreement'] = 0.4
            
            # Generate recommendations
            combined['recommendations'] = self._generate_recommendations(insights, combined['overall_signal'])
            
            return combined
            
        except Exception as e:
            self.logger.error(f"Error combining AI insights: {str(e)}")
            return {
                'overall_signal': 'neutral',
                'confidence': 0.3,
                'key_factors': ['Error combining insights'],
                'model_agreement': 0.0,
                'recommendations': ['Unable to generate recommendations due to error']
            }

    def _generate_recommendations(self, insights: Dict, overall_signal: str) -> List[str]:
        """Generate specific trading recommendations"""
        
        recommendations = []
        
        try:
            if overall_signal == 'buy':
                recommendations.append("Consider buying on pullbacks to support levels")
                recommendations.append("Set stop-loss below recent support levels")
                recommendations.append("Monitor for breakout above resistance")
                
                # Add specific recommendations based on insights
                rl_insights = insights.get('rl_agent_insights', {})
                if 'confidence' in rl_insights and rl_insights['confidence'] > 0.7:
                    recommendations.append("Strong buy signal from AI model")
                
                sentiment_insights = insights.get('sentiment_insights', {})
                if sentiment_insights.get('sentiment_score', 0) > 0.3:
                    recommendations.append("Positive sentiment supports bullish outlook")
                    
            elif overall_signal == 'sell':
                recommendations.append("Consider selling on rallies to resistance levels")
                recommendations.append("Set stop-loss above recent resistance levels")
                recommendations.append("Monitor for breakdown below support")
                
                # Add specific recommendations
                rl_insights = insights.get('rl_agent_insights', {})
                if 'confidence' in rl_insights and rl_insights['confidence'] > 0.7:
                    recommendations.append("Strong sell signal from AI model")
                
                sentiment_insights = insights.get('sentiment_insights', {})
                if sentiment_insights.get('sentiment_score', 0) < -0.3:
                    recommendations.append("Negative sentiment supports bearish outlook")
                    
            else:  # hold/neutral
                recommendations.append("Monitor for clearer directional signals")
                recommendations.append("Consider range-bound trading strategies")
                recommendations.append("Wait for confirmation before taking positions")
            
            # Add risk management recommendations
            recommendations.append("Always use proper position sizing")
            recommendations.append("Consider diversifying across multiple positions")
            recommendations.append("Review and adjust stop-loss levels regularly")
            
        except Exception as e:
            self.logger.error(f"Error generating recommendations: {str(e)}")
            recommendations = ["Unable to generate specific recommendations"]
        
        return recommendations

    def _create_market_overview(self, data_analysis: Dict) -> Dict:
        """Create market overview summary"""
        
        try:
            market_data = data_analysis.get('market_data', {})
            technical_indicators = data_analysis.get('technical_indicators', {})
            
            overview = {
                'current_price': market_data.get('current_price', 0),
                'price_change': market_data.get('change', 0),
                'price_change_percent': market_data.get('change_percent', '0%'),
                'volume': market_data.get('volume', 0),
                'day_range': f"{market_data.get('low', 0)} - {market_data.get('high', 0)}",
                'key_levels': {
                    'support': technical_indicators.get('bb_lower', 0),
                    'resistance': technical_indicators.get('bb_upper', 0),
                    'sma_20': technical_indicators.get('sma_20', 0),
                    'sma_50': technical_indicators.get('sma_50', 0)
                },
                'market_status': self._determine_market_status(market_data, technical_indicators)
            }
            
            return overview
            
        except Exception as e:
            self.logger.error(f"Error creating market overview: {str(e)}")
            return {'error': str(e)}

    def _create_technical_analysis(self, data_analysis: Dict) -> Dict:
        """Create technical analysis summary"""
        
        try:
            tech_indicators = data_analysis.get('technical_indicators', {})
            
            analysis = {
                'trend_analysis': {
                    'short_term': self._analyze_trend(tech_indicators, 'short'),
                    'medium_term': self._analyze_trend(tech_indicators, 'medium'),
                    'long_term': self._analyze_trend(tech_indicators, 'long')
                },
                'momentum_indicators': {
                    'rsi': {
                        'value': tech_indicators.get('rsi', 50),
                        'signal': self._get_rsi_signal(tech_indicators.get('rsi', 50))
                    },
                    'macd': {
                        'value': tech_indicators.get('macd', 0),
                        'signal': self._get_macd_signal(tech_indicators)
                    },
                    'price_momentum': tech_indicators.get('price_momentum', 0)
                },
                'volume_analysis': {
                    'volume_ratio': tech_indicators.get('volume_ratio', 1),
                    'volume_trend': self._analyze_volume_trend(tech_indicators)
                },
                'support_resistance': {
                    'bollinger_bands': {
                        'upper': tech_indicators.get('bb_upper', 0),
                        'middle': tech_indicators.get('bb_middle', 0),
                        'lower': tech_indicators.get('bb_lower', 0),
                        'width': tech_indicators.get('bb_width', 0)
                    }
                }
            }
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Error creating technical analysis: {str(e)}")
            return {'error': str(e)}

    def _create_sentiment_analysis(self, data_analysis: Dict) -> Dict:
        """Create sentiment analysis summary"""
        
        try:
            sentiment_data = data_analysis.get('sentiment_analysis', {})
            
            analysis = {
                'overall_sentiment': {
                    'score': sentiment_data.get('combined_sentiment', 0),
                    'interpretation': self._interpret_sentiment(sentiment_data.get('combined_sentiment', 0))
                },
                'news_sentiment': {
                    'score': sentiment_data.get('news_sentiment', {}).get('overall', 0),
                    'distribution': sentiment_data.get('news_sentiment', {}).get('distribution', {}),
                    'recent_trend': sentiment_data.get('news_sentiment', {}).get('recent', 0)
                },
                'market_sentiment': {
                    'price_momentum': sentiment_data.get('market_sentiment', {}).get('price_momentum', 0),
                    'volatility': sentiment_data.get('market_sentiment', {}).get('volatility', 0),
                    'trend_direction': sentiment_data.get('market_sentiment', {}).get('trend_direction', 'sideways')
                },
                'sentiment_insights': self._generate_sentiment_insights(sentiment_data)
            }
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Error creating sentiment analysis: {str(e)}")
            return {'error': str(e)}

    def _create_trading_suggestions(self, ticker: str, data_analysis: Dict, 
                                  ai_insights: Dict, user_prefs: Dict) -> Dict:
        """Create comprehensive trading suggestions"""
        
        try:
            suggestions = {
                'primary_action': 'monitor',
                'confidence_level': 'medium',
                'entry_points': [],
                'exit_points': [],
                'risk_management': [],
                'time_horizon': 'short_term',
                'rationale': [],
                'caveats': []
            }
            
            # Determine primary action based on AI insights
            combined_analysis = ai_insights.get('combined_analysis', {})
            overall_signal = combined_analysis.get('overall_signal', 'neutral')
            confidence = combined_analysis.get('confidence', 0.5)
            
            if overall_signal == 'buy' and confidence > 0.6:
                suggestions['primary_action'] = 'buy'
                suggestions['confidence_level'] = 'high' if confidence > 0.8 else 'medium'
            elif overall_signal == 'sell' and confidence > 0.6:
                suggestions['primary_action'] = 'sell'
                suggestions['confidence_level'] = 'high' if confidence > 0.8 else 'medium'
            else:
                suggestions['primary_action'] = 'monitor'
                suggestions['confidence_level'] = 'low'
            
            # Generate entry and exit points
            market_data = data_analysis.get('market_data', {})
            tech_indicators = data_analysis.get('technical_indicators', {})
            current_price = market_data.get('current_price', 0)
            
            if suggestions['primary_action'] == 'buy':
                suggestions['entry_points'] = [
                    f"Current price: ${current_price:.2f}",
                    f"Pullback to support: ${tech_indicators.get('bb_lower', current_price * 0.95):.2f}",
                    f"Breakout above resistance: ${tech_indicators.get('bb_upper', current_price * 1.05):.2f}"
                ]
                suggestions['exit_points'] = [
                    f"Take profit at: ${current_price * 1.1:.2f}",
                    f"Stop loss at: ${current_price * 0.95:.2f}"
                ]
            elif suggestions['primary_action'] == 'sell':
                suggestions['entry_points'] = [
                    f"Current price: ${current_price:.2f}",
                    f"Rally to resistance: ${tech_indicators.get('bb_upper', current_price * 1.05):.2f}"
                ]
                suggestions['exit_points'] = [
                    f"Take profit at: ${current_price * 0.9:.2f}",
                    f"Stop loss at: ${current_price * 1.05:.2f}"
                ]
            
            # Risk management suggestions
            suggestions['risk_management'] = [
                "Use position sizing (1-2% of portfolio per trade)",
                "Set stop-loss orders",
                "Consider trailing stops for profitable positions",
                "Monitor for news events that could impact the stock"
            ]
            
            # Rationale
            suggestions['rationale'] = combined_analysis.get('recommendations', [])
            
            # Caveats
            data_quality = data_analysis.get('data_quality', {})
            if data_quality.get('overall_score', 0) < 0.6:
                suggestions['caveats'].append("Analysis based on limited data quality")
            
            if combined_analysis.get('model_agreement', 0) < 0.5:
                suggestions['caveats'].append("AI models show low agreement - proceed with caution")
            
            return suggestions
            
        except Exception as e:
            self.logger.error(f"Error creating trading suggestions: {str(e)}")
            return {
                'primary_action': 'monitor',
                'confidence_level': 'low',
                'entry_points': [],
                'exit_points': [],
                'risk_management': ['Unable to generate suggestions due to error'],
                'time_horizon': 'short_term',
                'rationale': ['Error in analysis'],
                'caveats': ['Analysis unavailable']
            }

    def _assess_risks(self, data_analysis: Dict, ai_insights: Dict) -> Dict:
        """Assess trading risks"""
        
        try:
            risks = {
                'overall_risk_level': 'medium',
                'risk_factors': [],
                'risk_score': 0.5,
                'mitigation_strategies': []
            }
            
            risk_score = 0.5  # Base risk score
            
            # Volatility risk
            sentiment_data = data_analysis.get('sentiment_analysis', {})
            market_sentiment = sentiment_data.get('market_sentiment', {})
            volatility = market_sentiment.get('volatility', 0)
            
            if volatility > 30:
                risk_score += 0.2
                risks['risk_factors'].append(f"High volatility: {volatility:.1f}%")
            elif volatility > 20:
                risk_score += 0.1
                risks['risk_factors'].append(f"Moderate volatility: {volatility:.1f}%")
            
            # Data quality risk
            data_quality = data_analysis.get('data_quality', {})
            quality_score = data_quality.get('overall_score', 0.5)
            
            if quality_score < 0.5:
                risk_score += 0.2
                risks['risk_factors'].append("Low data quality")
            elif quality_score < 0.7:
                risk_score += 0.1
                risks['risk_factors'].append("Moderate data quality")
            
            # Model agreement risk
            combined_analysis = ai_insights.get('combined_analysis', {})
            model_agreement = combined_analysis.get('model_agreement', 0.5)
            
            if model_agreement < 0.4:
                risk_score += 0.2
                risks['risk_factors'].append("Low AI model agreement")
            elif model_agreement < 0.6:
                risk_score += 0.1
                risks['risk_factors'].append("Moderate AI model agreement")
            
            # Determine overall risk level
            if risk_score > 0.7:
                risks['overall_risk_level'] = 'high'
            elif risk_score > 0.5:
                risks['overall_risk_level'] = 'medium'
            else:
                risks['overall_risk_level'] = 'low'
            
            risks['risk_score'] = min(1.0, risk_score)
            
            # Mitigation strategies
            risks['mitigation_strategies'] = [
                "Use smaller position sizes for higher risk trades",
                "Set tighter stop-loss orders",
                "Monitor positions more frequently",
                "Consider hedging strategies",
                "Diversify across multiple positions"
            ]
            
            return risks
            
        except Exception as e:
            self.logger.error(f"Error assessing risks: {str(e)}")
            return {
                'overall_risk_level': 'unknown',
                'risk_factors': ['Unable to assess risks'],
                'risk_score': 0.5,
                'mitigation_strategies': ['Proceed with caution']
            }

    def _calculate_confidence(self, data_analysis: Dict, ai_insights: Dict) -> float:
        """Calculate enhanced confidence score with 5 factors"""
        
        try:
            # Get market data for volatility calculation
            historical_data = data_analysis.get('historical_data')
            current_time = datetime.now()
            
            # 1. Base ensemble confidence (30%)
            combined_analysis = ai_insights.get('combined_analysis', {})
            base_confidence = combined_analysis.get('confidence', 0.5)
            
            # 2. Historical model accuracy (25%) - placeholder for now, will be enhanced
            # This would track actual performance over time
            historical_accuracy = self._get_historical_accuracy(data_analysis.get('ticker', ''))
            
            # 3. Market stability factor (20%)
            market_stability = self._calculate_market_stability(historical_data)
            
            # 4. Model agreement factor (15%)
            model_agreement = self._calculate_model_agreement(ai_insights)
            
            # 5. Data freshness factor (10%)
            data_freshness = self._calculate_data_freshness(data_analysis, current_time)
            
            # Calculate weighted final confidence
            final_confidence = (
                base_confidence * 0.30 +
                historical_accuracy * 0.25 +
                market_stability * 0.20 +
                model_agreement * 0.15 +
                data_freshness * 0.10
            )
            
            # Ensure confidence stays within reasonable bounds
            final_confidence = max(0.15, min(0.95, final_confidence))
            
            # Log confidence breakdown for debugging
            self.logger.debug(f"Confidence breakdown - Base: {base_confidence:.3f}, "
                            f"Historical: {historical_accuracy:.3f}, "
                            f"Stability: {market_stability:.3f}, "
                            f"Agreement: {model_agreement:.3f}, "
                            f"Freshness: {data_freshness:.3f}, "
                            f"Final: {final_confidence:.3f}")
            
            return final_confidence
            
        except Exception as e:
            self.logger.error(f"Error calculating enhanced confidence: {str(e)}")
            return 0.5
    
    def _get_historical_accuracy(self, ticker: str) -> float:
        """Get historical accuracy for this ticker/model combination"""
        try:
            # This is a placeholder - in production this would query actual performance DB
            # For now, simulate realistic historical accuracy based on market conditions
            base_accuracy = 0.68
            
            # Adjust based on ticker volatility (more volatile = harder to predict)
            volatility_factor = 1.0
            if ticker in ['TSLA']:  # High volatility
                volatility_factor = 0.85
            elif ticker in ['VOO']:  # Low volatility
                volatility_factor = 1.1
            elif ticker in ['AAPL', 'MSFT']:  # Medium volatility
                volatility_factor = 0.95
            
            return min(0.85, base_accuracy * volatility_factor)
            
        except Exception as e:
            self.logger.error(f"Error getting historical accuracy: {str(e)}")
            return 0.68
    
    def _calculate_market_stability(self, historical_data) -> float:
        """Calculate market stability factor (1 - normalized_volatility)"""
        try:
            if historical_data is None or len(historical_data) < 20:
                return 0.6  # Default for insufficient data
            
            # Calculate 20-day volatility
            returns = historical_data['Close'].pct_change().dropna()
            if len(returns) < 10:
                return 0.6
            
            volatility = returns.tail(20).std() * np.sqrt(252)  # Annualized volatility
            
            # Normalize volatility (0.1 = very stable, 0.6+ = very volatile)
            normalized_volatility = min(1.0, volatility / 0.6)
            
            # Convert to stability score (higher = more stable)
            stability = 1.0 - normalized_volatility
            
            return max(0.1, min(0.9, stability))
            
        except Exception as e:
            self.logger.error(f"Error calculating market stability: {str(e)}")
            return 0.6
    
    def _calculate_model_agreement(self, ai_insights: Dict) -> float:
        """Calculate agreement between different AI models"""
        try:
            # Extract signals from different models
            signals = []
            
            # RL Agent signal
            rl_insights = ai_insights.get('rl_agent_insights', {})
            if rl_insights.get('action'):
                signals.append(self._action_to_numeric(rl_insights['action']))
            
            # Sentiment signal  
            sentiment_insights = ai_insights.get('sentiment_insights', {})
            if sentiment_insights.get('overall_sentiment'):
                signals.append(self._sentiment_to_numeric(sentiment_insights['overall_sentiment']))
            
            # Quantitative signal
            quant_insights = ai_insights.get('quantitative_insights', {})
            if quant_insights.get('recommendation'):
                signals.append(self._action_to_numeric(quant_insights['recommendation']))
            
            if len(signals) < 2:
                return 0.5  # Default when insufficient model data
            
            # Calculate variance of signals (lower variance = higher agreement)
            signal_variance = np.var(signals)
            
            # Convert variance to agreement score (0 variance = 100% agreement)
            max_variance = 2.0  # Maximum expected variance
            agreement = 1.0 - min(1.0, signal_variance / max_variance)
            
            return max(0.2, min(0.9, agreement))
            
        except Exception as e:
            self.logger.error(f"Error calculating model agreement: {str(e)}")
            return 0.5
    
    def _calculate_data_freshness(self, data_analysis: Dict, current_time: datetime) -> float:
        """Calculate data freshness factor with time decay"""
        try:
            # Get data timestamps
            data_quality = data_analysis.get('data_quality', {})
            data_timestamp = data_analysis.get('timestamp')
            
            if not data_timestamp:
                return 0.7  # Default for missing timestamp
            
            # Parse timestamp
            if isinstance(data_timestamp, str):
                data_time = datetime.fromisoformat(data_timestamp.replace('Z', '+00:00'))
            else:
                data_time = data_timestamp
            
            # Calculate time since data was generated
            time_diff = current_time - data_time.replace(tzinfo=None)
            hours_old = time_diff.total_seconds() / 3600
            
            # Time decay function (exponential decay)
            # Fresh data (< 1 hour) = 1.0, 24 hours = 0.5, 48 hours = 0.25
            freshness = np.exp(-hours_old / 24)  # Half-life of 24 hours
            
            # Data quality multiplier
            quality_score = data_quality.get('overall_score', 0.8)
            
            # Combined freshness score
            combined_freshness = freshness * quality_score
            
            return max(0.1, min(1.0, combined_freshness))
            
        except Exception as e:
            self.logger.error(f"Error calculating data freshness: {str(e)}")
            return 0.7
    
    def _action_to_numeric(self, action: str) -> float:
        """Convert action to numeric value for agreement calculation"""
        action_map = {
            'buy': 1.0,
            'strong_buy': 1.0,
            'hold': 0.0,
            'neutral': 0.0,
            'sell': -1.0,
            'strong_sell': -1.0
        }
        return action_map.get(action.lower(), 0.0)
    
    def _sentiment_to_numeric(self, sentiment: str) -> float:
        """Convert sentiment to numeric value"""
        sentiment_map = {
            'very_positive': 1.0,
            'positive': 0.5,
            'neutral': 0.0,
            'negative': -0.5,
            'very_negative': -1.0
        }
        return sentiment_map.get(sentiment.lower(), 0.0)

    # Helper methods for analysis
    def _determine_market_status(self, market_data: Dict, tech_indicators: Dict) -> str:
        """Determine overall market status"""
        try:
            current_price = market_data.get('current_price', 0)
            sma_20 = tech_indicators.get('sma_20', current_price)
            sma_50 = tech_indicators.get('sma_50', current_price)
            
            if current_price > sma_20 > sma_50:
                return "bullish"
            elif current_price < sma_20 < sma_50:
                return "bearish"
            else:
                return "sideways"
        except:
            return "unknown"

    def _analyze_trend(self, tech_indicators: Dict, timeframe: str) -> str:
        """Analyze trend for different timeframes"""
        try:
            if timeframe == 'short':
                ema_12 = tech_indicators.get('ema_12', 0)
                ema_26 = tech_indicators.get('ema_26', 0)
                return "up" if ema_12 > ema_26 else "down"
            elif timeframe == 'medium':
                sma_20 = tech_indicators.get('sma_20', 0)
                sma_50 = tech_indicators.get('sma_50', 0)
                return "up" if sma_20 > sma_50 else "down"
            else:
                return "neutral"
        except:
            return "unknown"

    def _get_rsi_signal(self, rsi: float) -> str:
        """Get RSI signal"""
        if rsi > 70:
            return "overbought"
        elif rsi < 30:
            return "oversold"
        else:
            return "neutral"

    def _get_macd_signal(self, tech_indicators: Dict) -> str:
        """Get MACD signal"""
        try:
            macd = tech_indicators.get('macd', 0)
            macd_signal = tech_indicators.get('macd_signal', 0)
            if macd > macd_signal:
                return "bullish"
            else:
                return "bearish"
        except:
            return "neutral"

    def _analyze_volume_trend(self, tech_indicators: Dict) -> str:
        """Analyze volume trend"""
        try:
            volume_ratio = tech_indicators.get('volume_ratio', 1)
            if volume_ratio > 1.5:
                return "high"
            elif volume_ratio > 1.0:
                return "normal"
            else:
                return "low"
        except:
            return "unknown"

    def _interpret_sentiment(self, sentiment_score: float) -> str:
        """Interpret sentiment score"""
        if sentiment_score > 0.3:
            return "very_positive"
        elif sentiment_score > 0.1:
            return "positive"
        elif sentiment_score < -0.3:
            return "very_negative"
        elif sentiment_score < -0.1:
            return "negative"
        else:
            return "neutral"

    def _generate_sentiment_insights(self, sentiment_data: Dict) -> List[str]:
        """Generate insights from sentiment data"""
        insights = []
        
        try:
            news_sentiment = sentiment_data.get('news_sentiment', {})
            market_sentiment = sentiment_data.get('market_sentiment', {})
            
            # News sentiment insights
            overall_news = news_sentiment.get('overall', 0)
            if overall_news > 0.2:
                insights.append("News sentiment is generally positive")
            elif overall_news < -0.2:
                insights.append("News sentiment is generally negative")
            
            # Market sentiment insights
            price_momentum = market_sentiment.get('price_momentum', 0)
            if abs(price_momentum) > 5:
                insights.append(f"Strong price momentum: {price_momentum:.1f}%")
            
            # Sentiment agreement
            news_score = news_sentiment.get('overall', 0)
            market_score = np.tanh(market_sentiment.get('price_momentum', 0) / 10)
            
            if abs(news_score - market_score) < 0.2:
                insights.append("News and market sentiment are aligned")
            else:
                insights.append("News and market sentiment show divergence")
                
        except Exception as e:
            insights.append("Unable to generate sentiment insights")
        
        return insights

    def _get_error_response(self, ticker: str, error_message: str) -> Dict:
        """Get error response"""
        return {
            'ticker': ticker,
            'timestamp': datetime.now().isoformat(),
            'error': error_message,
            'market_overview': {'error': 'Data unavailable'},
            'technical_analysis': {'error': 'Data unavailable'},
            'sentiment_analysis': {'error': 'Data unavailable'},
            'ai_insights': {'error': 'Analysis unavailable'},
            'trading_suggestions': {
                'primary_action': 'monitor',
                'confidence_level': 'low',
                'rationale': ['Unable to analyze due to error'],
                'caveats': [error_message]
            },
            'risk_assessment': {
                'overall_risk_level': 'unknown',
                'risk_factors': ['Analysis unavailable'],
                'mitigation_strategies': ['Proceed with extreme caution']
            },
            'data_quality': {'overall_score': 0, 'grade': 'F'},
            'confidence_score': 0.1
        }

    async def close(self):
        """Close the trading assistant"""
        try:
            if hasattr(self.data_pipeline, 'close'):
                await self.data_pipeline.close()
            self.logger.info("Enhanced Trading Assistant closed")
        except Exception as e:
            self.logger.error(f"Error closing trading assistant: {str(e)}")

# Initialize enhanced trading assistant
def initialize_enhanced_trading_assistant():
    """Initialize and return enhanced trading assistant instance"""
    return EnhancedTradingAssistant()
