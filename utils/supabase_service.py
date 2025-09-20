"""
Supabase Service Layer for AI Trading Platform
Handles all database operations with Supabase
"""

import os
import json
import logging
from typing import Dict, List, Any, Optional, Union
from datetime import datetime, timedelta
from decimal import Decimal
import uuid
from supabase import create_client, Client
from supabase.lib.client_options import ClientOptions

logger = logging.getLogger(__name__)

class SupabaseService:
    """Service layer for Supabase database operations"""
    
    def __init__(self):
        """Initialize Supabase client"""
        try:
            supabase_url = os.getenv('SUPABASE_URL')
            supabase_key = os.getenv('SUPABASE_SERVICE_ROLE_KEY')
            
            if not supabase_url or not supabase_key:
                logger.warning("Supabase credentials not found. Using fallback mode.")
                self.client = None
                self.enabled = False
                return
            
            # Initialize Supabase client with service role key for backend operations
            self.client = create_client(
                supabase_url,
                supabase_key,
                options=ClientOptions(
                    schema='public',
                    headers={
                        'X-Client-Info': 'ai-trading-platform-backend'
                    }
                )
            )
            self.enabled = True
            logger.info("Supabase service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Supabase service: {e}")
            self.client = None
            self.enabled = False
    
    def is_enabled(self) -> bool:
        """Check if Supabase service is enabled"""
        return self.enabled and self.client is not None
    
    # User Management
    def get_user_profile(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user profile by user ID"""
        if not self.is_enabled():
            return None
            
        try:
            response = self.client.table('user_profiles').select('*').eq('id', user_id).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            logger.error(f"Error getting user profile: {e}")
            return None
    
    def update_user_profile(self, user_id: str, profile_data: Dict[str, Any]) -> bool:
        """Update user profile"""
        if not self.is_enabled():
            return False
            
        try:
            profile_data['updated_at'] = datetime.now().isoformat()
            response = self.client.table('user_profiles').update(profile_data).eq('id', user_id).execute()
            return len(response.data) > 0
        except Exception as e:
            logger.error(f"Error updating user profile: {e}")
            return False
    
    # Portfolio Management
    def get_user_portfolios(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all portfolios for a user"""
        if not self.is_enabled():
            return []
            
        try:
            response = self.client.table('portfolios').select('*').eq('user_id', user_id).eq('is_active', True).execute()
            return response.data
        except Exception as e:
            logger.error(f"Error getting user portfolios: {e}")
            return []
    
    def get_portfolio(self, portfolio_id: str) -> Optional[Dict[str, Any]]:
        """Get portfolio by ID"""
        if not self.is_enabled():
            return None
            
        try:
            response = self.client.table('portfolios').select('*').eq('id', portfolio_id).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            logger.error(f"Error getting portfolio: {e}")
            return None
    
    def create_portfolio(self, user_id: str, name: str = "Main Portfolio", description: str = None) -> Optional[str]:
        """Create a new portfolio for user"""
        if not self.is_enabled():
            return None
            
        try:
            portfolio_data = {
                'user_id': user_id,
                'name': name,
                'description': description,
                'initial_balance': 10000.00,
                'current_balance': 10000.00
            }
            
            response = self.client.table('portfolios').insert(portfolio_data).execute()
            if response.data:
                return response.data[0]['id']
            return None
        except Exception as e:
            logger.error(f"Error creating portfolio: {e}")
            return None
    
    def update_portfolio(self, portfolio_id: str, portfolio_data: Dict[str, Any]) -> bool:
        """Update portfolio"""
        if not self.is_enabled():
            return False
            
        try:
            portfolio_data['updated_at'] = datetime.now().isoformat()
            response = self.client.table('portfolios').update(portfolio_data).eq('id', portfolio_id).execute()
            return len(response.data) > 0
        except Exception as e:
            logger.error(f"Error updating portfolio: {e}")
            return False
    
    # Portfolio Positions
    def get_portfolio_positions(self, portfolio_id: str) -> List[Dict[str, Any]]:
        """Get all positions for a portfolio"""
        if not self.is_enabled():
            return []
            
        try:
            response = self.client.table('portfolio_positions').select('*').eq('portfolio_id', portfolio_id).execute()
            return response.data
        except Exception as e:
            logger.error(f"Error getting portfolio positions: {e}")
            return []
    
    def get_position(self, portfolio_id: str, ticker: str) -> Optional[Dict[str, Any]]:
        """Get specific position"""
        if not self.is_enabled():
            return None
            
        try:
            response = self.client.table('portfolio_positions').select('*').eq('portfolio_id', portfolio_id).eq('ticker', ticker).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            logger.error(f"Error getting position: {e}")
            return None
    
    def update_position(self, portfolio_id: str, ticker: str, position_data: Dict[str, Any]) -> bool:
        """Update or create position"""
        if not self.is_enabled():
            return False
            
        try:
            position_data['updated_at'] = datetime.now().isoformat()
            
            # Try to update existing position
            response = self.client.table('portfolio_positions').update(position_data).eq('portfolio_id', portfolio_id).eq('ticker', ticker).execute()
            
            if not response.data:
                # Create new position if it doesn't exist
                position_data['portfolio_id'] = portfolio_id
                position_data['ticker'] = ticker
                response = self.client.table('portfolio_positions').insert(position_data).execute()
            
            return len(response.data) > 0
        except Exception as e:
            logger.error(f"Error updating position: {e}")
            return False
    
    def delete_position(self, portfolio_id: str, ticker: str) -> bool:
        """Delete position"""
        if not self.is_enabled():
            return False
            
        try:
            response = self.client.table('portfolio_positions').delete().eq('portfolio_id', portfolio_id).eq('ticker', ticker).execute()
            return True
        except Exception as e:
            logger.error(f"Error deleting position: {e}")
            return False
    
    # Trade Management
    def record_trade(self, trade_data: Dict[str, Any]) -> Optional[str]:
        """Record a new trade"""
        if not self.is_enabled():
            return None
            
        try:
            trade_data['id'] = str(uuid.uuid4())
            trade_data['created_at'] = datetime.now().isoformat()
            
            response = self.client.table('trades').insert(trade_data).execute()
            if response.data:
                return response.data[0]['id']
            return None
        except Exception as e:
            logger.error(f"Error recording trade: {e}")
            return None
    
    def get_trade_history(self, portfolio_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get trade history for portfolio"""
        if not self.is_enabled():
            return []
            
        try:
            response = self.client.table('trades').select('*').eq('portfolio_id', portfolio_id).order('trade_date', desc=True).limit(limit).execute()
            return response.data
        except Exception as e:
            logger.error(f"Error getting trade history: {e}")
            return []
    
    def get_trades_by_ticker(self, portfolio_id: str, ticker: str) -> List[Dict[str, Any]]:
        """Get trades for specific ticker"""
        if not self.is_enabled():
            return []
            
        try:
            response = self.client.table('trades').select('*').eq('portfolio_id', portfolio_id).eq('ticker', ticker).order('trade_date', desc=True).execute()
            return response.data
        except Exception as e:
            logger.error(f"Error getting trades by ticker: {e}")
            return []
    
    # AI Recommendations
    def save_recommendation(self, recommendation_data: Dict[str, Any]) -> Optional[str]:
        """Save AI recommendation"""
        if not self.is_enabled():
            return None
            
        try:
            recommendation_data['id'] = str(uuid.uuid4())
            recommendation_data['created_at'] = datetime.now().isoformat()
            
            response = self.client.table('ai_recommendations').insert(recommendation_data).execute()
            if response.data:
                return response.data[0]['id']
            return None
        except Exception as e:
            logger.error(f"Error saving recommendation: {e}")
            return None
    
    def get_user_recommendations(self, user_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Get recommendations for user"""
        if not self.is_enabled():
            return []
            
        try:
            response = self.client.table('ai_recommendations').select('*').eq('user_id', user_id).eq('is_active', True).order('created_at', desc=True).limit(limit).execute()
            return response.data
        except Exception as e:
            logger.error(f"Error getting user recommendations: {e}")
            return []
    
    def update_recommendation(self, recommendation_id: str, update_data: Dict[str, Any]) -> bool:
        """Update recommendation"""
        if not self.is_enabled():
            return False
            
        try:
            response = self.client.table('ai_recommendations').update(update_data).eq('id', recommendation_id).execute()
            return len(response.data) > 0
        except Exception as e:
            logger.error(f"Error updating recommendation: {e}")
            return False
    
    # Market Data Cache
    def cache_market_data(self, ticker: str, data_type: str, data: Dict[str, Any], expires_in_hours: int = 1) -> bool:
        """Cache market data"""
        if not self.is_enabled():
            return False
            
        try:
            cache_data = {
                'ticker': ticker,
                'data_type': data_type,
                'data': data,
                'expires_at': (datetime.now() + timedelta(hours=expires_in_hours)).isoformat()
            }
            
            # Upsert cache data
            response = self.client.table('market_data_cache').upsert(cache_data, on_conflict='ticker,data_type').execute()
            return len(response.data) > 0
        except Exception as e:
            logger.error(f"Error caching market data: {e}")
            return False
    
    def get_cached_market_data(self, ticker: str, data_type: str) -> Optional[Dict[str, Any]]:
        """Get cached market data"""
        if not self.is_enabled():
            return None
            
        try:
            response = self.client.table('market_data_cache').select('*').eq('ticker', ticker).eq('data_type', data_type).gt('expires_at', datetime.now().isoformat()).execute()
            if response.data:
                return response.data[0]['data']
            return None
        except Exception as e:
            logger.error(f"Error getting cached market data: {e}")
            return None
    
    # User Goals
    def create_user_goal(self, user_id: str, goal_data: Dict[str, Any]) -> Optional[str]:
        """Create user goal"""
        if not self.is_enabled():
            return None
            
        try:
            goal_data['user_id'] = user_id
            goal_data['id'] = str(uuid.uuid4())
            goal_data['created_at'] = datetime.now().isoformat()
            goal_data['updated_at'] = datetime.now().isoformat()
            
            response = self.client.table('user_goals').insert(goal_data).execute()
            if response.data:
                return response.data[0]['id']
            return None
        except Exception as e:
            logger.error(f"Error creating user goal: {e}")
            return None
    
    def get_user_goals(self, user_id: str) -> List[Dict[str, Any]]:
        """Get user goals"""
        if not self.is_enabled():
            return []
            
        try:
            response = self.client.table('user_goals').select('*').eq('user_id', user_id).order('created_at', desc=True).execute()
            return response.data
        except Exception as e:
            logger.error(f"Error getting user goals: {e}")
            return []
    
    def update_user_goal(self, goal_id: str, goal_data: Dict[str, Any]) -> bool:
        """Update user goal"""
        if not self.is_enabled():
            return False
            
        try:
            goal_data['updated_at'] = datetime.now().isoformat()
            response = self.client.table('user_goals').update(goal_data).eq('id', goal_id).execute()
            return len(response.data) > 0
        except Exception as e:
            logger.error(f"Error updating user goal: {e}")
            return False
    
    def delete_user_goal(self, goal_id: str) -> bool:
        """Delete user goal"""
        if not self.is_enabled():
            return False
            
        try:
            response = self.client.table('user_goals').delete().eq('id', goal_id).execute()
            return True
        except Exception as e:
            logger.error(f"Error deleting user goal: {e}")
            return False
    
    # Performance Analytics
    def save_performance_analytics(self, analytics_data: Dict[str, Any]) -> bool:
        """Save performance analytics"""
        if not self.is_enabled():
            return False
            
        try:
            analytics_data['id'] = str(uuid.uuid4())
            analytics_data['created_at'] = datetime.now().isoformat()
            
            response = self.client.table('performance_analytics').upsert(analytics_data, on_conflict='portfolio_id,date').execute()
            return len(response.data) > 0
        except Exception as e:
            logger.error(f"Error saving performance analytics: {e}")
            return False
    
    def get_portfolio_analytics(self, portfolio_id: str, days: int = 30) -> List[Dict[str, Any]]:
        """Get portfolio analytics"""
        if not self.is_enabled():
            return []
            
        try:
            start_date = (datetime.now() - timedelta(days=days)).date().isoformat()
            response = self.client.table('performance_analytics').select('*').eq('portfolio_id', portfolio_id).gte('date', start_date).order('date', desc=True).execute()
            return response.data
        except Exception as e:
            logger.error(f"Error getting portfolio analytics: {e}")
            return []
    
    # AI Model Performance Tracking
    def save_model_performance(self, performance_data: Dict[str, Any]) -> bool:
        """Save AI model performance data"""
        if not self.is_enabled():
            return False
            
        try:
            performance_data['id'] = str(uuid.uuid4())
            performance_data['created_at'] = datetime.now().isoformat()
            
            response = self.client.table('ai_model_performance').insert(performance_data).execute()
            return len(response.data) > 0
        except Exception as e:
            logger.error(f"Error saving model performance: {e}")
            return False
    
    def get_model_performance(self, model_name: str = None, days: int = 30) -> List[Dict[str, Any]]:
        """Get AI model performance data"""
        if not self.is_enabled():
            return []
            
        try:
            start_date = (datetime.now() - timedelta(days=days)).isoformat()
            query = self.client.table('ai_model_performance').select('*').gte('created_at', start_date)
            
            if model_name:
                query = query.eq('model_name', model_name)
            
            response = query.order('created_at', desc=True).execute()
            return response.data
        except Exception as e:
            logger.error(f"Error getting model performance: {e}")
            return []
    
    # User Activity Tracking
    def log_user_activity(self, user_id: str, activity_type: str, description: str = None, metadata: Dict[str, Any] = None) -> bool:
        """Log user activity"""
        if not self.is_enabled():
            return False
            
        try:
            activity_data = {
                'user_id': user_id,
                'activity_type': activity_type,
                'description': description,
                'metadata': metadata or {},
                'created_at': datetime.now().isoformat()
            }
            
            response = self.client.table('user_activity').insert(activity_data).execute()
            return len(response.data) > 0
        except Exception as e:
            logger.error(f"Error logging user activity: {e}")
            return False
    
    def get_user_activity(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get user activity history"""
        if not self.is_enabled():
            return []
            
        try:
            response = self.client.table('user_activity').select('*').eq('user_id', user_id).order('created_at', desc=True).limit(limit).execute()
            return response.data
        except Exception as e:
            logger.error(f"Error getting user activity: {e}")
            return []
    
    # Portfolio Performance Calculation
    def calculate_portfolio_performance(self, portfolio_id: str) -> Optional[Dict[str, Any]]:
        """Calculate portfolio performance using database function"""
        if not self.is_enabled():
            return None
            
        try:
            # Use the database function we created
            response = self.client.rpc('calculate_portfolio_performance', {'portfolio_uuid': portfolio_id}).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            logger.error(f"Error calculating portfolio performance: {e}")
            return None
    
    # Cleanup expired cache data
    def cleanup_expired_cache(self) -> int:
        """Clean up expired market data cache"""
        if not self.is_enabled():
            return 0
            
        try:
            response = self.client.table('market_data_cache').delete().lt('expires_at', datetime.now().isoformat()).execute()
            return len(response.data) if response.data else 0
        except Exception as e:
            logger.error(f"Error cleaning up expired cache: {e}")
            return 0

# Global Supabase service instance
supabase_service = SupabaseService() 