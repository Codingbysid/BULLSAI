"""
Enhanced Trading Agent
Comprehensive trading agent integrating all models for US market trading
"""

import asyncio
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

from utils.logger import get_logger
from utils.cache_manager import CacheManager
from utils.connection_pool import ConnectionPool
from utils.database_optimizer import DatabaseOptimizer
from config import Config
from models.enhanced_rl_agent import EnhancedRLAgent
from models.quantitative_model import QuantitativeModel
from models.mathematical_model import MathematicalModel
from models.sentiment_model import SentimentModel
from models.event_model import EventModel
from portfolio_manager import PortfolioManager
from enhanced_data_pipeline import EnhancedDataPipeline as DataPipeline

class TradingAgent:
    """Enhanced trading agent integrating all models"""
    
    def __init__(self, config: Dict = None):
        self.logger = get_logger(__name__)
        self.config = config or {}
        
        # Initialize utility components
        self.cache_manager = CacheManager()
        self.connection_pool = ConnectionPool()
        self.db_optimizer = DatabaseOptimizer(Config.SQLITE_DATABASE_PATH)
        
        # Initialize models
        self.rl_agent = EnhancedRLAgent()
        self.quantitative_model = QuantitativeModel()
        self.mathematical_model = MathematicalModel()
        self.sentiment_model = SentimentModel()
        self.event_model = EventModel()
        
        # Initialize data pipeline and portfolio manager
        self.data_pipeline = DataPipeline()
        self.portfolio_manager = PortfolioManager()
        
        # Model weights for ensemble
        self.model_weights = {
            'rl_agent': 0.25,
            'quantitative': 0.25,
            'mathematical': 0.20,
            'sentiment': 0.15,
            'event': 0.15
        }
        
        # Trading parameters
        self.min_confidence = getattr(self.config, 'min_confidence', 0.6)
        self.max_position_size = getattr(self.config, 'max_position_size', 0.1)
        self.risk_tolerance = getattr(self.config, 'risk_tolerance', 0.5)
        
        self.logger.info("Enhanced Trading Agent initialized")
    
    async def analyze_ticker(self, ticker: str) -> Dict:
        """Perform comprehensive analysis of a ticker using all models with enhanced integration"""
        
        try:
            self.logger.info(f"Starting comprehensive analysis for {ticker}")
            
            # Get market data
            market_data = await self._get_market_data(ticker)
            
            # Run all models concurrently
            tasks = [
                self.quantitative_model.analyze(ticker, market_data),
                self.mathematical_model.analyze(ticker, market_data),
                self.sentiment_model.analyze(ticker, market_data),
                self.event_model.analyze(ticker, market_data)
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            model_results = {
                'quantitative': results[0] if not isinstance(results[0], Exception) else self._get_default_model_result(),
                'mathematical': results[1] if not isinstance(results[1], Exception) else self._get_default_model_result(),
                'sentiment': results[2] if not isinstance(results[2], Exception) else self._get_default_model_result(),
                'event': results[3] if not isinstance(results[3], Exception) else self._get_default_model_result()
            }
            
            # Run RL agent with ML model outputs as additional features
            rl_result = await self.rl_agent.analyze(ticker, market_data, model_results)
            model_results['rl_agent'] = rl_result if not isinstance(rl_result, Exception) else self._get_default_model_result()
            
            # Generate ensemble recommendation
            ensemble_result = self._generate_ensemble_recommendation(ticker, model_results, market_data)
            
            # Calculate risk metrics
            risk_metrics = self._calculate_risk_metrics(model_results, market_data)
            
            # Generate final recommendation
            final_recommendation = self._generate_final_recommendation(ensemble_result, risk_metrics)
            
            return {
                'ticker': ticker,
                'analysis_timestamp': datetime.now().isoformat(),
                'model_results': model_results,
                'ensemble_result': ensemble_result,
                'risk_metrics': risk_metrics,
                'final_recommendation': final_recommendation,
                'market_data_summary': self._summarize_market_data(market_data)
            }
            
        except Exception as e:
            self.logger.error(f"Error in comprehensive analysis for {ticker}: {str(e)}")
            return self._get_default_analysis(ticker)
    
    async def get_portfolio_recommendations(self) -> Dict:
        """Get portfolio-level recommendations"""
        
        try:
            # Get current portfolio
            portfolio = await self.portfolio_manager.get_portfolio()
            
            # Analyze each position
            position_analyses = {}
            for position in portfolio.get('positions', []):
                ticker = position.get('ticker')
                if ticker:
                    analysis = await self.analyze_ticker(ticker)
                    position_analyses[ticker] = analysis
            
            # Generate portfolio recommendations
            portfolio_recommendations = self._generate_portfolio_recommendations(
                portfolio, position_analyses
            )
            
            return {
                'portfolio': portfolio,
                'position_analyses': position_analyses,
                'portfolio_recommendations': portfolio_recommendations,
                'analysis_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error in portfolio analysis: {str(e)}")
            return {'error': str(e)}
    
    async def get_trade_recommendation(self, ticker: str, action: str, quantity: float, order_type: str = 'market') -> Dict:
        """Get trade recommendation with analysis (for research purposes only)"""
        
        try:
            # Validate trade parameters
            if not self._validate_trade_parameters(ticker, action, quantity, order_type):
                return {'error': 'Invalid trade parameters'}
            
            # Get current analysis
            analysis = await self.analyze_ticker(ticker)
            
            # Check if trade aligns with recommendations
            recommendation = analysis.get('final_recommendation', {})
            trade_alignment = self._validate_trade_against_recommendation(action, recommendation)
            
            # Get portfolio context
            portfolio = await self.portfolio_manager.get_portfolio()
            
            return {
                'recommendation': recommendation,
                'trade_alignment': trade_alignment,
                'analysis': analysis,
                'portfolio_context': portfolio,
                'suggested_action': recommendation.get('action', 'hold'),
                'confidence': recommendation.get('confidence', 0.0),
                'risk_assessment': recommendation.get('risk_level', 'unknown'),
                'timestamp': datetime.now().isoformat(),
                'note': 'This is for analysis purposes only - not an actual trade execution'
            }
            
        except Exception as e:
            self.logger.error(f"Error getting trade recommendation: {str(e)}")
            return {'error': str(e)}
    
    async def _get_market_data(self, ticker: str) -> Dict:
        """Get comprehensive market data for analysis"""
        
        try:
            # Get data from data pipeline
            market_data = await self.data_pipeline.get_market_data(ticker)
            
            # Add current portfolio context
            portfolio = await self.portfolio_manager.get_portfolio()
            market_data['portfolio_context'] = {
                'current_position': self._get_position_size(ticker, portfolio),
                'portfolio_value': portfolio.get('total_value', 0),
                'available_cash': portfolio.get('cash', 0)
            }
            
            return market_data
            
        except Exception as e:
            self.logger.warning(f"Error getting market data for {ticker}: {str(e)}")
            return {}
    
    def _generate_ensemble_recommendation(self, ticker: str, model_results: Dict, market_data: Dict) -> Dict:
        """Generate ensemble recommendation from all models"""
        
        # Extract recommendations from each model
        recommendations = {}
        
        # RL Agent recommendation
        rl_result = model_results.get('rl_agent', {})
        if 'recommendation' in rl_result:
            recommendations['rl_agent'] = self._parse_recommendation(rl_result['recommendation'])
        
        # Quantitative recommendation
        quant_result = model_results.get('quantitative', {})
        if 'recommendation' in quant_result:
            recommendations['quantitative'] = self._parse_recommendation(quant_result['recommendation'])
        
        # Mathematical recommendation
        math_result = model_results.get('mathematical', {})
        if 'recommendations' in math_result:
            recommendations['mathematical'] = self._parse_recommendation(math_result['recommendations'].get('action', 'hold'))
        
        # Sentiment recommendation
        sent_result = model_results.get('sentiment', {})
        if 'recommendations' in sent_result:
            recommendations['sentiment'] = self._parse_recommendation(sent_result['recommendations'].get('action', 'hold'))
        
        # Event recommendation
        event_result = model_results.get('event', {})
        if 'recommendations' in event_result:
            recommendations['event'] = self._parse_recommendation(event_result['recommendations'].get('action', 'hold'))
        
        # Calculate weighted ensemble
        ensemble_score = self._calculate_ensemble_score(recommendations)
        
        # Determine ensemble action
        if ensemble_score > 0.2:
            ensemble_action = 'buy'
        elif ensemble_score < -0.2:
            ensemble_action = 'sell'
        else:
            ensemble_action = 'hold'
        
        # Calculate ensemble confidence
        ensemble_confidence = self._calculate_ensemble_confidence(model_results)
        
        return {
            'action': ensemble_action,
            'score': ensemble_score,
            'confidence': ensemble_confidence,
            'model_recommendations': recommendations,
            'weights_used': self.model_weights
        }
    
    def _calculate_risk_metrics(self, model_results: Dict, market_data: Dict) -> Dict:
        """Calculate comprehensive risk metrics"""
        
        risk_metrics = {}
        
        # Extract risk metrics from each model
        if 'quantitative' in model_results:
            quant_risk = model_results['quantitative'].get('statistical_metrics', {})
            risk_metrics['volatility'] = quant_risk.get('volatility', 0.2)
            risk_metrics['var_95'] = quant_risk.get('var_95', -0.02)
            risk_metrics['max_drawdown'] = quant_risk.get('max_drawdown', -0.1)
        
        if 'mathematical' in model_results:
            math_risk = model_results['mathematical'].get('risk_metrics', {})
            risk_metrics['overall_risk_score'] = math_risk.get('overall_risk_score', 0.5)
        
        if 'event' in model_results:
            event_risk = model_results['event'].get('event_risk', {})
            risk_metrics['event_risk'] = event_risk.get('event_risk', 'low')
        
        # Calculate portfolio risk
        portfolio_context = market_data.get('portfolio_context', {})
        current_position = portfolio_context.get('current_position', 0)
        portfolio_value = portfolio_context.get('portfolio_value', 100000)
        
        risk_metrics['position_risk'] = abs(current_position) / portfolio_value if portfolio_value > 0 else 0
        risk_metrics['concentration_risk'] = min(1.0, abs(current_position) / (portfolio_value * 0.1))  # 10% max per position
        
        # Overall risk score
        risk_factors = [
            risk_metrics.get('volatility', 0.2),
            abs(risk_metrics.get('var_95', -0.02)),
            abs(risk_metrics.get('max_drawdown', -0.1)),
            risk_metrics.get('overall_risk_score', 0.5),
            risk_metrics.get('position_risk', 0),
            risk_metrics.get('concentration_risk', 0)
        ]
        
        risk_metrics['overall_risk_score'] = np.mean(risk_factors)
        
        # Risk level classification
        if risk_metrics['overall_risk_score'] > 0.7:
            risk_metrics['risk_level'] = 'high'
        elif risk_metrics['overall_risk_score'] > 0.4:
            risk_metrics['risk_level'] = 'moderate'
        else:
            risk_metrics['risk_level'] = 'low'
        
        return risk_metrics
    
    def _generate_final_recommendation(self, ensemble_result: Dict, risk_metrics: Dict) -> Dict:
        """Generate final trading recommendation"""
        
        action = ensemble_result.get('action', 'hold')
        confidence = ensemble_result.get('confidence', 0.0)
        risk_level = risk_metrics.get('risk_level', 'moderate')
        
        # Adjust recommendation based on risk
        if risk_level == 'high' and confidence < 0.8:
            action = 'hold'
            confidence *= 0.8
        
        # Calculate position size
        position_size = self._calculate_position_size(action, confidence, risk_metrics)
        
        # Generate explanation
        explanation = self._generate_recommendation_explanation(ensemble_result, risk_metrics)
        
        return {
            'action': action,
            'confidence': confidence,
            'position_size': position_size,
            'risk_level': risk_level,
            'explanation': explanation,
            'timestamp': datetime.now().isoformat()
        }
    
    def _generate_portfolio_recommendations(self, portfolio: Dict, position_analyses: Dict) -> Dict:
        """Generate portfolio-level recommendations"""
        
        recommendations = []
        
        # Analyze each position
        for ticker, analysis in position_analyses.items():
            final_rec = analysis.get('final_recommendation', {})
            action = final_rec.get('action', 'hold')
            confidence = final_rec.get('confidence', 0.0)
            
            if confidence > self.min_confidence:
                recommendations.append({
                    'ticker': ticker,
                    'action': action,
                    'confidence': confidence,
                    'position_size': final_rec.get('position_size', 0.0),
                    'explanation': final_rec.get('explanation', '')
                })
        
        # Sort by confidence
        recommendations.sort(key=lambda x: x['confidence'], reverse=True)
        
        # Calculate portfolio adjustments
        portfolio_adjustments = self._calculate_portfolio_adjustments(portfolio, recommendations)
        
        return {
            'position_recommendations': recommendations,
            'portfolio_adjustments': portfolio_adjustments,
            'total_recommendations': len(recommendations)
        }
    
    def _parse_recommendation(self, recommendation: str) -> str:
        """Parse recommendation string to action"""
        
        if isinstance(recommendation, str):
            recommendation_lower = recommendation.lower()
            if 'buy' in recommendation_lower:
                return 'buy'
            elif 'sell' in recommendation_lower:
                return 'sell'
            else:
                return 'hold'
        else:
            return 'hold'
    
    def _calculate_ensemble_score(self, recommendations: Dict) -> float:
        """Calculate weighted ensemble score"""
        
        score = 0.0
        total_weight = 0.0
        
        for model, action in recommendations.items():
            weight = self.model_weights.get(model, 0.0)
            
            if action == 'buy':
                score += weight
            elif action == 'sell':
                score -= weight
            
            total_weight += weight
        
        if total_weight > 0:
            return score / total_weight
        else:
            return 0.0
    
    def _calculate_ensemble_confidence(self, model_results: Dict) -> float:
        """Calculate ensemble confidence"""
        
        confidences = []
        
        # Extract confidence scores from each model
        if 'rl_agent' in model_results:
            confidences.append(model_results['rl_agent'].get('confidence_score', 0.5))
        
        if 'quantitative' in model_results:
            confidences.append(model_results['quantitative'].get('confidence_score', 0.5))
        
        if 'mathematical' in model_results:
            math_rec = model_results['mathematical'].get('recommendations', {})
            confidences.append(math_rec.get('confidence', 0.5))
        
        if 'sentiment' in model_results:
            sent_rec = model_results['sentiment'].get('recommendations', {})
            confidences.append(sent_rec.get('confidence', 0.5))
        
        if 'event' in model_results:
            event_rec = model_results['event'].get('recommendations', {})
            confidences.append(event_rec.get('confidence', 0.5))
        
        if confidences:
            return np.mean(confidences)
        else:
            return 0.5
    
    def _calculate_position_size(self, action: str, confidence: float, risk_metrics: Dict) -> float:
        """Calculate recommended position size"""
        
        if action == 'hold':
            return 0.0
        
        # Base position size based on confidence
        base_size = confidence * self.max_position_size
        
        # Adjust for risk
        risk_score = risk_metrics.get('overall_risk_score', 0.5)
        risk_adjustment = 1 - risk_score
        
        # Adjust for current position
        current_position = risk_metrics.get('position_risk', 0)
        if current_position > 0.05:  # Already have significant position
            base_size *= 0.5
        
        final_size = base_size * risk_adjustment
        
        # Ensure within limits
        return max(0.0, min(final_size, self.max_position_size))
    
    def _generate_recommendation_explanation(self, ensemble_result: Dict, risk_metrics: Dict) -> str:
        """Generate human-readable explanation of recommendation"""
        
        action = ensemble_result.get('action', 'hold')
        confidence = ensemble_result.get('confidence', 0.0)
        risk_level = risk_metrics.get('risk_level', 'moderate')
        
        explanation_parts = []
        
        # Action explanation
        if action == 'buy':
            explanation_parts.append("BUY recommendation")
        elif action == 'sell':
            explanation_parts.append("SELL recommendation")
        else:
            explanation_parts.append("HOLD recommendation")
        
        # Confidence explanation
        if confidence > 0.8:
            explanation_parts.append("high confidence")
        elif confidence > 0.6:
            explanation_parts.append("moderate confidence")
        else:
            explanation_parts.append("low confidence")
        
        # Risk explanation
        explanation_parts.append(f"{risk_level} risk level")
        
        # Model agreement
        model_recs = ensemble_result.get('model_recommendations', {})
        buy_count = sum(1 for rec in model_recs.values() if rec == 'buy')
        sell_count = sum(1 for rec in model_recs.values() if rec == 'sell')
        
        if buy_count > sell_count:
            explanation_parts.append("majority of models bullish")
        elif sell_count > buy_count:
            explanation_parts.append("majority of models bearish")
        else:
            explanation_parts.append("mixed model signals")
        
        return f"{' '.join(explanation_parts)}"
    
    def _calculate_portfolio_adjustments(self, portfolio: Dict, recommendations: List[Dict]) -> Dict:
        """Calculate portfolio-level adjustments"""
        
        adjustments = {
            'total_buy_value': 0.0,
            'total_sell_value': 0.0,
            'net_adjustment': 0.0,
            'risk_adjustments': []
        }
        
        portfolio_value = portfolio.get('total_value', 100000)
        
        for rec in recommendations:
            action = rec['action']
            position_size = rec['position_size']
            ticker = rec['ticker']
            
            adjustment_value = position_size * portfolio_value
            
            if action == 'buy':
                adjustments['total_buy_value'] += adjustment_value
            elif action == 'sell':
                adjustments['total_sell_value'] += adjustment_value
            
            adjustments['risk_adjustments'].append({
                'ticker': ticker,
                'action': action,
                'value': adjustment_value,
                'confidence': rec['confidence']
            })
        
        adjustments['net_adjustment'] = adjustments['total_buy_value'] - adjustments['total_sell_value']
        
        return adjustments
    
    def _get_position_size(self, ticker: str, portfolio: Dict) -> float:
        """Get current position size for a ticker"""
        
        positions = portfolio.get('positions', [])
        for position in positions:
            if position.get('ticker') == ticker:
                return position.get('quantity', 0) * position.get('current_price', 0)
        
        return 0.0
    
    def _validate_trade_parameters(self, ticker: str, action: str, quantity: float, order_type: str) -> bool:
        """Validate trade parameters"""
        
        if not ticker or not action or quantity <= 0:
            return False
        
        if action not in ['buy', 'sell']:
            return False
        
        if order_type not in ['market', 'limit']:
            return False
        
        return True
    
    def _validate_trade_against_recommendation(self, action: str, recommendation: Dict) -> bool:
        """Validate if trade aligns with current recommendation"""
        
        rec_action = recommendation.get('action', 'hold')
        confidence = recommendation.get('confidence', 0.0)
        
        # Allow trades if confidence is high enough
        if confidence < self.min_confidence:
            return False
        
        # Allow opposite actions only with very high confidence
        if action != rec_action and confidence < 0.9:
            return False
        
        return True
    
    def _summarize_market_data(self, market_data: Dict) -> Dict:
        """Summarize market data for analysis"""
        
        summary = {}
        
        if 'current_price' in market_data:
            summary['current_price'] = market_data['current_price']
        
        if 'historical_data' in market_data and not market_data['historical_data'].empty:
            hist_data = market_data['historical_data']
            summary['price_change_1d'] = hist_data['Close'].pct_change().iloc[-1] if len(hist_data) > 1 else 0
            summary['volume'] = hist_data['Volume'].iloc[-1] if 'Volume' in hist_data.columns else 0
        
        return summary
    
    def _get_default_model_result(self) -> Dict:
        """Get default result when model fails"""
        return {
            'recommendation': 'HOLD - model unavailable',
            'confidence_score': 0.0
        }
    
    def _get_default_analysis(self, ticker: str) -> Dict:
        """Get default analysis when comprehensive analysis fails"""
        return {
            'ticker': ticker,
            'analysis_timestamp': datetime.now().isoformat(),
            'model_results': {},
            'ensemble_result': {'action': 'hold', 'confidence': 0.0},
            'risk_metrics': {'risk_level': 'unknown'},
            'final_recommendation': {
                'action': 'hold',
                'confidence': 0.0,
                'explanation': 'Analysis unavailable'
            },
            'market_data_summary': {}
        }

    async def __aenter__(self):
        """Async context manager entry"""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit - ensure proper cleanup"""
        await self.close()

    async def close(self):
        """Close all resources properly"""
        try:
            # Close data pipeline
            if hasattr(self, 'data_pipeline') and hasattr(self.data_pipeline, 'close'):
                await self.data_pipeline.close()
            
            # Close portfolio manager
            if hasattr(self, 'portfolio_manager') and hasattr(self.portfolio_manager, 'close'):
                await self.portfolio_manager.close()
            
            self.logger.info("Trading agent resources closed properly")
        except Exception as e:
            self.logger.error(f"Error closing trading agent resources: {str(e)}")
