"""
Security Module for RL Trading Assistant
Implements input validation, rate limiting, and protection against attacks
"""

import time
import hashlib
import logging
from typing import Dict, List, Optional, Tuple
from collections import defaultdict, deque
from datetime import datetime, timedelta
import re
from config import SecurityConfig, Config

class SecurityManager:
    """Comprehensive security management for the trading assistant"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Rate limiting storage
        self.request_history = defaultdict(deque)
        self.failed_attempts = defaultdict(int)
        self.lockout_until = defaultdict(float)
        
        # Security monitoring
        self.suspicious_activities = []
        self.blocked_ips = set()
        
        # AI response validation
        self.response_cache = {}
        self.fact_check_patterns = [
            r'\b\d{1,3}\.\d{1,2}%\b',  # Percentage patterns
            r'\$\d+(?:,\d{3})*(?:\.\d{2})?',  # Price patterns
            r'\b[A-Z]{1,5}\b',  # Ticker patterns
            r'\b\d{4}-\d{2}-\d{2}\b',  # Date patterns
        ]
        
        self.logger.info("Security Manager initialized")

    def validate_input(self, user_input: str, input_type: str = "general") -> Tuple[bool, str]:
        """
        Comprehensive input validation
        
        Args:
            user_input: User provided input
            input_type: Type of input (ticker, price, shares, general)
            
        Returns:
            (is_valid, sanitized_input)
        """
        if not user_input or not isinstance(user_input, str):
            return False, ""
        
        # Check for suspicious patterns
        if SecurityConfig.detect_suspicious_input(user_input):
            self.logger.warning(f"Suspicious input detected: {user_input[:50]}...")
            self.record_suspicious_activity("suspicious_input", user_input)
            return False, ""
        
        # Sanitize input
        sanitized = SecurityConfig.sanitize_input(user_input)
        
        # Type-specific validation
        if input_type == "ticker":
            if not SecurityConfig.validate_ticker(sanitized):
                return False, ""
        elif input_type == "price":
            if not SecurityConfig.validate_price(sanitized):
                return False, ""
        elif input_type == "shares":
            if not SecurityConfig.validate_shares(sanitized):
                return False, ""
        
        return True, sanitized

    def validate_tickers(self, tickers: List[str]) -> Tuple[bool, List[str]]:
        """
        Validate list of tickers against allowed list
        
        Args:
            tickers: List of ticker symbols
            
        Returns:
            (is_valid, valid_tickers)
        """
        if not tickers:
            return False, []
        
        if len(tickers) > Config.MAX_TICKERS_PER_REQUEST:
            self.logger.warning(f"Too many tickers requested: {len(tickers)}")
            return False, []
        
        valid_tickers = []
        for ticker in tickers:
            if SecurityConfig.validate_ticker(ticker) and ticker.upper() in Config.ALLOWED_TICKERS:
                valid_tickers.append(ticker.upper())
            else:
                self.logger.warning(f"Invalid or unauthorized ticker: {ticker}")
        
        return len(valid_tickers) > 0, valid_tickers

    def check_rate_limit(self, user_id: str, request_type: str = "general") -> bool:
        """
        Check if user has exceeded rate limits
        
        Args:
            user_id: User identifier
            request_type: Type of request
            
        Returns:
            True if request is allowed
        """
        current_time = time.time()
        
        # Check if user is locked out
        if current_time < self.lockout_until.get(user_id, 0):
            self.logger.warning(f"User {user_id} is locked out until {self.lockout_until[user_id]}")
            return False
        
        # Get rate limit for request type
        rate_limit = self._get_rate_limit_for_type(request_type)
        
        # Clean old requests
        user_history = self.request_history[user_id]
        while user_history and current_time - user_history[0] > SecurityConfig.RATE_LIMIT_WINDOW:
            user_history.popleft()
        
        # Check if limit exceeded
        if len(user_history) >= rate_limit:
            self.failed_attempts[user_id] += 1
            
            # Implement progressive lockout
            if self.failed_attempts[user_id] >= SecurityConfig.MAX_FAILED_ATTEMPTS:
                lockout_duration = SecurityConfig.LOCKOUT_DURATION * (2 ** (self.failed_attempts[user_id] - SecurityConfig.MAX_FAILED_ATTEMPTS))
                self.lockout_until[user_id] = current_time + lockout_duration
                self.logger.warning(f"User {user_id} locked out for {lockout_duration} seconds")
            
            return False
        
        # Record request
        user_history.append(current_time)
        return True

    def _get_rate_limit_for_type(self, request_type: str) -> int:
        """Get rate limit for specific request type"""
        rate_limits = {
            "general": Config.MAX_REQUESTS_PER_MINUTE,
            "backtest": 10,  # More restrictive for backtesting
            "trade": 30,     # Moderate for trading operations
            "data": 100,     # Higher for data requests
            "admin": 5       # Very restrictive for admin operations
        }
        return rate_limits.get(request_type, Config.MAX_REQUESTS_PER_MINUTE)

    def validate_ai_response(self, response: str, context: Dict) -> Tuple[bool, str]:
        """
        Validate AI response for hallucination and factual accuracy
        
        Args:
            response: AI generated response
            context: Context information for validation
            
        Returns:
            (is_valid, validated_response)
        """
        if not response or not isinstance(response, str):
            return False, ""
        
        # Check response length
        if len(response) > Config.MAX_TOKENS_PER_RESPONSE * 4:  # Rough character estimate
            self.logger.warning("AI response too long")
            return False, ""
        
        # Check for suspicious patterns in response
        if SecurityConfig.detect_suspicious_input(response):
            self.logger.warning("Suspicious patterns in AI response")
            return False, ""
        
        # Validate factual claims against context
        if not self._validate_factual_claims(response, context):
            self.logger.warning("Factual claims in AI response could not be validated")
            return False, ""
        
        # Check for consistency with previous responses
        if not self._check_response_consistency(response, context):
            self.logger.warning("AI response inconsistent with previous responses")
            return False, ""
        
        return True, response

    def _validate_factual_claims(self, response: str, context: Dict) -> bool:
        """Validate factual claims in AI response"""
        # Extract numerical claims
        numbers = re.findall(r'\b\d+(?:\.\d+)?\b', response)
        
        # Extract ticker mentions
        tickers = re.findall(r'\b[A-Z]{1,5}\b', response)
        
        # Basic validation - in production, this would be more sophisticated
        for ticker in tickers:
            if ticker not in Config.ALLOWED_TICKERS:
                return False
        
        return True

    def _check_response_consistency(self, response: str, context: Dict) -> bool:
        """Check if response is consistent with previous responses"""
        # Simple consistency check - in production, this would be more sophisticated
        response_hash = hashlib.md5(response.encode()).hexdigest()
        
        if response_hash in self.response_cache:
            # Check if this is a duplicate response
            return False
        
        # Cache response hash
        self.response_cache[response_hash] = time.time()
        
        # Clean old cache entries
        current_time = time.time()
        self.response_cache = {k: v for k, v in self.response_cache.items() 
                             if current_time - v < 3600}  # 1 hour cache
        
        return True

    def record_suspicious_activity(self, activity_type: str, details: str):
        """Record suspicious activity for monitoring"""
        activity = {
            'type': activity_type,
            'details': details[:200],  # Limit details length
            'timestamp': datetime.now().isoformat(),
            'severity': self._get_severity_level(activity_type)
        }
        
        self.suspicious_activities.append(activity)
        
        # Keep only recent activities
        if len(self.suspicious_activities) > 1000:
            self.suspicious_activities = self.suspicious_activities[-1000:]
        
        self.logger.warning(f"Suspicious activity recorded: {activity_type}")

    def _get_severity_level(self, activity_type: str) -> str:
        """Get severity level for activity type"""
        severity_levels = {
            'suspicious_input': 'medium',
            'rate_limit_exceeded': 'low',
            'invalid_ticker': 'low',
            'ai_hallucination': 'high',
            'brute_force_attempt': 'high',
            'sql_injection_attempt': 'critical',
            'xss_attempt': 'critical'
        }
        return severity_levels.get(activity_type, 'medium')

    def get_security_report(self) -> Dict:
        """Generate security report"""
        current_time = time.time()
        
        return {
            'timestamp': datetime.now().isoformat(),
            'active_lockouts': len([uid for uid, lockout_time in self.lockout_until.items() 
                                  if current_time < lockout_time]),
            'suspicious_activities_count': len(self.suspicious_activities),
            'recent_suspicious_activities': self.suspicious_activities[-10:],
            'rate_limit_violations': sum(self.failed_attempts.values()),
            'blocked_ips_count': len(self.blocked_ips),
            'security_status': self._get_security_status()
        }

    def _get_security_status(self) -> str:
        """Get overall security status"""
        recent_activities = [a for a in self.suspicious_activities 
                           if (datetime.now() - datetime.fromisoformat(a['timestamp'])).seconds < 3600]
        
        critical_count = len([a for a in recent_activities if a['severity'] == 'critical'])
        high_count = len([a for a in recent_activities if a['severity'] == 'high'])
        
        if critical_count > 0:
            return 'CRITICAL'
        elif high_count > 5:
            return 'HIGH'
        elif high_count > 0:
            return 'MEDIUM'
        else:
            return 'LOW'

    def reset_user_security(self, user_id: str):
        """Reset security state for user"""
        if user_id in self.request_history:
            del self.request_history[user_id]
        if user_id in self.failed_attempts:
            del self.failed_attempts[user_id]
        if user_id in self.lockout_until:
            del self.lockout_until[user_id]
        
        self.logger.info(f"Security state reset for user {user_id}")

class InputValidator:
    """Specialized input validation for trading operations"""
    
    @staticmethod
    def validate_trade_input(ticker: str, action: str, shares: str, price: str) -> Tuple[bool, Dict]:
        """Validate trade input parameters"""
        errors = []
        
        # Validate ticker
        if not SecurityConfig.validate_ticker(ticker):
            errors.append("Invalid ticker format")
        
        # Validate action
        if action.lower() not in ['buy', 'sell']:
            errors.append("Invalid action (must be 'buy' or 'sell')")
        
        # Validate shares
        if not SecurityConfig.validate_shares(shares):
            errors.append("Invalid shares format")
        
        # Validate price
        if not SecurityConfig.validate_price(price):
            errors.append("Invalid price format")
        
        if errors:
            return False, {'errors': errors}
        
        return True, {
            'ticker': ticker.upper(),
            'action': action.lower(),
            'shares': float(shares),
            'price': float(price)
        }

    @staticmethod
    def validate_backtest_input(tickers: List[str], start_date: str, end_date: str, 
                               initial_capital: str) -> Tuple[bool, Dict]:
        """Validate backtest input parameters"""
        errors = []
        
        # Validate tickers
        if not tickers or len(tickers) > Config.MAX_TICKERS_PER_REQUEST:
            errors.append(f"Invalid number of tickers (max {Config.MAX_TICKERS_PER_REQUEST})")
        
        for ticker in tickers:
            if not SecurityConfig.validate_ticker(ticker):
                errors.append(f"Invalid ticker: {ticker}")
        
        # Validate dates
        try:
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')
            
            if start_dt >= end_dt:
                errors.append("Start date must be before end date")
            
            if (end_dt - start_dt).days > 2520:  # Max 10 years
                errors.append("Date range too long (max 10 years)")
                
        except ValueError:
            errors.append("Invalid date format (use YYYY-MM-DD)")
        
        # Validate capital
        try:
            capital = float(initial_capital)
            if capital <= 0 or capital > 10000000:  # Max $10M
                errors.append("Invalid initial capital amount")
        except ValueError:
            errors.append("Invalid capital format")
        
        if errors:
            return False, {'errors': errors}
        
        return True, {
            'tickers': [t.upper() for t in tickers],
            'start_date': start_dt,
            'end_date': end_dt,
            'initial_capital': capital
        } 