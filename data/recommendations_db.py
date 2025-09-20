#!/usr/bin/env python3
"""
Recommendations Database
Stores trading recommendations with Accept/Reject functionality and performance tracking
"""

import sqlite3
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
import uuid

from utils.logger import get_logger

@dataclass
class Recommendation:
    """Recommendation data structure"""
    id: str
    ticker: str
    action: str  # 'buy', 'sell', 'hold'
    confidence: float
    price_at_recommendation: float
    quantity: Optional[float] = None
    reasoning: str = ""
    model_outputs: Optional[Dict] = None
    risk_level: str = "medium"
    timestamp: str = ""
    status: str = "pending"  # 'pending', 'accepted', 'rejected', 'completed'
    user_id: str = "default"
    
    def __post_init__(self):
        if self.timestamp == "":
            self.timestamp = datetime.now().isoformat()
        if self.model_outputs is None:
            self.model_outputs = {}

@dataclass
class PerformanceFeedback:
    """Performance feedback data structure"""
    id: str
    recommendation_id: str
    actual_price: float
    profit_loss: float
    profit_loss_percentage: float
    timeframe_days: int
    feedback_notes: str = ""
    timestamp: str = ""
    
    def __post_init__(self):
        if self.timestamp == "":
            self.timestamp = datetime.now().isoformat()

class RecommendationsDB:
    """Database manager for recommendations and performance tracking"""
    
    def __init__(self, db_path: str = "data/recommendations.db"):
        self.db_path = db_path
        self.logger = get_logger(__name__)
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # Initialize database
        self._init_database()
        
    def _init_database(self):
        """Initialize database tables"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create recommendations table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS recommendations (
                        id TEXT PRIMARY KEY,
                        ticker TEXT NOT NULL,
                        action TEXT NOT NULL,
                        confidence REAL NOT NULL,
                        price_at_recommendation REAL NOT NULL,
                        quantity REAL,
                        reasoning TEXT,
                        model_outputs TEXT,
                        risk_level TEXT DEFAULT 'medium',
                        timestamp TEXT NOT NULL,
                        status TEXT DEFAULT 'pending',
                        user_id TEXT DEFAULT 'default'
                    )
                """)
                
                # Create performance_feedback table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS performance_feedback (
                        id TEXT PRIMARY KEY,
                        recommendation_id TEXT NOT NULL,
                        actual_price REAL NOT NULL,
                        profit_loss REAL NOT NULL,
                        profit_loss_percentage REAL NOT NULL,
                        timeframe_days INTEGER NOT NULL,
                        feedback_notes TEXT,
                        timestamp TEXT NOT NULL,
                        FOREIGN KEY (recommendation_id) REFERENCES recommendations (id)
                    )
                """)
                
                # Create indexes for better performance
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_recommendations_ticker ON recommendations(ticker)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_recommendations_status ON recommendations(status)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_recommendations_user ON recommendations(user_id)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_feedback_recommendation ON performance_feedback(recommendation_id)")
                
                conn.commit()
                self.logger.info("Recommendations database initialized successfully")
                
        except Exception as e:
            self.logger.error(f"Error initializing database: {str(e)}")
            raise
    
    def store_recommendation(self, recommendation: Recommendation) -> bool:
        """Store a new recommendation"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    INSERT INTO recommendations 
                    (id, ticker, action, confidence, price_at_recommendation, quantity, 
                     reasoning, model_outputs, risk_level, timestamp, status, user_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    recommendation.id,
                    recommendation.ticker,
                    recommendation.action,
                    recommendation.confidence,
                    recommendation.price_at_recommendation,
                    recommendation.quantity,
                    recommendation.reasoning,
                    json.dumps(recommendation.model_outputs),
                    recommendation.risk_level,
                    recommendation.timestamp,
                    recommendation.status,
                    recommendation.user_id
                ))
                
                conn.commit()
                self.logger.info(f"Stored recommendation {recommendation.id} for {recommendation.ticker}")
                return True
                
        except Exception as e:
            self.logger.error(f"Error storing recommendation: {str(e)}")
            return False
    
    def get_pending_recommendations(self, user_id: str = "default") -> List[Recommendation]:
        """Get all pending recommendations for a user"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT id, ticker, action, confidence, price_at_recommendation, quantity,
                           reasoning, model_outputs, risk_level, timestamp, status, user_id
                    FROM recommendations 
                    WHERE status = 'pending' AND user_id = ?
                    ORDER BY timestamp DESC
                """, (user_id,))
                
                recommendations = []
                for row in cursor.fetchall():
                    recommendation = Recommendation(
                        id=row[0],
                        ticker=row[1],
                        action=row[2],
                        confidence=row[3],
                        price_at_recommendation=row[4],
                        quantity=row[5],
                        reasoning=row[6],
                        model_outputs=json.loads(row[7]) if row[7] else {},
                        risk_level=row[8],
                        timestamp=row[9],
                        status=row[10],
                        user_id=row[11]
                    )
                    recommendations.append(recommendation)
                
                return recommendations
                
        except Exception as e:
            self.logger.error(f"Error getting pending recommendations: {str(e)}")
            return []
    
    def update_recommendation_status(self, recommendation_id: str, status: str) -> bool:
        """Update recommendation status (accept/reject)"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    UPDATE recommendations 
                    SET status = ? 
                    WHERE id = ?
                """, (status, recommendation_id))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    self.logger.info(f"Updated recommendation {recommendation_id} status to {status}")
                    return True
                else:
                    self.logger.warning(f"Recommendation {recommendation_id} not found")
                    return False
                    
        except Exception as e:
            self.logger.error(f"Error updating recommendation status: {str(e)}")
            return False
    
    def store_performance_feedback(self, feedback: PerformanceFeedback) -> bool:
        """Store performance feedback for a completed recommendation"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    INSERT INTO performance_feedback 
                    (id, recommendation_id, actual_price, profit_loss, profit_loss_percentage,
                     timeframe_days, feedback_notes, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    feedback.id,
                    feedback.recommendation_id,
                    feedback.actual_price,
                    feedback.profit_loss,
                    feedback.profit_loss_percentage,
                    feedback.timeframe_days,
                    feedback.feedback_notes,
                    feedback.timestamp
                ))
                
                # Update recommendation status to completed
                cursor.execute("""
                    UPDATE recommendations 
                    SET status = 'completed' 
                    WHERE id = ?
                """, (feedback.recommendation_id,))
                
                conn.commit()
                self.logger.info(f"Stored performance feedback for recommendation {feedback.recommendation_id}")
                return True
                
        except Exception as e:
            self.logger.error(f"Error storing performance feedback: {str(e)}")
            return False
    
    def get_recommendation_history(self, user_id: str = "default", limit: int = 50) -> List[Dict]:
        """Get recommendation history with performance data"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT r.id, r.ticker, r.action, r.confidence, r.price_at_recommendation,
                           r.quantity, r.reasoning, r.risk_level, r.timestamp, r.status,
                           pf.actual_price, pf.profit_loss, pf.profit_loss_percentage, 
                           pf.timeframe_days, pf.feedback_notes
                    FROM recommendations r
                    LEFT JOIN performance_feedback pf ON r.id = pf.recommendation_id
                    WHERE r.user_id = ?
                    ORDER BY r.timestamp DESC
                    LIMIT ?
                """, (user_id, limit))
                
                history = []
                for row in cursor.fetchall():
                    history.append({
                        'id': row[0],
                        'ticker': row[1],
                        'action': row[2],
                        'confidence': row[3],
                        'price_at_recommendation': row[4],
                        'quantity': row[5],
                        'reasoning': row[6],
                        'risk_level': row[7],
                        'timestamp': row[8],
                        'status': row[9],
                        'actual_price': row[10],
                        'profit_loss': row[11],
                        'profit_loss_percentage': row[12],
                        'timeframe_days': row[13],
                        'feedback_notes': row[14]
                    })
                
                return history
                
        except Exception as e:
            self.logger.error(f"Error getting recommendation history: {str(e)}")
            return []
    
    def get_performance_metrics(self, user_id: str = "default") -> Dict:
        """Get performance metrics for RL model training"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get completed recommendations with feedback
                cursor.execute("""
                    SELECT r.action, r.confidence, r.price_at_recommendation,
                           pf.actual_price, pf.profit_loss_percentage, pf.timeframe_days
                    FROM recommendations r
                    JOIN performance_feedback pf ON r.id = pf.recommendation_id
                    WHERE r.user_id = ? AND r.status = 'completed'
                """, (user_id,))
                
                results = cursor.fetchall()
                
                if not results:
                    return {
                        'total_recommendations': 0,
                        'successful_recommendations': 0,
                        'average_profit_loss': 0.0,
                        'success_rate': 0.0,
                        'average_confidence': 0.0,
                        'action_distribution': {},
                        'timeframe_distribution': {}
                    }
                
                # Calculate metrics
                total = len(results)
                successful = sum(1 for r in results if r[4] > 0)  # profit_loss_percentage > 0
                avg_profit_loss = sum(r[4] for r in results) / total
                avg_confidence = sum(r[1] for r in results) / total
                
                # Action distribution
                action_dist = {}
                for r in results:
                    action = r[0]
                    action_dist[action] = action_dist.get(action, 0) + 1
                
                # Timeframe distribution
                timeframe_dist = {}
                for r in results:
                    timeframe = r[5]
                    timeframe_dist[timeframe] = timeframe_dist.get(timeframe, 0) + 1
                
                return {
                    'total_recommendations': total,
                    'successful_recommendations': successful,
                    'average_profit_loss': avg_profit_loss,
                    'success_rate': (successful / total) * 100,
                    'average_confidence': avg_confidence,
                    'action_distribution': action_dist,
                    'timeframe_distribution': timeframe_dist
                }
                
        except Exception as e:
            self.logger.error(f"Error getting performance metrics: {str(e)}")
            return {}
    
    def get_training_data(self, user_id: str = "default") -> List[Dict]:
        """Get training data for RL model improvement"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get recommendations with performance data
                cursor.execute("""
                    SELECT r.id, r.ticker, r.action, r.confidence, r.price_at_recommendation,
                           r.reasoning, r.model_outputs, r.risk_level, r.timestamp, r.status,
                           f.actual_price, f.profit_loss, f.profit_loss_percentage
                    FROM recommendations r
                    LEFT JOIN performance_feedback f ON r.id = f.recommendation_id
                    WHERE r.user_id = ? AND r.status IN ('accepted', 'rejected', 'completed')
                    ORDER BY r.timestamp DESC
                """, (user_id,))
                
                training_data = []
                for row in cursor.fetchall():
                    data = {
                        'recommendation_id': row[0],
                        'ticker': row[1],
                        'action': row[2],
                        'confidence': row[3],
                        'price_at_recommendation': row[4],
                        'reasoning': row[5],
                        'model_outputs': json.loads(row[6]) if row[6] else {},
                        'risk_level': row[7],
                        'timestamp': row[8],
                        'status': row[9],
                        'actual_price': row[10],
                        'profit_loss': row[11],
                        'profit_loss_percentage': row[12]
                    }
                    training_data.append(data)
                
                return training_data
                
        except Exception as e:
            self.logger.error(f"Error getting training data: {str(e)}")
            return []

    def record_user_trade(self, trade_record: Dict) -> bool:
        """Record a user's actual trade for performance tracking"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create user_trades table if it doesn't exist
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS user_trades (
                        id TEXT PRIMARY KEY,
                        ticker TEXT NOT NULL,
                        action TEXT NOT NULL,
                        quantity REAL NOT NULL,
                        price REAL NOT NULL,
                        timestamp TEXT NOT NULL,
                        recommendation_id TEXT,
                        confidence_level REAL,
                        user_notes TEXT,
                        trade_type TEXT DEFAULT 'actual_trade',
                        user_id TEXT DEFAULT 'default'
                    )
                """)
                
                # Insert the trade record
                trade_id = str(uuid.uuid4())
                cursor.execute("""
                    INSERT INTO user_trades 
                    (id, ticker, action, quantity, price, timestamp, recommendation_id, 
                     confidence_level, user_notes, trade_type, user_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    trade_id,
                    trade_record.get('ticker'),
                    trade_record.get('action'),
                    trade_record.get('quantity', 0),
                    trade_record.get('price', 0.0),
                    trade_record.get('timestamp', datetime.now().isoformat()),
                    trade_record.get('recommendation_id'),
                    trade_record.get('confidence_level', 0.0),
                    trade_record.get('user_notes', ''),
                    trade_record.get('trade_type', 'actual_trade'),
                    trade_record.get('user_id', 'default')
                ))
                
                conn.commit()
                self.logger.info(f"Recorded user trade {trade_id}: {trade_record.get('action')} {trade_record.get('ticker')}")
                return True
                
        except Exception as e:
            self.logger.error(f"Error recording user trade: {str(e)}")
            return False

    def get_user_trades(self, user_id: str = "default", limit: int = 50) -> List[Dict]:
        """Get user's trade history"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT id, ticker, action, quantity, price, timestamp, 
                           recommendation_id, confidence_level, user_notes, trade_type
                    FROM user_trades 
                    WHERE user_id = ?
                    ORDER BY timestamp DESC
                    LIMIT ?
                """, (user_id, limit))
                
                trades = []
                for row in cursor.fetchall():
                    trade = {
                        'id': row[0],
                        'ticker': row[1],
                        'action': row[2],
                        'quantity': row[3],
                        'price': row[4],
                        'timestamp': row[5],
                        'recommendation_id': row[6],
                        'confidence_level': row[7],
                        'user_notes': row[8],
                        'trade_type': row[9]
                    }
                    trades.append(trade)
                
                return trades
                
        except Exception as e:
            self.logger.error(f"Error getting user trades: {str(e)}")
            return []

    def analyze_recommendation_performance(self, user_id: str = "default", days: int = 30) -> Dict:
        """Analyze performance of AI recommendations vs actual trades"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get date threshold
                date_threshold = (datetime.now() - timedelta(days=days)).isoformat()
                
                # Get recommendations in the time period
                cursor.execute("""
                    SELECT COUNT(*) as total_recommendations
                    FROM recommendations 
                    WHERE user_id = ? AND timestamp >= ?
                """, (user_id, date_threshold))
                total_recommendations = cursor.fetchone()[0]
                
                # Get trades in the time period
                cursor.execute("""
                    SELECT COUNT(*) as total_trades,
                           COUNT(CASE WHEN recommendation_id IS NOT NULL THEN 1 END) as recommendations_followed
                    FROM user_trades 
                    WHERE user_id = ? AND timestamp >= ?
                """, (user_id, date_threshold))
                trade_stats = cursor.fetchone()
                total_trades = trade_stats[0]
                recommendations_followed = trade_stats[1]
                
                # Calculate recommendation accuracy (mock for now)
                recommendations_ignored = total_recommendations - recommendations_followed
                
                performance_data = {
                    'total_recommendations': total_recommendations,
                    'total_trades': total_trades,
                    'recommendations_followed': recommendations_followed,
                    'recommendations_ignored': recommendations_ignored,
                    'follow_rate': recommendations_followed / max(total_recommendations, 1),
                    'ai_recommendation_accuracy': 0.68,  # Mock - would calculate based on actual performance
                    'average_gain_followed': 0.058,     # Mock - would calculate from actual trade outcomes
                    'average_gain_ignored': 0.021,      # Mock - would calculate market performance
                    'success_rate': 0.73                # Mock - would calculate from profitable trades
                }
                
                return performance_data
                
        except Exception as e:
            self.logger.error(f"Error analyzing recommendation performance: {str(e)}")
            return {
                'total_recommendations': 0,
                'total_trades': 0,
                'recommendations_followed': 0,
                'recommendations_ignored': 0,
                'follow_rate': 0.0,
                'ai_recommendation_accuracy': 0.0,
                'average_gain_followed': 0.0,
                'average_gain_ignored': 0.0,
                'success_rate': 0.0
            }

# Global instance
recommendations_db = RecommendationsDB() 