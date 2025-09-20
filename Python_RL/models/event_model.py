"""
Enhanced Event Model
Market event tracking and analysis for US stock trading
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
import asyncio
from dataclasses import dataclass
import warnings
warnings.filterwarnings('ignore')

from utils.logger import get_logger

@dataclass
class MarketEvent:
    """Market event data structure"""
    event_id: str
    event_type: str
    ticker: str
    title: str
    description: str
    impact_score: float
    confidence: float
    timestamp: datetime
    source: str
    category: str
    sentiment: str

@dataclass
class EventImpact:
    """Event impact analysis"""
    price_impact: float
    volume_impact: float
    volatility_impact: float
    sentiment_impact: float
    overall_impact: float
    impact_duration: int
    confidence: float

class EventModel:
    """Enhanced event model for market event analysis"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.event_cache = {}
        self.event_types = {
            'earnings': {'weight': 0.8, 'duration': 3},
            'news': {'weight': 0.6, 'duration': 1},
            'analyst': {'weight': 0.7, 'duration': 2},
            'economic': {'weight': 0.5, 'duration': 1},
            'regulatory': {'weight': 0.9, 'duration': 5},
            'corporate': {'weight': 0.8, 'duration': 3}
        }
        
    async def analyze(self, ticker: str, market_data: Dict) -> Dict:
        """Perform comprehensive event analysis"""
        
        try:
            # Get recent events
            recent_events = await self._get_recent_events(ticker)
            
            # Calculate event impact
            event_impact = self._calculate_event_impact(recent_events, market_data)
            
            # Analyze event patterns
            event_patterns = self._analyze_event_patterns(recent_events)
            
            # Generate event signals
            event_signals = self._generate_event_signals(recent_events, event_impact)
            
            # Calculate event risk
            event_risk = self._calculate_event_risk(recent_events, event_patterns)
            
            # Generate recommendations
            recommendations = self._generate_event_recommendations(event_signals, event_risk)
            
            return {
                'ticker': ticker,
                'recent_events': [event.__dict__ for event in recent_events],
                'event_impact': event_impact.__dict__,
                'event_patterns': event_patterns,
                'event_signals': event_signals,
                'event_risk': event_risk,
                'recommendations': recommendations,
                'analysis_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error in event analysis for {ticker}: {str(e)}")
            return self._get_default_analysis()
    
    async def _get_recent_events(self, ticker: str) -> List[MarketEvent]:
        """Get recent market events for the ticker"""
        
        # Simulate recent events
        events = [
            MarketEvent(
                event_id=f"event_{ticker}_001",
                event_type="earnings",
                ticker=ticker,
                title=f"{ticker} Q3 Earnings Report",
                description=f"{ticker} reported strong Q3 earnings with revenue growth of 15%",
                impact_score=0.7,
                confidence=0.8,
                timestamp=datetime.now() - timedelta(days=2),
                source="Company Press Release",
                category="financial",
                sentiment="positive"
            ),
            MarketEvent(
                event_id=f"event_{ticker}_002",
                event_type="analyst",
                ticker=ticker,
                title=f"Analyst Upgrade for {ticker}",
                description=f"Goldman Sachs upgraded {ticker} from Hold to Buy with target price $150",
                impact_score=0.6,
                confidence=0.9,
                timestamp=datetime.now() - timedelta(days=1),
                source="Goldman Sachs",
                category="analyst",
                sentiment="positive"
            ),
            MarketEvent(
                event_id=f"event_{ticker}_003",
                event_type="news",
                ticker=ticker,
                title=f"{ticker} Product Launch",
                description=f"{ticker} announced new product line with positive market reception",
                impact_score=0.5,
                confidence=0.7,
                timestamp=datetime.now() - timedelta(hours=6),
                source="Market News",
                category="corporate",
                sentiment="positive"
            )
        ]
        
        return events
    
    def _calculate_event_impact(self, events: List[MarketEvent], market_data: Dict) -> EventImpact:
        """Calculate the impact of events on market metrics"""
        
        if not events:
            return EventImpact(
                price_impact=0.0,
                volume_impact=0.0,
                volatility_impact=0.0,
                sentiment_impact=0.0,
                overall_impact=0.0,
                impact_duration=0,
                confidence=0.0
            )
        
        # Calculate weighted impact scores
        total_weight = 0
        weighted_impacts = {
            'price': 0.0,
            'volume': 0.0,
            'volatility': 0.0,
            'sentiment': 0.0
        }
        
        for event in events:
            # Get event type weight
            event_config = self.event_types.get(event.event_type, {'weight': 0.5, 'duration': 1})
            weight = event_config['weight'] * event.confidence
            
            # Calculate sentiment impact
            sentiment_score = 0.5
            if event.sentiment == 'positive':
                sentiment_score = 0.8
            elif event.sentiment == 'negative':
                sentiment_score = 0.2
            
            # Weight the impacts
            weighted_impacts['price'] += event.impact_score * weight
            weighted_impacts['volume'] += event.impact_score * weight * 0.8
            weighted_impacts['volatility'] += event.impact_score * weight * 0.6
            weighted_impacts['sentiment'] += sentiment_score * weight
            
            total_weight += weight
        
        # Normalize impacts
        if total_weight > 0:
            for key in weighted_impacts:
                weighted_impacts[key] /= total_weight
        
        # Calculate overall impact
        overall_impact = np.mean(list(weighted_impacts.values()))
        
        # Calculate impact duration
        impact_duration = self._calculate_impact_duration(events)
        
        # Calculate confidence
        confidence = np.mean([event.confidence for event in events])
        
        return EventImpact(
            price_impact=weighted_impacts['price'],
            volume_impact=weighted_impacts['volume'],
            volatility_impact=weighted_impacts['volatility'],
            sentiment_impact=weighted_impacts['sentiment'],
            overall_impact=overall_impact,
            impact_duration=impact_duration,
            confidence=confidence
        )
    
    def _analyze_event_patterns(self, events: List[MarketEvent]) -> Dict:
        """Analyze patterns in market events"""
        
        if not events:
            return {}
        
        patterns = {}
        
        # Event type distribution
        event_types = [event.event_type for event in events]
        type_counts = {}
        for event_type in event_types:
            type_counts[event_type] = type_counts.get(event_type, 0) + 1
        
        patterns['event_type_distribution'] = type_counts
        
        # Sentiment distribution
        sentiments = [event.sentiment for event in events]
        sentiment_counts = {}
        for sentiment in sentiments:
            sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1
        
        patterns['sentiment_distribution'] = sentiment_counts
        
        # Impact score distribution
        impact_scores = [event.impact_score for event in events]
        patterns['avg_impact_score'] = np.mean(impact_scores)
        patterns['impact_score_std'] = np.std(impact_scores)
        
        # Event frequency
        if len(events) > 1:
            timestamps = [event.timestamp for event in events]
            timestamps.sort()
            time_diffs = [(timestamps[i] - timestamps[i-1]).total_seconds() / 3600 for i in range(1, len(timestamps))]
            patterns['avg_event_interval_hours'] = np.mean(time_diffs)
        else:
            patterns['avg_event_interval_hours'] = 24.0
        
        # Event clustering
        patterns['event_clustering'] = self._detect_event_clustering(events)
        
        return patterns
    
    def _generate_event_signals(self, events: List[MarketEvent], impact: EventImpact) -> Dict:
        """Generate trading signals based on events"""
        
        signals = {}
        
        if not events:
            signals['event_signal'] = 'neutral'
            signals['event_strength'] = 'weak'
            return signals
        
        # Calculate overall event sentiment
        positive_events = sum(1 for event in events if event.sentiment == 'positive')
        negative_events = sum(1 for event in events if event.sentiment == 'negative')
        neutral_events = sum(1 for event in events if event.sentiment == 'neutral')
        
        total_events = len(events)
        
        if positive_events > negative_events and positive_events > neutral_events:
            signals['event_signal'] = 'bullish'
        elif negative_events > positive_events and negative_events > neutral_events:
            signals['event_signal'] = 'bearish'
        else:
            signals['event_signal'] = 'neutral'
        
        # Determine signal strength
        if impact.overall_impact > 0.7:
            signals['event_strength'] = 'strong'
        elif impact.overall_impact > 0.4:
            signals['event_strength'] = 'moderate'
        else:
            signals['event_strength'] = 'weak'
        
        # Event momentum
        recent_events = [event for event in events if (datetime.now() - event.timestamp).days <= 1]
        if recent_events:
            recent_impact = np.mean([event.impact_score for event in recent_events])
            if recent_impact > impact.overall_impact:
                signals['event_momentum'] = 'increasing'
            elif recent_impact < impact.overall_impact:
                signals['event_momentum'] = 'decreasing'
            else:
                signals['event_momentum'] = 'stable'
        else:
            signals['event_momentum'] = 'stable'
        
        # Event volatility
        if impact.volatility_impact > 0.6:
            signals['event_volatility'] = 'high'
        elif impact.volatility_impact > 0.3:
            signals['event_volatility'] = 'moderate'
        else:
            signals['event_volatility'] = 'low'
        
        return signals
    
    def _calculate_event_risk(self, events: List[MarketEvent], patterns: Dict) -> Dict:
        """Calculate event-related risk metrics"""
        
        risk_metrics = {}
        
        if not events:
            risk_metrics['event_risk'] = 'low'
            risk_metrics['risk_score'] = 0.2
            return risk_metrics
        
        # Calculate risk factors
        risk_factors = []
        
        # High impact events
        high_impact_events = [event for event in events if event.impact_score > 0.7]
        risk_factors.append(len(high_impact_events) / len(events))
        
        # Negative sentiment events
        negative_events = [event for event in events if event.sentiment == 'negative']
        risk_factors.append(len(negative_events) / len(events))
        
        # Event clustering risk
        if patterns.get('event_clustering', False):
            risk_factors.append(0.3)
        else:
            risk_factors.append(0.1)
        
        # Volatility impact
        avg_impact = patterns.get('avg_impact_score', 0.5)
        risk_factors.append(avg_impact)
        
        # Calculate overall risk score
        risk_score = np.mean(risk_factors)
        risk_metrics['risk_score'] = risk_score
        
        # Categorize risk level
        if risk_score > 0.7:
            risk_metrics['event_risk'] = 'high'
        elif risk_score > 0.4:
            risk_metrics['event_risk'] = 'moderate'
        else:
            risk_metrics['event_risk'] = 'low'
        
        # Risk breakdown
        risk_metrics['risk_breakdown'] = {
            'high_impact_risk': risk_factors[0],
            'negative_sentiment_risk': risk_factors[1],
            'clustering_risk': risk_factors[2],
            'volatility_risk': risk_factors[3]
        }
        
        return risk_metrics
    
    def _generate_event_recommendations(self, signals: Dict, risk: Dict) -> Dict:
        """Generate trading recommendations based on events"""
        
        # Determine action based on signals and risk
        if signals['event_signal'] == 'bullish' and signals['event_strength'] in ['strong', 'moderate']:
            if risk['event_risk'] == 'low':
                action = 'buy'
                confidence = 0.8
            elif risk['event_risk'] == 'moderate':
                action = 'buy'
                confidence = 0.6
            else:
                action = 'hold'
                confidence = 0.4
        elif signals['event_signal'] == 'bearish' and signals['event_strength'] in ['strong', 'moderate']:
            if risk['event_risk'] == 'low':
                action = 'sell'
                confidence = 0.8
            elif risk['event_risk'] == 'moderate':
                action = 'sell'
                confidence = 0.6
            else:
                action = 'hold'
                confidence = 0.4
        else:
            action = 'hold'
            confidence = 0.5
        
        # Adjust confidence based on event momentum
        if signals.get('event_momentum') == 'increasing':
            confidence *= 1.1
        elif signals.get('event_momentum') == 'decreasing':
            confidence *= 0.9
        
        confidence = min(confidence, 1.0)
        
        # Generate explanation
        explanation_parts = []
        if signals['event_signal'] != 'neutral':
            explanation_parts.append(f"{signals['event_signal']} event signals")
        if signals['event_strength'] != 'weak':
            explanation_parts.append(f"{signals['event_strength']} event strength")
        if risk['event_risk'] != 'low':
            explanation_parts.append(f"{risk['event_risk']} event risk")
        
        explanation = f"Event analysis shows {', '.join(explanation_parts)}" if explanation_parts else "neutral event signals"
        
        return {
            'action': action,
            'confidence': confidence,
            'explanation': explanation,
            'key_factors': {
                'event_signal': signals.get('event_signal', 'neutral'),
                'event_strength': signals.get('event_strength', 'weak'),
                'event_risk': risk.get('event_risk', 'low'),
                'event_momentum': signals.get('event_momentum', 'stable')
            }
        }
    
    def _calculate_impact_duration(self, events: List[MarketEvent]) -> int:
        """Calculate the expected duration of event impact"""
        
        if not events:
            return 0
        
        # Calculate weighted average duration based on event types
        total_weight = 0
        weighted_duration = 0
        
        for event in events:
            event_config = self.event_types.get(event.event_type, {'weight': 0.5, 'duration': 1})
            weight = event_config['weight'] * event.confidence
            duration = event_config['duration']
            
            weighted_duration += duration * weight
            total_weight += weight
        
        if total_weight > 0:
            return int(weighted_duration / total_weight)
        else:
            return 1
    
    def _detect_event_clustering(self, events: List[MarketEvent]) -> bool:
        """Detect if events are clustered in time"""
        
        if len(events) < 2:
            return False
        
        # Sort events by timestamp
        sorted_events = sorted(events, key=lambda x: x.timestamp)
        
        # Check for clustering (multiple events within 24 hours)
        clustering_threshold = timedelta(hours=24)
        clustered_events = 0
        
        for i in range(len(sorted_events) - 1):
            time_diff = sorted_events[i + 1].timestamp - sorted_events[i].timestamp
            if time_diff <= clustering_threshold:
                clustered_events += 1
        
        # Consider clustering if more than 50% of events are close together
        clustering_ratio = clustered_events / (len(sorted_events) - 1)
        return clustering_ratio > 0.5
    
    def _get_default_analysis(self) -> Dict:
        """Return default analysis when data is unavailable"""
        return {
            'recent_events': [],
            'event_impact': {},
            'event_patterns': {},
            'event_signals': {'event_signal': 'neutral', 'event_strength': 'weak'},
            'event_risk': {'event_risk': 'low', 'risk_score': 0.2},
            'recommendations': {'action': 'hold', 'confidence': 0.0},
            'analysis_timestamp': datetime.now().isoformat()
        } 