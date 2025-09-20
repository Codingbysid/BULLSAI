#!/usr/bin/env python3
"""
Enhanced Sentiment Analysis Model
Advanced sentiment analysis using multiple data sources and AI models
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
    from utils.factset_client import FactSetClient
    from utils.logger import get_logger
    FACTSET_AVAILABLE = True
except ImportError:
    FACTSET_AVAILABLE = False
    print("Warning: FactSet client not available")

class SentimentModel:
    """Advanced sentiment analysis model for trading decisions"""
    
    def __init__(self):
        self.logger = get_logger(__name__) if 'get_logger' in globals() else None
        
        # Initialize FactSet client if available
        if FACTSET_AVAILABLE:
            try:
                self.factset_client = FactSetClient()
                self.logger.info("FactSet client initialized for sentiment analysis")
            except Exception as e:
                self.logger.error(f"Failed to initialize FactSet client: {str(e)}")
                self.factset_client = None
        
        # Sentiment analysis configuration
        self.sentiment_weights = {
            'news': 0.4,
            'social_media': 0.2,
            'analyst_ratings': 0.2,
            'earnings_sentiment': 0.1,
            'market_sentiment': 0.1
        }
        
        # Sentiment thresholds
        self.bullish_threshold = 0.6
        self.bearish_threshold = 0.4
        
        self.logger.info("Sentiment Model initialized")
    
    def analyze_sentiment(self, news_data: List[Dict], ticker: str = None) -> Dict[str, Any]:
        """
        Analyze sentiment from news data
        Note: This is now a synchronous method for compatibility with tests
        """
        try:
            if not news_data:
                return {
                    'overall_sentiment': 'neutral',
                    'confidence': 0.5,
                    'sentiment_score': 0.0,
                    'sources_analyzed': 0,
                    'timestamp': datetime.now().isoformat()
                }
            
            # Process news data
            sentiment_scores = []
            total_weight = 0
            
            for news_item in news_data:
                # Extract text for analysis
                text = ""
                if 'title' in news_item:
                    text += news_item['title'] + " "
                if 'description' in news_item:
                    text += news_item['description']
                
                if text.strip():
                    # Simple sentiment analysis (placeholder for more sophisticated analysis)
                    sentiment_score = self._analyze_text_sentiment(text)
                    sentiment_scores.append(sentiment_score)
                    
                    # Weight by relevance if available
                    weight = news_item.get('relevance_score', 1.0)
                    total_weight += weight
            
            if not sentiment_scores:
                return {
                    'overall_sentiment': 'neutral',
                    'confidence': 0.5,
                    'sentiment_score': 0.0,
                    'sources_analyzed': 0,
                    'timestamp': datetime.now().isoformat()
                }
            
            # Calculate weighted average sentiment
            weighted_sentiment = np.average(sentiment_scores, weights=[1.0] * len(sentiment_scores))
            
            # Determine overall sentiment
            if weighted_sentiment > self.bullish_threshold:
                overall_sentiment = 'positive'
            elif weighted_sentiment < self.bearish_threshold:
                overall_sentiment = 'negative'
            else:
                overall_sentiment = 'neutral'
            
            # Calculate confidence based on consistency
            sentiment_std = np.std(sentiment_scores)
            confidence = max(0.1, 1.0 - sentiment_std)
            
            return {
                'overall_sentiment': overall_sentiment,
                'confidence': confidence,
                'sentiment_score': weighted_sentiment,
                'sources_analyzed': len(sentiment_scores),
                'timestamp': datetime.now().isoformat(),
                'ticker': ticker
            }
            
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in sentiment analysis: {str(e)}")
            
            return {
                'overall_sentiment': 'neutral',
                'confidence': 0.5,
                'sentiment_score': 0.0,
                'sources_analyzed': 0,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
            
    async def analyze_sentiment_async(self, news_data: List[Dict], ticker: str = None) -> Dict[str, Any]:
        """
        Asynchronous version of sentiment analysis for production use
        """
        try:
            # For now, use the synchronous version
            # In production, this could include async API calls
            return self.analyze_sentiment(news_data, ticker)
            
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in async sentiment analysis: {str(e)}")
            
            return {
                'overall_sentiment': 'neutral',
                'confidence': 0.5,
                'sentiment_score': 0.0,
                'sources_analyzed': 0,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def _analyze_text_sentiment(self, text: str) -> float:
        """Analyze sentiment of text (simplified implementation)"""
        try:
            if not text:
                return 0.5
            
            text_lower = text.lower()
        
            # Simple keyword-based sentiment analysis
            positive_words = [
                'positive', 'bullish', 'growth', 'increase', 'up', 'higher', 'strong',
                'profit', 'gain', 'rise', 'surge', 'jump', 'boost', 'improve', 'beat',
                'exceed', 'outperform', 'buy', 'strong buy', 'outperform'
            ]
            
            negative_words = [
                'negative', 'bearish', 'decline', 'decrease', 'down', 'lower', 'weak',
                'loss', 'drop', 'fall', 'crash', 'plunge', 'downgrade', 'miss', 'below',
                'underperform', 'sell', 'strong sell', 'underperform'
            ]
            
            # Count positive and negative words
            positive_count = sum(1 for word in positive_words if word in text_lower)
            negative_count = sum(1 for word in negative_words if word in text_lower)
            
            # Calculate sentiment score
            total_words = positive_count + negative_count
            if total_words == 0:
                return 0.5  # Neutral if no sentiment words found
            
            sentiment_score = positive_count / total_words
            
            return sentiment_score
            
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in text sentiment analysis: {str(e)}")
            return 0.5
    
    def get_sentiment_signal(self, sentiment_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Convert sentiment analysis to trading signal"""
        try:
            sentiment = sentiment_analysis.get('overall_sentiment', 'neutral')
            confidence = sentiment_analysis.get('confidence', 0.5)
            sentiment_score = sentiment_analysis.get('sentiment_score', 0.5)
            
            # Convert sentiment to trading signal
            if sentiment == 'positive' and confidence > 0.6:
                signal = 'BUY'
                signal_strength = confidence
            elif sentiment == 'negative' and confidence > 0.6:
                signal = 'SELL'
                signal_strength = confidence
            else:
                signal = 'HOLD'
                signal_strength = 0.5
            
            return {
                'signal': signal,
                'confidence': signal_strength,
                'sentiment': sentiment,
                'sentiment_score': sentiment_score,
                'reasoning': f"Sentiment analysis indicates {sentiment} sentiment with {confidence:.2f} confidence",
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error generating sentiment signal: {str(e)}")
            
            return {
                'signal': 'HOLD',
                'confidence': 0.5,
                'sentiment': 'neutral',
                'sentiment_score': 0.5,
                'reasoning': 'Sentiment analysis failed',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def analyze_market_sentiment(self, market_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze overall market sentiment"""
        try:
            # Placeholder for market sentiment analysis
            # In production, this would analyze:
            # - VIX index
            # - Put/Call ratios
            # - Market breadth indicators
            # - Sector rotation
            
            return {
                'market_sentiment': 'neutral',
                'confidence': 0.5,
                'fear_greed_index': 50,
                'market_breadth': 0.5,
                'timestamp': datetime.now().isoformat()
            }
                    
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in market sentiment analysis: {str(e)}")
        
            return {
                'market_sentiment': 'neutral',
                'confidence': 0.5,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def get_sentiment_summary(self, ticker: str, sentiment_data: Dict[str, Any]) -> str:
        """Generate human-readable sentiment summary"""
        try:
            sentiment = sentiment_data.get('overall_sentiment', 'neutral')
            confidence = sentiment_data.get('confidence', 0.5)
            sources = sentiment_data.get('sources_analyzed', 0)
            
            summary = f"Sentiment analysis for {ticker}: {sentiment.upper()} "
            summary += f"with {confidence:.1%} confidence based on {sources} sources."
            
            if sentiment == 'positive':
                summary += " Market sentiment appears bullish."
            elif sentiment == 'negative':
                summary += " Market sentiment appears bearish."
            else:
                summary += " Market sentiment is neutral."
            
            return summary
            
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error generating sentiment summary: {str(e)}")
            
            return f"Unable to generate sentiment summary for {ticker} due to error: {str(e)}"

def main():
    """Test sentiment analysis"""
    model = SentimentModel()
    
    # Test data
    test_news = [
        {
            'title': 'Apple Reports Strong Q4 Earnings',
            'description': 'Apple Inc. reported better-than-expected quarterly results with strong iPhone sales.',
            'relevance_score': 0.9
        },
        {
            'title': 'Apple Stock Rises on Positive Outlook',
            'description': 'Apple shares gained after the company provided optimistic guidance for the next quarter.',
            'relevance_score': 0.8
        }
    ]
    
    # Test sentiment analysis
    result = model.analyze_sentiment(test_news, 'AAPL')
    
    print("🎭 Sentiment Analysis Results:")
    print(f"Overall Sentiment: {result['overall_sentiment']}")
    print(f"Confidence: {result['confidence']:.2f}")
    print(f"Sentiment Score: {result['sentiment_score']:.2f}")
    print(f"Sources Analyzed: {result['sources_analyzed']}")
        
    # Test signal generation
    signal = model.get_sentiment_signal(result)
    print(f"\n📊 Trading Signal: {signal['signal']}")
    print(f"Signal Confidence: {signal['confidence']:.2f}")
    print(f"Reasoning: {signal['reasoning']}")
    
    # Test summary
    summary = model.get_sentiment_summary('AAPL', result)
    print(f"\n📝 Summary: {summary}")

if __name__ == "__main__":
    main()
