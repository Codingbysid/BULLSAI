"""
Security Integration Module
Ensures all security measures are properly connected and active throughout the application
"""

import asyncio
import logging
from typing import Dict, List, Optional, Tuple, Any
from functools import wraps
import time
import hashlib

from utils.security import SecurityManager
from utils.api_key_validator import APIKeyValidator
from utils.logger import get_logger
from config import Config

class SecurityIntegration:
    """Central security integration for the RL Trading Assistant"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.security_manager = SecurityManager()
        self.api_key_validator = APIKeyValidator()
        self.active_sessions = {}
        self.session_timeouts = {}
        
        # Security monitoring
        self.security_events = []
        self.blocked_users = set()
        
        self.logger.info("Security Integration initialized")
    
    def secure_function(self, rate_limit_type: str = "general", validate_input: bool = True):
        """Decorator to secure functions with rate limiting and input validation"""
        def decorator(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                # Extract user_id from args or kwargs
                user_id = self._extract_user_id(args, kwargs)
                
                # Check rate limiting
                if not self.security_manager.check_rate_limit(user_id, rate_limit_type):
                    raise SecurityException(f"Rate limit exceeded for user {user_id}")
                
                # Validate input if required
                if validate_input:
                    for arg in args:
                        if isinstance(arg, str):
                            is_valid, sanitized = self.security_manager.validate_input(arg)
                            if not is_valid:
                                raise SecurityException(f"Invalid input detected: {arg[:50]}...")
                
                # Execute function
                try:
                    result = await func(*args, **kwargs)
                    
                    # Validate AI response if function returns a response
                    if isinstance(result, str):
                        is_valid, validated_result = self.security_manager.validate_ai_response(
                            result, {'function': func.__name__, 'user_id': user_id}
                        )
                        if not is_valid:
                            self.logger.warning(f"AI response validation failed for {func.__name__}")
                            return "I apologize, but I cannot provide that response due to security validation."
                    
                    return result
                    
                except Exception as e:
                    self.logger.error(f"Security error in {func.__name__}: {str(e)}")
                    self.security_manager.record_suspicious_activity(
                        "function_error", f"{func.__name__}: {str(e)}"
                    )
                    raise
                    
            return wrapper
        return decorator
    
    def secure_trading_function(self, validate_tickers: bool = True):
        """Decorator specifically for trading functions"""
        def decorator(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                user_id = self._extract_user_id(args, kwargs)
                
                # Check rate limiting for trading operations
                if not self.security_manager.check_rate_limit(user_id, "trade"):
                    raise SecurityException(f"Trading rate limit exceeded for user {user_id}")
                
                # Validate tickers if present
                if validate_tickers:
                    tickers = self._extract_tickers(args, kwargs)
                    if tickers:
                        is_valid, valid_tickers = self.security_manager.validate_tickers(tickers)
                        if not is_valid:
                            raise SecurityException(f"Invalid tickers detected: {tickers}")
                
                # Execute function
                try:
                    result = await func(*args, **kwargs)
                    return result
                except Exception as e:
                    self.logger.error(f"Trading security error in {func.__name__}: {str(e)}")
                    self.security_manager.record_suspicious_activity(
                        "trading_error", f"{func.__name__}: {str(e)}"
                    )
                    raise
                    
            return wrapper
        return decorator
    
    def secure_backtest_function(self):
        """Decorator specifically for backtesting functions"""
        def decorator(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                user_id = self._extract_user_id(args, kwargs)
                
                # Check rate limiting for backtesting (more restrictive)
                if not self.security_manager.check_rate_limit(user_id, "backtest"):
                    raise SecurityException(f"Backtest rate limit exceeded for user {user_id}")
                
                # Validate backtest parameters
                tickers = self._extract_tickers(args, kwargs)
                if tickers:
                    is_valid, valid_tickers = self.security_manager.validate_tickers(tickers)
                    if not is_valid:
                        raise SecurityException(f"Invalid tickers for backtest: {tickers}")
                
                # Execute function
                try:
                    result = await func(*args, **kwargs)
                    return result
                except Exception as e:
                    self.logger.error(f"Backtest security error in {func.__name__}: {str(e)}")
                    self.security_manager.record_suspicious_activity(
                        "backtest_error", f"{func.__name__}: {str(e)}"
                    )
                    raise
                    
            return wrapper
        return decorator
    
    def _extract_user_id(self, args, kwargs) -> str:
        """Extract user_id from function arguments"""
        # Try to get user_id from kwargs first
        if 'user_id' in kwargs:
            return str(kwargs['user_id'])
        
        # Try to get session_id as fallback
        if 'session_id' in kwargs:
            return str(kwargs['session_id'])
        
        # Try to get from args (assuming first string arg might be user_id)
        for arg in args:
            if isinstance(arg, str) and len(arg) > 5:  # Likely a user_id/session_id
                return arg
        
        # Default to anonymous user
        return "anonymous"
    
    def _extract_tickers(self, args, kwargs) -> List[str]:
        """Extract ticker symbols from function arguments"""
        tickers = []
        
        # Check kwargs
        if 'ticker' in kwargs:
            tickers.append(kwargs['ticker'])
        if 'tickers' in kwargs:
            if isinstance(kwargs['tickers'], list):
                tickers.extend(kwargs['tickers'])
            else:
                tickers.append(kwargs['tickers'])
        
        # Check args for ticker-like strings
        for arg in args:
            if isinstance(arg, str) and len(arg) <= 5 and arg.isupper():
                tickers.append(arg)
            elif isinstance(arg, list):
                for item in arg:
                    if isinstance(item, str) and len(item) <= 5 and item.isupper():
                        tickers.append(item)
        
        return list(set(tickers))  # Remove duplicates
    
    def validate_api_keys(self, config) -> Dict[str, Dict]:
        """Validate all API keys in configuration"""
        return self.api_key_validator.validate_all_keys(config)
    
    def get_security_report(self) -> Dict[str, Any]:
        """Get comprehensive security report"""
        return {
            'security_manager': self.security_manager.get_security_report(),
            'api_keys': self.api_key_validator.generate_security_report(Config),
            'active_sessions': len(self.active_sessions),
            'blocked_users': len(self.blocked_users),
            'security_events': len(self.security_events),
            'timestamp': time.time()
        }
    
    def monitor_api_usage(self, api_key: str, endpoint: str):
        """Monitor API key usage for anomalies"""
        key_hash = self.api_key_validator.hash_api_key(api_key)
        if self.api_key_validator.detect_suspicious_key_usage(key_hash):
            self.logger.warning(f"Suspicious API usage detected for endpoint: {endpoint}")
            self.security_manager.record_suspicious_activity(
                "suspicious_api_usage", f"endpoint: {endpoint}"
            )
    
    def validate_session(self, session_id: str) -> bool:
        """Validate if session is still active and not blocked"""
        if session_id in self.blocked_users:
            return False
        
        if session_id in self.session_timeouts:
            if time.time() > self.session_timeouts[session_id]:
                del self.session_timeouts[session_id]
                return False
        
        return True
    
    def block_user(self, user_id: str, reason: str = "Security violation"):
        """Block a user from using the system"""
        self.blocked_users.add(user_id)
        self.logger.warning(f"User {user_id} blocked: {reason}")
        self.security_manager.record_suspicious_activity("user_blocked", f"{user_id}: {reason}")

class SecurityException(Exception):
    """Custom exception for security violations"""
    pass

# Global security integration instance
security_integration = SecurityIntegration()

def get_security_integration() -> SecurityIntegration:
    """Get the global security integration instance"""
    return security_integration

# Convenience decorators
def secure_function(rate_limit_type: str = "general", validate_input: bool = True):
    """Convenience decorator for securing functions"""
    return security_integration.secure_function(rate_limit_type, validate_input)

def secure_trading_function(validate_tickers: bool = True):
    """Convenience decorator for securing trading functions"""
    return security_integration.secure_trading_function(validate_tickers)

def secure_backtest_function():
    """Convenience decorator for securing backtest functions"""
    return security_integration.secure_backtest_function() 