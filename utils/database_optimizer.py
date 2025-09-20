"""
Database Optimizer
Implements database indexing and query optimization for better performance
"""

import sqlite3
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import asyncio

from utils.logger import get_logger

class DatabaseOptimizer:
    """Database optimizer with indexing and query optimization"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.logger = get_logger(__name__)
        self.connection = None
    
    def get_connection(self) -> sqlite3.Connection:
        """Get database connection with optimizations"""
        if self.connection is None:
            self.connection = sqlite3.connect(
                self.db_path,
                check_same_thread=False,
                timeout=30.0
            )
            
            # Enable WAL mode for better concurrency
            self.connection.execute("PRAGMA journal_mode=WAL")
            
            # Enable foreign keys
            self.connection.execute("PRAGMA foreign_keys=ON")
            
            # Set cache size (in pages, default 2000)
            self.connection.execute("PRAGMA cache_size=10000")
            
            # Set temp store to memory for better performance
            self.connection.execute("PRAGMA temp_store=MEMORY")
            
            # Enable memory-mapped I/O
            self.connection.execute("PRAGMA mmap_size=268435456")  # 256MB
            
            self.logger.info("Database connection optimized with WAL mode and caching")
        
        return self.connection
    
    def create_indexes(self):
        """Create optimized indexes for better query performance"""
        connection = self.get_connection()
        cursor = connection.cursor()
        
        try:
            # Portfolio state indexes
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_portfolio_session_id 
                ON portfolio_states(session_id)
            """)
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_portfolio_updated_at 
                ON portfolio_states(updated_at)
            """)
            
            # Conversation indexes
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_conversation_session_id 
                ON conversation_states(session_id)
            """)
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_conversation_timestamp 
                ON conversation_states(timestamp)
            """)
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_conversation_type 
                ON conversation_states(interaction_type)
            """)
            
            # Trading history indexes
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_trading_session_id 
                ON trading_history(session_id)
            """)
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_trading_ticker 
                ON trading_history(ticker)
            """)
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_trading_timestamp 
                ON trading_history(timestamp)
            """)
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_trading_action 
                ON trading_history(action)
            """)
            
            # Backtest results indexes
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_backtest_session_id 
                ON backtest_results(session_id)
            """)
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_backtest_timestamp 
                ON backtest_results(timestamp)
            """)
            
            # User profile indexes
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_user_profile_session_id 
                ON user_profiles(session_id)
            """)
            
            connection.commit()
            self.logger.info("Database indexes created successfully")
            
        except Exception as e:
            self.logger.error(f"Error creating indexes: {str(e)}")
            connection.rollback()
            raise
    
    def optimize_queries(self):
        """Optimize database queries with prepared statements and caching"""
        connection = self.get_connection()
        
        # Store frequently used query templates
        self.query_templates = {
            'get_portfolio': """
                SELECT * FROM portfolio_states 
                WHERE session_id = ? 
                ORDER BY updated_at DESC 
                LIMIT 1
            """,
            
            'get_conversations': """
                SELECT * FROM conversation_states 
                WHERE session_id = ? 
                ORDER BY timestamp DESC 
                LIMIT ?
            """,
            
            'get_trading_history': """
                SELECT * FROM trading_history 
                WHERE session_id = ? 
                ORDER BY timestamp DESC 
                LIMIT ?
            """,
            
            'get_backtest_results': """
                SELECT * FROM backtest_results 
                WHERE session_id = ? 
                ORDER BY timestamp DESC 
                LIMIT ?
            """,
            
            'get_user_profile': """
                SELECT * FROM user_profiles 
                WHERE session_id = ? 
                ORDER BY timestamp DESC 
                LIMIT 1
            """
        }
        
        self.logger.info("Database queries optimized with query templates")
    
    def analyze_performance(self) -> Dict[str, Any]:
        """Analyze database performance and provide recommendations"""
        connection = self.get_connection()
        cursor = connection.cursor()
        
        stats = {}
        
        try:
            # Get table sizes
            cursor.execute("""
                SELECT name, sql FROM sqlite_master 
                WHERE type='table'
            """)
            tables = cursor.fetchall()
            
            for table_name, _ in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]
                stats[f"{table_name}_count"] = count
            
            # Get index usage statistics
            cursor.execute("PRAGMA index_list(portfolio_states)")
            portfolio_indexes = cursor.fetchall()
            stats['portfolio_indexes'] = len(portfolio_indexes)
            
            cursor.execute("PRAGMA index_list(conversation_states)")
            conversation_indexes = cursor.fetchall()
            stats['conversation_indexes'] = len(conversation_indexes)
            
            # Get database size
            cursor.execute("PRAGMA page_count")
            page_count = cursor.fetchone()[0]
            
            cursor.execute("PRAGMA page_size")
            page_size = cursor.fetchone()[0]
            
            db_size_mb = (page_count * page_size) / (1024 * 1024)
            stats['database_size_mb'] = round(db_size_mb, 2)
            
            # Get cache hit rate
            cursor.execute("PRAGMA cache_stats")
            cache_stats = cursor.fetchall()
            if cache_stats:
                hits = cache_stats[0][0]
                misses = cache_stats[0][1]
                total = hits + misses
                hit_rate = hits / total if total > 0 else 0
                stats['cache_hit_rate'] = round(hit_rate, 3)
            
            self.logger.info(f"Database performance analysis completed: {stats}")
            return stats
            
        except Exception as e:
            self.logger.error(f"Error analyzing performance: {str(e)}")
            return {}
    
    def vacuum_database(self):
        """Optimize database storage and reclaim space"""
        connection = self.get_connection()
        
        try:
            # Analyze tables for better query planning
            connection.execute("ANALYZE")
            
            # Vacuum database to reclaim space
            connection.execute("VACUUM")
            
            self.logger.info("Database vacuumed and optimized")
            
        except Exception as e:
            self.logger.error(f"Error vacuuming database: {str(e)}")
            raise
    
    def get_query_plan(self, query: str) -> List[Dict]:
        """Get query execution plan for optimization"""
        connection = self.get_connection()
        cursor = connection.cursor()
        
        try:
            cursor.execute(f"EXPLAIN QUERY PLAN {query}")
            plan = cursor.fetchall()
            
            return [
                {
                    'selectid': row[0],
                    'order': row[1],
                    'from': row[2],
                    'detail': row[3]
                }
                for row in plan
            ]
            
        except Exception as e:
            self.logger.error(f"Error getting query plan: {str(e)}")
            return []
    
    def optimize_slow_queries(self, threshold_ms: int = 1000):
        """Identify and optimize slow queries"""
        connection = self.get_connection()
        cursor = connection.cursor()
        
        try:
            # Enable query timing
            cursor.execute("PRAGMA timer=ON")
            
            # Common slow queries to check
            slow_queries = [
                "SELECT * FROM portfolio_states WHERE session_id = ?",
                "SELECT * FROM conversation_states WHERE session_id = ? ORDER BY timestamp DESC",
                "SELECT * FROM trading_history WHERE session_id = ? AND ticker = ?",
                "SELECT * FROM backtest_results WHERE session_id = ? ORDER BY timestamp DESC"
            ]
            
            optimizations = []
            
            for query in slow_queries:
                start_time = datetime.now()
                cursor.execute(query, ('test_session',))
                end_time = datetime.now()
                
                execution_time = (end_time - start_time).total_seconds() * 1000
                
                if execution_time > threshold_ms:
                    plan = self.get_query_plan(query)
                    optimizations.append({
                        'query': query,
                        'execution_time_ms': execution_time,
                        'plan': plan,
                        'recommendation': self._get_optimization_recommendation(plan)
                    })
            
            return optimizations
            
        except Exception as e:
            self.logger.error(f"Error optimizing slow queries: {str(e)}")
            return []
    
    def _get_optimization_recommendation(self, plan: List[Dict]) -> str:
        """Get optimization recommendation based on query plan"""
        if not plan:
            return "No plan available"
        
        # Check for table scans
        for step in plan:
            if 'SCAN TABLE' in step['detail'] and 'USING INDEX' not in step['detail']:
                return "Consider adding an index to avoid table scan"
        
        # Check for sorting operations
        for step in plan:
            if 'SORT' in step['detail']:
                return "Consider adding an index to avoid sorting"
        
        return "Query appears to be optimized"
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            self.connection = None
            self.logger.info("Database connection closed")

# Global database optimizer instance
db_optimizer = None

def initialize_database_optimizer(db_path: str):
    """Initialize global database optimizer"""
    global db_optimizer
    db_optimizer = DatabaseOptimizer(db_path)
    db_optimizer.create_indexes()
    db_optimizer.optimize_queries()
    return db_optimizer 