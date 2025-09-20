#!/usr/bin/env python3
"""
Portfolio Recommendation API - Phase 2 Integration
Connects the Enhanced Trading System with the website frontend
"""

import asyncio
import sys
import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from typing import Dict, List, Optional
import json
from datetime import datetime

# Add Python_RL to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'Python_RL'))

try:
    from enhanced_trading_system import EnhancedTradingSystem, TradingRecommendation
    from models.decision_model import DecisionModel
    from utils.logger import get_logger
except ImportError as e:
    print(f"Warning: Could not import from Python_RL: {e}")
    print("Using mock implementations for demo")

app = Flask(__name__)
CORS(app, origins=["http://localhost:3000"])  # Frontend URL

# Initialize trading system
trading_system = None
logger = None

def init_trading_system():
    """Initialize the trading system"""
    global trading_system, logger
    
    try:
        logger = get_logger(__name__)
        trading_system = EnhancedTradingSystem()
        logger.info("Enhanced Trading System initialized for API")
        return True
    except Exception as e:
        print(f"Error initializing trading system: {e}")
        return False

# Initialize on startup
init_trading_system()

@app.route('/api/portfolio/recommendation', methods=['POST'])
def get_portfolio_recommendation():
    """Get trading recommendation for a stock"""
    
    try:
        data = request.get_json()
        ticker = data.get('ticker', '').upper()
        user_profile = data.get('user_profile', {})
        
        if not ticker:
            return jsonify({'error': 'Ticker symbol is required'}), 400
        
        # Validate ticker
        supported_tickers = ['AAPL', 'MSFT', 'TSLA', 'GOOGL', 'AMZN', 'META', 'NVDA', 'VOO']
        if ticker not in supported_tickers:
            return jsonify({
                'error': f'Ticker {ticker} not supported',
                'supported_tickers': supported_tickers
            }), 400
        
        if not trading_system:
            return jsonify({'error': 'Trading system not initialized'}), 500
        
        # Generate recommendation
        async def get_rec():
            return await trading_system.generate_recommendation(ticker, user_profile)
        
        recommendation = asyncio.run(get_rec())
        
        # Convert to JSON-serializable format
        result = {
            'ticker': recommendation.ticker,
            'action': recommendation.action,
            'confidence': float(recommendation.confidence),
            'target_price': float(recommendation.target_price),
            'stop_loss': float(recommendation.stop_loss),
            'position_size': float(recommendation.position_size),
            'reasoning': recommendation.reasoning,
            'risk_level': recommendation.risk_level,
            'time_horizon': recommendation.time_horizon,
            'models_agreement': float(recommendation.models_agreement),
            'news_sentiment': float(recommendation.news_sentiment),
            'technical_score': float(recommendation.technical_score),
            'fundamental_score': float(recommendation.fundamental_score),
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in get_portfolio_recommendation: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/portfolio/batch-recommendations', methods=['POST'])
def get_batch_recommendations():
    """Get recommendations for multiple stocks"""
    
    try:
        data = request.get_json()
        tickers = data.get('tickers', [])
        user_profile = data.get('user_profile', {})
        
        if not tickers:
            return jsonify({'error': 'Tickers list is required'}), 400
        
        if len(tickers) > 10:
            return jsonify({'error': 'Maximum 10 tickers allowed'}), 400
        
        if not trading_system:
            return jsonify({'error': 'Trading system not initialized'}), 500
        
        # Generate recommendations for each ticker
        recommendations = {}
        
        for ticker in tickers:
            ticker = ticker.upper()
            try:
                async def get_rec():
                    return await trading_system.generate_recommendation(ticker, user_profile)
                
                recommendation = asyncio.run(get_rec())
                
                recommendations[ticker] = {
                    'ticker': recommendation.ticker,
                    'action': recommendation.action,
                    'confidence': float(recommendation.confidence),
                    'target_price': float(recommendation.target_price),
                    'stop_loss': float(recommendation.stop_loss),
                    'position_size': float(recommendation.position_size),
                    'reasoning': recommendation.reasoning,
                    'risk_level': recommendation.risk_level,
                    'news_sentiment': float(recommendation.news_sentiment),
                    'models_agreement': float(recommendation.models_agreement)
                }
                
            except Exception as e:
                recommendations[ticker] = {
                    'error': str(e),
                    'ticker': ticker
                }
        
        result = {
            'recommendations': recommendations,
            'timestamp': datetime.now().isoformat(),
            'total_processed': len(tickers)
        }
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in get_batch_recommendations: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/portfolio/analysis', methods=['POST'])
def analyze_portfolio():
    """Analyze an entire portfolio"""
    
    try:
        data = request.get_json()
        portfolio = data.get('portfolio', {})
        user_profile = data.get('user_profile', {})
        
        if not portfolio:
            return jsonify({'error': 'Portfolio data is required'}), 400
        
        # Extract tickers from portfolio
        tickers = list(portfolio.keys())
        
        if not tickers:
            return jsonify({'error': 'No stocks found in portfolio'}), 400
        
        if not trading_system:
            return jsonify({'error': 'Trading system not initialized'}), 500
        
        # Get recommendations for all stocks
        portfolio_analysis = {}
        total_value = 0
        risk_scores = []
        
        for ticker, position in portfolio.items():
            ticker = ticker.upper()
            shares = position.get('shares', 0)
            current_price = position.get('current_price', 0)
            position_value = shares * current_price
            total_value += position_value
            
            try:
                async def get_rec():
                    return await trading_system.generate_recommendation(ticker, user_profile)
                
                recommendation = asyncio.run(get_rec())
                
                # Calculate position analysis
                risk_multiplier = {'LOW': 1, 'MEDIUM': 2, 'MEDIUM-HIGH': 3, 'HIGH': 4}
                risk_score = risk_multiplier.get(recommendation.risk_level, 2)
                risk_scores.append(risk_score * (position_value / max(total_value, 1)))
                
                portfolio_analysis[ticker] = {
                    'recommendation': recommendation.action,
                    'confidence': float(recommendation.confidence),
                    'risk_level': recommendation.risk_level,
                    'position_size_current': shares,
                    'position_value': position_value,
                    'target_price': float(recommendation.target_price),
                    'stop_loss': float(recommendation.stop_loss),
                    'reasoning': recommendation.reasoning,
                    'news_sentiment': float(recommendation.news_sentiment)
                }
                
            except Exception as e:
                portfolio_analysis[ticker] = {
                    'error': str(e),
                    'position_value': position_value
                }
        
        # Calculate portfolio-level metrics
        avg_risk = sum(risk_scores) / len(risk_scores) if risk_scores else 2
        risk_levels = ['LOW', 'MEDIUM', 'MEDIUM-HIGH', 'HIGH']
        portfolio_risk = risk_levels[min(int(avg_risk) - 1, 3)]
        
        # Count recommendations
        actions = [analysis.get('recommendation', 'HOLD') for analysis in portfolio_analysis.values() if 'recommendation' in analysis]
        action_counts = {action: actions.count(action) for action in ['STRONG_BUY', 'BUY', 'HOLD', 'SELL', 'STRONG_SELL']}
        
        result = {
            'portfolio_analysis': portfolio_analysis,
            'portfolio_summary': {
                'total_value': total_value,
                'risk_level': portfolio_risk,
                'total_positions': len(tickers),
                'action_breakdown': action_counts,
                'diversification_score': min(len(tickers) / 10, 1.0)  # Simple diversification metric
            },
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in analyze_portfolio: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/portfolio/optimize', methods=['POST'])
def optimize_portfolio():
    """Suggest portfolio optimizations"""
    
    try:
        data = request.get_json()
        portfolio = data.get('portfolio', {})
        user_profile = data.get('user_profile', {})
        target_risk = user_profile.get('risk_tolerance', 'medium')
        
        if not portfolio:
            return jsonify({'error': 'Portfolio data is required'}), 400
        
        # Get portfolio analysis first
        analysis_response = analyze_portfolio()
        analysis_data = analysis_response.get_json()
        
        if 'error' in analysis_data:
            return jsonify(analysis_data), 500
        
        portfolio_analysis = analysis_data['portfolio_analysis']
        
        # Generate optimization suggestions
        suggestions = []
        
        # Risk management suggestions
        high_risk_positions = [
            ticker for ticker, analysis in portfolio_analysis.items()
            if analysis.get('risk_level') == 'HIGH' and 'error' not in analysis
        ]
        
        if high_risk_positions and target_risk in ['conservative', 'medium']:
            suggestions.append({
                'type': 'risk_reduction',
                'description': f"Consider reducing exposure to high-risk positions: {', '.join(high_risk_positions)}",
                'priority': 'high'
            })
        
        # Action-based suggestions
        strong_buy_positions = [
            ticker for ticker, analysis in portfolio_analysis.items()
            if analysis.get('recommendation') == 'STRONG_BUY' and 'error' not in analysis
        ]
        
        if strong_buy_positions:
            suggestions.append({
                'type': 'opportunity',
                'description': f"Strong buy signals detected for: {', '.join(strong_buy_positions)}. Consider increasing allocation.",
                'priority': 'medium'
            })
        
        sell_positions = [
            ticker for ticker, analysis in portfolio_analysis.items()
            if analysis.get('recommendation') in ['SELL', 'STRONG_SELL'] and 'error' not in analysis
        ]
        
        if sell_positions:
            suggestions.append({
                'type': 'exit_signal',
                'description': f"Exit signals detected for: {', '.join(sell_positions)}. Consider reducing or closing positions.",
                'priority': 'high'
            })
        
        # Diversification suggestions
        total_positions = len(portfolio)
        if total_positions < 5:
            suggestions.append({
                'type': 'diversification',
                'description': f"Portfolio has only {total_positions} positions. Consider adding more stocks for better diversification.",
                'priority': 'medium'
            })
        
        # News sentiment warnings
        negative_sentiment_positions = [
            ticker for ticker, analysis in portfolio_analysis.items()
            if analysis.get('news_sentiment', 0) < -0.2 and 'error' not in analysis
        ]
        
        if negative_sentiment_positions:
            suggestions.append({
                'type': 'sentiment_warning',
                'description': f"Negative news sentiment detected for: {', '.join(negative_sentiment_positions)}. Monitor closely.",
                'priority': 'medium'
            })
        
        result = {
            'optimization_suggestions': suggestions,
            'portfolio_health_score': max(0, min(100, 80 - len(high_risk_positions) * 10 - len(sell_positions) * 15)),
            'diversification_score': min(total_positions / 10 * 100, 100),
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in optimize_portfolio: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/system/status', methods=['GET'])
def system_status():
    """Get system status and capabilities"""
    
    try:
        status = {
            'phase': 'Phase 2 Complete',
            'system_name': 'Enhanced Trading Recommendation System',
            'features': {
                'news_api_integration': True,
                'hybrid_nlp_sentiment': True,
                'enhanced_rl_agent': True,
                'mathematical_models': True,
                'quantitative_models': True,
                'portfolio_analysis': True,
                'real_time_recommendations': True
            },
            'supported_tickers': ['AAPL', 'MSFT', 'TSLA', 'GOOGL', 'AMZN', 'META', 'NVDA', 'VOO'],
            'api_endpoints': [
                '/api/portfolio/recommendation',
                '/api/portfolio/batch-recommendations', 
                '/api/portfolio/analysis',
                '/api/portfolio/optimize',
                '/api/system/status'
            ],
            'trading_system_status': trading_system is not None,
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(status)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Starting Portfolio Recommendation API - Phase 2")
    print("=" * 60)
    print("Available endpoints:")
    print("  POST /api/portfolio/recommendation")
    print("  POST /api/portfolio/batch-recommendations")
    print("  POST /api/portfolio/analysis")
    print("  POST /api/portfolio/optimize")
    print("  GET  /api/system/status")
    print("  GET  /api/health")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5002, debug=True) 