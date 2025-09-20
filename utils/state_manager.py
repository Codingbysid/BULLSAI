"""
State Management System
Institutional-grade state persistence with SQLite and Redis support
"""

import sqlite3
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict
from enum import Enum
import threading
import logging
from contextlib import contextmanager

from utils.logger import get_logger

# Optional Redis import
try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    redis = None

class StateType(Enum):
    """Types of state data"""
    PORTFOLIO = "portfolio"
    CONVERSATION = "conversation"
    TRADING_HISTORY = "trading_history"
    USER_PROFILE = "user_profile"
    SYSTEM_CONFIG = "system_config"
    BACKTEST_RESULTS = "backtest_results"

@dataclass
class PortfolioState:
    """Portfolio state data model"""
    session_id: str
    total_capital: float
    available_capital: float
    risk_tolerance: str
    holdings: Dict[str, Dict]
    created_at: datetime
    updated_at: datetime
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'PortfolioState':
        # Convert string timestamps back to datetime
        for field in ['created_at', 'updated_at']:
            if isinstance(data[field], str):
                data[field] = datetime.fromisoformat(data[field])
        return cls(**data)

@dataclass
class ConversationState:
    """Conversation state data model"""
    session_id: str
    interaction_id: str
    interaction_type: str
    content: Dict
    context: Optional[Dict]
    timestamp: datetime
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ConversationState':
        if isinstance(data['timestamp'], str):
            data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)

@dataclass
class Interaction:
    timestamp: datetime
    interaction_type: str
    content: Dict
    context: Optional[Dict] = None

@dataclass
class TradingHistoryState:
    """Trading history state data model"""
    session_id: str
    trade_id: str
    ticker: str
    action: str
    shares: int
    price: float
    timestamp: datetime
    outcome: Optional[Dict] = None
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'TradingHistoryState':
        if isinstance(data['timestamp'], str):
            data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)

@dataclass
class BacktestResultState:
    session_id: str
    backtest_id: str
    tickers: List[str]
    start_date: datetime
    end_date: datetime
    results: Dict
    timestamp: datetime

@dataclass
class UserProfileState:
    session_id: str
    preferences: Dict
    trading_style: str
    experience_level: str
    risk_tolerance: str
    investment_goals: List[str]
    timestamp: datetime

class StateManager:
    """Institutional-grade state management with multiple backend support"""
    
    def __init__(self, config: Dict):
        """Initialize StateManager with hybrid backend"""
        self.logger = get_logger(__name__)
        self.config = config
        
        # Initialize SQLite database
        self.sqlite_path = self.config.get('sqlite_database_path', 'data/trading_assistant.db')
        self._init_sqlite_database()
        
        # Initialize Redis (REQUIRED for hybrid state management)
        self.redis_client = None
        self._init_redis_connection()
        
        # Threading lock for concurrent access
        self._lock = threading.Lock()
        
        self.logger.info("State Manager initialized with hybrid redis + sqlite backend")

    def _init_redis_connection(self):
        """Initialize Redis connection"""
        if not REDIS_AVAILABLE:
            raise ImportError("Redis package not available. Install with: pip install redis")
            
        try:
            redis_config = {
                'host': self.config.get('redis_host', 'localhost'),
                'port': self.config.get('redis_port', 6379),
                'db': self.config.get('redis_db', 0),
                'decode_responses': False,  # Keep as bytes for pickle compatibility
                'socket_timeout': self.config.get('redis_timeout', 5),
                'socket_connect_timeout': self.config.get('redis_timeout', 5)
            }
            
            # Add password if provided (secure - only from environment)
            if self.config.get('redis_password'):
                redis_config['password'] = self.config['redis_password']
                self.logger.info("Connecting to Redis with password authentication")
            else:
                self.logger.info("Connecting to Redis without password (local development)")
            
            self.redis_client = redis.Redis(**redis_config)
            
            # Test connection
            self.redis_client.ping()
            self.logger.info("Redis connection established successfully")
            
        except Exception as e:
            self.logger.error(f"Redis connection failed: {str(e)}")
            self.logger.error("Redis is required for the RL Trading Assistant")
            self.logger.error("Please ensure Redis is running and accessible")
            raise

    def _init_sqlite_database(self):
        """Initialize SQLite database with proper schema"""
        # Ensure data directory exists
        import os
        os.makedirs(os.path.dirname(self.sqlite_path), exist_ok=True)
        
        self.sqlite_db = sqlite3.connect(self.sqlite_path, check_same_thread=False)
        self.sqlite_db.row_factory = sqlite3.Row
        
        # Create tables with proper schema
        self._create_tables()
        
        self.logger.info(f"SQLite database initialized at {self.sqlite_path}")

    def _create_tables(self):
        """Create database tables with proper schema"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Portfolio table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS portfolio_states (
                    session_id TEXT PRIMARY KEY,
                    total_capital REAL NOT NULL,
                    available_capital REAL NOT NULL,
                    risk_tolerance TEXT NOT NULL,
                    holdings TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            
            # Conversation table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversation_states (
                    session_id TEXT NOT NULL,
                    interaction_id TEXT PRIMARY KEY,
                    interaction_type TEXT NOT NULL,
                    content TEXT NOT NULL,
                    context TEXT,
                    timestamp TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES portfolio_states (session_id)
                )
            """)
            
            # Trading history table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS trading_history (
                    session_id TEXT NOT NULL,
                    trade_id TEXT PRIMARY KEY,
                    ticker TEXT NOT NULL,
                    action TEXT NOT NULL,
                    shares INTEGER NOT NULL,
                    price REAL NOT NULL,
                    timestamp TEXT NOT NULL,
                    outcome TEXT,
                    FOREIGN KEY (session_id) REFERENCES portfolio_states (session_id)
                )
            """)
            
            # User profiles table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_profiles (
                    session_id TEXT PRIMARY KEY,
                    preferences TEXT NOT NULL,
                    trading_style TEXT,
                    experience_level TEXT,
                    success_patterns TEXT,
                    risk_tolerance TEXT,
                    investment_goals TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            
            # System config table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS system_config (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            
            # Backtest results table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS backtest_results (
                    session_id TEXT NOT NULL,
                    backtest_id TEXT PRIMARY KEY,
                    tickers TEXT NOT NULL,
                    start_date TEXT NOT NULL,
                    end_date TEXT NOT NULL,
                    strategy TEXT,
                    initial_capital REAL NOT NULL,
                    results TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES portfolio_states (session_id)
                )
            """)
            
            # Create indexes for performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_conversation_session ON conversation_states (session_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_conversation_timestamp ON conversation_states (timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_trading_session ON trading_history (session_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_trading_timestamp ON trading_history (timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_backtest_session ON backtest_results (session_id)")
            
            conn.commit()

    @contextmanager
    def _get_db_connection(self):
        """Get SQLite database connection for hybrid approach"""
        if self.sqlite_db:
            conn = self.sqlite_db
            try:
                yield conn
            except Exception as e:
                self.logger.error(f"Database error: {str(e)}")
                conn.rollback()
                raise
        else:
            raise Exception("SQLite database not initialized")

    def save_portfolio_state(self, session_id: str, portfolio_data: Dict) -> bool:
        """Hybrid: Save portfolio state to SQL (durability) then Redis (speed)"""
        try:
            with self._lock:
                portfolio_state = PortfolioState(
                    session_id=session_id,
                    total_capital=portfolio_data.get('total_capital', 0),
                    available_capital=portfolio_data.get('available_capital', 0),
                    risk_tolerance=portfolio_data.get('risk_tolerance', 'moderate'),
                    holdings=portfolio_data.get('holdings', {}),
                    created_at=datetime.now(),
                    updated_at=datetime.now()
                )
                # 1. Save to SQL (source of truth)
                sql_success = self._save_portfolio_sqlite(portfolio_state)
                if not sql_success:
                    return False
                # 2. Save to Redis (cache)
                self._save_portfolio_redis(session_id, portfolio_state)
                return True
        except Exception as e:
            self.logger.error(f"Error saving portfolio state: {str(e)}")
            return False

    def _save_portfolio_sqlite(self, portfolio_state: PortfolioState) -> bool:
        """Save portfolio state to SQLite"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO portfolio_states 
                (session_id, total_capital, available_capital, risk_tolerance, holdings, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                portfolio_state.session_id,
                portfolio_state.total_capital,
                portfolio_state.available_capital,
                portfolio_state.risk_tolerance,
                json.dumps(portfolio_state.holdings),
                portfolio_state.created_at.isoformat(),
                portfolio_state.updated_at.isoformat()
            ))
            
            conn.commit()
            return True

    def _save_portfolio_redis(self, session_id: str, portfolio_state: PortfolioState) -> bool:
        """Save portfolio state to Redis"""
        if not self.redis_client:
            return False
            
        try:
            key = f"portfolio:{session_id}"
            # Convert datetime to string for JSON serialization
            portfolio_dict = portfolio_state.to_dict()
            portfolio_dict['created_at'] = portfolio_dict['created_at'].isoformat()
            portfolio_dict['updated_at'] = portfolio_dict['updated_at'].isoformat()
            data = json.dumps(portfolio_dict).encode()
            self.redis_client.setex(key, 86400, data)  # 24 hour TTL
            return True
        except Exception as e:
            self.logger.error(f"Redis save error: {str(e)}")
            return False

    def load_portfolio_state(self, session_id: str) -> Optional[PortfolioState]:
        """Hybrid: Try Redis first, then SQL (and repopulate Redis if needed)"""
        cache_key = f"portfolio:{session_id}"
        # 1. Try Redis
        try:
            state = self._load_portfolio_redis(session_id)
            if state:
                return state
        except Exception as e:
            self.logger.warning(f"Redis unavailable or error: {str(e)}. Falling back to SQL.")
        # 2. Fallback to SQL
        try:
            state = self._load_portfolio_sqlite(session_id)
            if state:
                # Repopulate Redis cache
                self._save_portfolio_redis(session_id, state)
            return state
        except Exception as e:
            self.logger.error(f"Error loading portfolio state from SQL: {str(e)}")
            return None

    def _load_portfolio_sqlite(self, session_id: str) -> Optional[PortfolioState]:
        """Load portfolio state from SQLite"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM portfolio_states WHERE session_id = ?
            """, (session_id,))
            
            row = cursor.fetchone()
            if row:
                return PortfolioState(
                    session_id=row['session_id'],
                    total_capital=row['total_capital'],
                    available_capital=row['available_capital'],
                    risk_tolerance=row['risk_tolerance'],
                    holdings=json.loads(row['holdings']),
                    created_at=datetime.fromisoformat(row['created_at']),
                    updated_at=datetime.fromisoformat(row['updated_at'])
                )
            return None

    def _load_portfolio_redis(self, session_id: str) -> Optional[PortfolioState]:
        """Load portfolio state from Redis"""
        if not self.redis_client:
            return None
            
        try:
            key = f"portfolio:{session_id}"
            data = self.redis_client.get(key)
            if data:
                portfolio_data = json.loads(data)
                return PortfolioState.from_dict(portfolio_data)
            return None
        except Exception as e:
            self.logger.error(f"Redis load error: {str(e)}")
            return None

    def repopulate_redis_from_sql(self, session_ids: list):
        """Repopulate Redis cache from SQL for a list of session_ids"""
        if REDIS_AVAILABLE:
            for session_id in session_ids:
                state = self._load_portfolio_sqlite(session_id)
                if state:
                    self._save_portfolio_redis(session_id, state)
            self.logger.info(f"Repopulated Redis cache for {len(session_ids)} sessions from SQL.")
        else:
            self.logger.info("Redis disabled - skipping repopulation.")

    def save_conversation_state(self, session_id: str, interaction_data: Dict) -> bool:
        """Hybrid: Save conversation state to SQL (durability) then Redis (speed)"""
        try:
            with self._lock:
                interaction_id = interaction_data.get('interaction_id', f"{session_id}_{datetime.now().timestamp()}")
                
                conversation_state = ConversationState(
                    session_id=session_id,
                    interaction_id=interaction_id,
                    interaction_type=interaction_data.get('interaction_type', 'unknown'),
                    content=interaction_data.get('content', {}),
                    context=interaction_data.get('context'),
                    timestamp=datetime.now()
                )
                
                # 1. Save to SQL (source of truth)
                sql_success = self._save_conversation_sqlite(conversation_state)
                if not sql_success:
                    return False
                # 2. Save to Redis (cache)
                self._save_conversation_redis(session_id, conversation_state)
                return True
                    
        except Exception as e:
            self.logger.error(f"Error saving conversation state: {str(e)}")
            return False

    def _save_conversation_sqlite(self, conversation_state: ConversationState) -> bool:
        """Save conversation state to SQLite"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO conversation_states 
                (session_id, interaction_id, interaction_type, content, context, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                conversation_state.session_id,
                conversation_state.interaction_id,
                conversation_state.interaction_type,
                json.dumps(conversation_state.content),
                json.dumps(conversation_state.context) if conversation_state.context else None,
                conversation_state.timestamp.isoformat()
            ))
            
            conn.commit()
            return True

    def _save_conversation_redis(self, session_id: str, conversation_state: ConversationState) -> bool:
        """Save conversation to Redis"""
        if not self.redis_client:
            return False
            
        try:
            interaction_id = f"{session_id}_{conversation_state.timestamp.timestamp()}"
            key = f"conversation:{session_id}:{interaction_id}"
            # Convert datetime to string for JSON serialization
            conversation_dict = conversation_state.to_dict()
            conversation_dict['timestamp'] = conversation_dict['timestamp'].isoformat()
            data = json.dumps(conversation_dict).encode()
            self.redis_client.setex(key, 86400, data)  # 24 hour TTL
            
            # Add to session list
            list_key = f"conversation_list:{session_id}"
            self.redis_client.lpush(list_key, interaction_id)
            self.redis_client.expire(list_key, 86400)
            
            return True
        except Exception as e:
            self.logger.error(f"Redis save error: {str(e)}")
            return False

    def load_conversation_history(self, session_id: str, limit: int = 100) -> List[ConversationState]:
        """Hybrid: Try Redis first, then SQL (and repopulate Redis if needed)"""
        try:
            with self._lock:
                # 1. Try Redis
                try:
                    conversations = self._load_conversation_redis(session_id, limit)
                    if conversations:
                        return conversations
                except Exception as e:
                    self.logger.warning(f"Redis unavailable or error: {str(e)}. Falling back to SQL.")
                
                # 2. Fallback to SQL
                conversations = self._load_conversation_sqlite(session_id, limit)
                if conversations and self.redis_client:
                    # Repopulate Redis cache
                    for conv in conversations:
                        self._save_conversation_redis(session_id, conv)
                return conversations
                    
        except Exception as e:
            self.logger.error(f"Error loading conversation history: {str(e)}")
            return []

    def _load_conversation_sqlite(self, session_id: str, limit: int) -> List[ConversationState]:
        """Load conversation history from SQLite"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM conversation_states 
                WHERE session_id = ? 
                ORDER BY timestamp DESC 
                LIMIT ?
            """, (session_id, limit))
            
            conversations = []
            for row in cursor.fetchall():
                conversations.append(ConversationState(
                    session_id=row['session_id'],
                    interaction_id=row['interaction_id'],
                    interaction_type=row['interaction_type'],
                    content=json.loads(row['content']),
                    context=json.loads(row['context']) if row['context'] else None,
                    timestamp=datetime.fromisoformat(row['timestamp'])
                ))
            
            return conversations

    def _load_conversation_redis(self, session_id: str, limit: int) -> List[ConversationState]:
        """Load conversations from Redis"""
        if not self.redis_client:
            return []
            
        try:
            list_key = f"conversation_list:{session_id}"
            interaction_ids = self.redis_client.lrange(list_key, 0, limit - 1)
            
            conversations = []
            for interaction_id in interaction_ids:
                key = f"conversation:{session_id}:{interaction_id.decode()}"
                data = self.redis_client.get(key)
                if data:
                    conversations.append(ConversationState.from_dict(json.loads(data)))
            
            return conversations
        except Exception as e:
            self.logger.error(f"Redis load error: {str(e)}")
            return []

    def save_trading_history(self, session_id: str, trade_data: Dict) -> bool:
        """Hybrid: Save trading history to SQL (durability) then Redis (speed)"""
        try:
            with self._lock:
                trade_id = trade_data.get('trade_id', f"{session_id}_{datetime.now().timestamp()}")
                
                trading_state = TradingHistoryState(
                    session_id=session_id,
                    trade_id=trade_id,
                    ticker=trade_data.get('ticker'),
                    action=trade_data.get('action'),
                    shares=trade_data.get('shares', 0),
                    price=trade_data.get('price', 0.0),
                    timestamp=datetime.now(),
                    outcome=trade_data.get('outcome')
                )
                
                # 1. Save to SQL (source of truth)
                sql_success = self._save_trading_sqlite(trading_state)
                if not sql_success:
                    return False
                # 2. Save to Redis (cache)
                self._save_trading_redis(session_id, trading_state)
                return True
                    
        except Exception as e:
            self.logger.error(f"Error saving trading history: {str(e)}")
            return False

    def _save_trading_sqlite(self, trading_state: TradingHistoryState) -> bool:
        """Save trading history to SQLite"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO trading_history 
                (session_id, trade_id, ticker, action, shares, price, timestamp, outcome)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                trading_state.session_id,
                trading_state.trade_id,
                trading_state.ticker,
                trading_state.action,
                trading_state.shares,
                trading_state.price,
                trading_state.timestamp.isoformat(),
                json.dumps(trading_state.outcome) if trading_state.outcome else None
            ))
            
            conn.commit()
            return True

    def _save_trading_redis(self, session_id: str, trading_state: TradingHistoryState) -> bool:
        """Save trading history to Redis"""
        if not self.redis_client:
            return False
            
        try:
            trade_id = f"{session_id}_{trading_state.timestamp.timestamp()}"
            key = f"trade:{session_id}:{trade_id}"
            # Convert datetime to string for JSON serialization
            trading_dict = trading_state.to_dict()
            trading_dict['timestamp'] = trading_dict['timestamp'].isoformat()
            data = json.dumps(trading_dict).encode()
            self.redis_client.setex(key, 86400, data)  # 24 hour TTL
            
            # Add to session list
            list_key = f"trade_list:{session_id}"
            self.redis_client.lpush(list_key, trade_id)
            self.redis_client.expire(list_key, 86400)
            
            return True
        except Exception as e:
            self.logger.error(f"Redis save error: {str(e)}")
            return False

    def load_trading_history(self, session_id: str, limit: int = 100) -> List[TradingHistoryState]:
        """Hybrid: Try Redis first, then SQL (and repopulate Redis if needed)"""
        try:
            with self._lock:
                # 1. Try Redis
                try:
                    trades = self._load_trading_redis(session_id, limit)
                    if trades:
                        return trades
                except Exception as e:
                    self.logger.warning(f"Redis unavailable or error: {str(e)}. Falling back to SQL.")
                
                # 2. Fallback to SQL
                trades = self._load_trading_sqlite(session_id, limit)
                if trades and self.redis_client:
                    # Repopulate Redis cache
                    for trade in trades:
                        self._save_trading_redis(session_id, trade)
                return trades
                    
        except Exception as e:
            self.logger.error(f"Error loading trading history: {str(e)}")
            return []

    def _load_trading_sqlite(self, session_id: str, limit: int) -> List[TradingHistoryState]:
        """Load trading history from SQLite"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM trading_history 
                WHERE session_id = ? 
                ORDER BY timestamp DESC 
                LIMIT ?
            """, (session_id, limit))
            
            trades = []
            for row in cursor.fetchall():
                trades.append(TradingHistoryState(
                    session_id=row['session_id'],
                    trade_id=row['trade_id'],
                    ticker=row['ticker'],
                    action=row['action'],
                    shares=row['shares'],
                    price=row['price'],
                    timestamp=datetime.fromisoformat(row['timestamp']),
                    outcome=json.loads(row['outcome']) if row['outcome'] else None
                ))
            
            return trades

    def _load_trading_redis(self, session_id: str, limit: int) -> List[TradingHistoryState]:
        """Load trading history from Redis"""
        if not self.redis_client:
            return []
            
        try:
            list_key = f"trade_list:{session_id}"
            trade_ids = self.redis_client.lrange(list_key, 0, limit - 1)
            
            trades = []
            for trade_id in trade_ids:
                key = f"trade:{session_id}:{trade_id.decode()}"
                data = self.redis_client.get(key)
                if data:
                    trades.append(TradingHistoryState.from_dict(json.loads(data)))
            
            return trades
        except Exception as e:
            self.logger.error(f"Redis load error: {str(e)}")
            return []

    def get_session_summary(self, session_id: str) -> Dict:
        """Get comprehensive session summary"""
        try:
            with self._lock:
                summary = {
                    'session_id': session_id,
                    'portfolio': None,
                    'conversation_count': 0,
                    'trading_count': 0,
                    'last_activity': None
                }
                
                # Load portfolio
                portfolio = self.load_portfolio_state(session_id)
                if portfolio:
                    summary['portfolio'] = portfolio.to_dict()
                
                # Count conversations
                conversations = self.load_conversation_history(session_id, limit=1000)
                summary['conversation_count'] = len(conversations)
                
                if conversations:
                    summary['last_activity'] = conversations[0].timestamp.isoformat()
                
                # Count trades (simplified - would need trading history loading)
                summary['trading_count'] = 0  # TODO: Implement trading count
                
                return summary
                
        except Exception as e:
            self.logger.error(f"Error getting session summary: {str(e)}")
            return {}

    def cleanup_old_sessions(self, days_old: int = 30) -> int:
        """Clean up old session data"""
        try:
            with self._lock:
                cutoff_date = datetime.now() - timedelta(days=days_old)
                
                if REDIS_AVAILABLE:
                    return self._cleanup_redis(cutoff_date)
                else:
                    return self._cleanup_sqlite(cutoff_date)
                    
        except Exception as e:
            self.logger.error(f"Error cleaning up old sessions: {str(e)}")
            return 0

    def _cleanup_sqlite(self, cutoff_date: datetime) -> int:
        """Clean up old sessions in SQLite"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Delete old conversations
            cursor.execute("""
                DELETE FROM conversation_states 
                WHERE timestamp < ?
            """, (cutoff_date.isoformat(),))
            
            conv_deleted = cursor.rowcount
            
            # Delete old trading history
            cursor.execute("""
                DELETE FROM trading_history 
                WHERE timestamp < ?
            """, (cutoff_date.isoformat(),))
            
            trade_deleted = cursor.rowcount
            
            # Delete old backtest results
            cursor.execute("""
                DELETE FROM backtest_results 
                WHERE created_at < ?
            """, (cutoff_date.isoformat(),))
            
            backtest_deleted = cursor.rowcount
            
            conn.commit()
            return conv_deleted + trade_deleted + backtest_deleted

    def _cleanup_redis(self, cutoff_date: datetime) -> int:
        """Clean up old sessions in Redis"""
        try:
            # This is a simplified cleanup - Redis TTL handles most cleanup
            # but we can scan for old keys
            deleted_count = 0
            
            # Scan for old conversation keys
            pattern = "conversation:*"
            for key in self.redis_client.scan_iter(match=pattern):
                # Check if key is old (simplified)
                deleted_count += 1
            
            return deleted_count
        except Exception as e:
            self.logger.error(f"Redis cleanup error: {str(e)}")
            return 0

    def close(self):
        """Clean up resources"""
        try:
            if self.sqlite_db:
                self.sqlite_db.close()
            if self.redis_client:
                self.redis_client.close()
            self.logger.info("State Manager resources cleaned up")
        except Exception as e:
            self.logger.error(f"Error closing State Manager: {str(e)}")

    def save_backtest_results(self, session_id: str, backtest_data: Dict) -> bool:
        """Hybrid: Save backtest results to SQL (durability) then Redis (speed)"""
        try:
            with self._lock:
                backtest_id = backtest_data.get('backtest_id', f"{session_id}_backtest_{datetime.now().timestamp()}")
                
                backtest_state = BacktestResultState(
                    session_id=session_id,
                    backtest_id=backtest_id,
                    tickers=backtest_data.get('tickers', []),
                    start_date=backtest_data.get('start_date', datetime.now()),
                    end_date=backtest_data.get('end_date', datetime.now()),
                    results=backtest_data.get('results', {}),
                    timestamp=datetime.now()
                )
                
                # 1. Save to SQL (source of truth)
                sql_success = self._save_backtest_sqlite(backtest_state)
                if not sql_success:
                    return False
                # 2. Save to Redis (cache)
                self._save_backtest_redis(session_id, backtest_state)
                return True
                    
        except Exception as e:
            self.logger.error(f"Error saving backtest results: {str(e)}")
            return False

    def load_backtest_results(self, session_id: str, limit: int = 10) -> List[BacktestResultState]:
        """Hybrid: Try Redis first, then SQL (and repopulate Redis if needed)"""
        try:
            with self._lock:
                # 1. Try Redis
                try:
                    backtests = self._load_backtest_redis(session_id, limit)
                    if backtests:
                        return backtests
                except Exception as e:
                    self.logger.warning(f"Redis unavailable or error: {str(e)}. Falling back to SQL.")
                
                # 2. Fallback to SQL
                backtests = self._load_backtest_sqlite(session_id, limit)
                if backtests and self.redis_client:
                    # Repopulate Redis cache
                    for backtest in backtests:
                        self._save_backtest_redis(session_id, backtest)
                return backtests
                    
        except Exception as e:
            self.logger.error(f"Error loading backtest results: {str(e)}")
            return []

    def save_user_profile(self, session_id: str, profile_data: Dict) -> bool:
        """Hybrid: Save user profile to SQL (durability) then Redis (speed)"""
        try:
            with self._lock:
                profile_state = UserProfileState(
                    session_id=session_id,
                    preferences=profile_data.get('preferences', {}),
                    trading_style=profile_data.get('trading_style', 'unknown'),
                    experience_level=profile_data.get('experience_level', 'unknown'),
                    risk_tolerance=profile_data.get('risk_tolerance', 'moderate'),
                    investment_goals=profile_data.get('investment_goals', []),
                    timestamp=datetime.now()
                )
                
                # 1. Save to SQL (source of truth)
                sql_success = self._save_user_profile_sqlite(profile_state)
                if not sql_success:
                    return False
                # 2. Save to Redis (cache)
                self._save_user_profile_redis(session_id, profile_state)
                return True
                    
        except Exception as e:
            self.logger.error(f"Error saving user profile: {str(e)}")
            return False

    def load_user_profile(self, session_id: str) -> Optional[UserProfileState]:
        """Hybrid: Try Redis first, then SQL (and repopulate Redis if needed)"""
        try:
            # 1. Try Redis
            try:
                profile = self._load_user_profile_redis(session_id)
                if profile:
                    return profile
            except Exception as e:
                self.logger.warning(f"Redis unavailable or error: {str(e)}. Falling back to SQL.")
            
            # 2. Fallback to SQL
            profile = self._load_user_profile_sqlite(session_id)
            if profile and self.redis_client:
                # Repopulate Redis cache
                self._save_user_profile_redis(session_id, profile)
            return profile
                
        except Exception as e:
            self.logger.error(f"Error loading user profile: {str(e)}")
            return None

    def _save_backtest_sqlite(self, backtest_state: BacktestResultState) -> bool:
        """Save backtest results to SQLite"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO backtest_results 
                (session_id, backtest_id, tickers, start_date, end_date, strategy, initial_capital, results, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                backtest_state.session_id,
                backtest_state.backtest_id,
                json.dumps(backtest_state.tickers),
                backtest_state.start_date.isoformat(),
                backtest_state.end_date.isoformat(),
                'default',  # strategy placeholder
                100000.0,   # initial_capital placeholder
                json.dumps(backtest_state.results),
                backtest_state.timestamp.isoformat()
            ))
            
            conn.commit()
            return True

    def _save_backtest_redis(self, session_id: str, backtest_state: BacktestResultState) -> bool:
        """Save backtest results to Redis"""
        if not self.redis_client:
            return False
            
        try:
            key = f"backtest:{session_id}:{backtest_state.backtest_id}"
            # Convert datetime to string for JSON serialization
            backtest_dict = backtest_state.__dict__.copy()
            backtest_dict['start_date'] = backtest_dict['start_date'].isoformat()
            backtest_dict['end_date'] = backtest_dict['end_date'].isoformat()
            backtest_dict['timestamp'] = backtest_dict['timestamp'].isoformat()
            data = json.dumps(backtest_dict).encode()
            self.redis_client.setex(key, 86400, data)  # 24 hour TTL
            
            # Add to session list
            list_key = f"backtest_list:{session_id}"
            self.redis_client.lpush(list_key, backtest_state.backtest_id)
            self.redis_client.expire(list_key, 86400)
            
            return True
        except Exception as e:
            self.logger.error(f"Redis save error: {str(e)}")
            return False

    def _load_backtest_sqlite(self, session_id: str, limit: int) -> List[BacktestResultState]:
        """Load backtest results from SQLite"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM backtest_results 
                WHERE session_id = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (session_id, limit))
            
            backtests = []
            for row in cursor.fetchall():
                backtests.append(BacktestResultState(
                    session_id=row['session_id'],
                    backtest_id=row['backtest_id'],
                    tickers=json.loads(row['tickers']),
                    start_date=datetime.fromisoformat(row['start_date']),
                    end_date=datetime.fromisoformat(row['end_date']),
                    results=json.loads(row['results']),
                    timestamp=datetime.fromisoformat(row['created_at'])
                ))
            
            return backtests

    def _load_backtest_redis(self, session_id: str, limit: int) -> List[BacktestResultState]:
        """Load backtest results from Redis"""
        if not self.redis_client:
            return []
            
        try:
            list_key = f"backtest_list:{session_id}"
            backtest_ids = self.redis_client.lrange(list_key, 0, limit - 1)
            
            backtests = []
            for backtest_id in backtest_ids:
                key = f"backtest:{session_id}:{backtest_id.decode()}"
                data = self.redis_client.get(key)
                if data:
                    # Convert back from dict to BacktestResultState
                    backtest_dict = json.loads(data)
                    # Convert date strings back to datetime objects
                    backtest_dict['start_date'] = datetime.fromisoformat(backtest_dict['start_date'])
                    backtest_dict['end_date'] = datetime.fromisoformat(backtest_dict['end_date'])
                    backtest_dict['timestamp'] = datetime.fromisoformat(backtest_dict['timestamp'])
                    backtests.append(BacktestResultState(**backtest_dict))
            
            return backtests
        except Exception as e:
            self.logger.error(f"Redis load error: {str(e)}")
            return []

    def _save_user_profile_sqlite(self, profile_state: UserProfileState) -> bool:
        """Save user profile to SQLite"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO user_profiles 
                (session_id, preferences, trading_style, experience_level, success_patterns, risk_tolerance, investment_goals, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                profile_state.session_id,
                json.dumps(profile_state.preferences),
                profile_state.trading_style,
                profile_state.experience_level,
                json.dumps([]),  # success_patterns placeholder
                profile_state.risk_tolerance,
                json.dumps(profile_state.investment_goals),
                profile_state.timestamp.isoformat(),
                profile_state.timestamp.isoformat()
            ))
            
            conn.commit()
            return True

    def _save_user_profile_redis(self, session_id: str, profile_state: UserProfileState) -> bool:
        """Save user profile to Redis"""
        if not self.redis_client:
            return False
            
        try:
            key = f"user_profile:{session_id}"
            # Convert datetime to string for JSON serialization
            profile_dict = profile_state.__dict__.copy()
            profile_dict['timestamp'] = profile_dict['timestamp'].isoformat()
            data = json.dumps(profile_dict).encode()
            self.redis_client.setex(key, 86400, data)  # 24 hour TTL
            return True
        except Exception as e:
            self.logger.error(f"Redis save error: {str(e)}")
            return False

    def _load_user_profile_sqlite(self, session_id: str) -> Optional[UserProfileState]:
        """Load user profile from SQLite"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM user_profiles WHERE session_id = ?
            """, (session_id,))
            
            row = cursor.fetchone()
            if row:
                return UserProfileState(
                    session_id=row['session_id'],
                    preferences=json.loads(row['preferences']),
                    trading_style=row['trading_style'],
                    experience_level=row['experience_level'],
                    risk_tolerance=row['risk_tolerance'],
                    investment_goals=json.loads(row['investment_goals']),
                    timestamp=datetime.fromisoformat(row['updated_at'])
                )
            return None

    def _load_user_profile_redis(self, session_id: str) -> Optional[UserProfileState]:
        """Load user profile from Redis"""
        if not self.redis_client:
            return None
            
        try:
            key = f"user_profile:{session_id}"
            data = self.redis_client.get(key)
            if data:
                # Convert back from dict to UserProfileState
                profile_dict = json.loads(data)
                # Convert date string back to datetime object
                profile_dict['timestamp'] = datetime.fromisoformat(profile_dict['timestamp'])
                return UserProfileState(**profile_dict)
            return None
        except Exception as e:
            self.logger.error(f"Redis load error: {str(e)}")
            return None 