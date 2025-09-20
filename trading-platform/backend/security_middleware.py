#!/usr/bin/env python3
"""
Security Middleware for AI Trading Platform
Provides authentication, rate limiting, input validation, and audit logging
"""

import os
import time
import hashlib
import hmac
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Callable
from functools import wraps
from flask import Flask, request, jsonify, g, current_app
from flask_cors import CORS
import redis
import requests
import jwt
from dataclasses import dataclass
from collections import defaultdict, deque
import threading

# Configure logging
logger = logging.getLogger(__name__)

@dataclass
class SecurityConfig:
    """Security configuration settings"""
    # Authentication
    jwt_secret: str
    jwt_expiration_hours: int = 24
    api_key_header: str = 'X-API-Key'
    
    # Rate Limiting
    rate_limit_enabled: bool = True
    max_requests_per_minute: int = 60
    max_requests_per_hour: int = 1000
    rate_limit_window: int = 60  # seconds
    
    # Input Validation
    max_request_size: int = 10 * 1024 * 1024  # 10MB
    allowed_content_types: list = None
    max_tickers_per_request: int = 10
    allowed_tickers: list = None
    
    # Security Headers
    enable_security_headers: bool = True
    enable_cors: bool = True
    cors_origins: list = None
    
    def __post_init__(self):
        if self.allowed_content_types is None:
            self.allowed_content_types = ['application/json', 'text/plain']
        if self.allowed_tickers is None:
            self.allowed_tickers = ['AAPL', 'TSLA', 'GOOGL', 'MSFT', 'AMZN', 'NVDA', 'META']

class RateLimiter:
    """Rate limiting implementation using Redis"""
    
    def __init__(self, redis_client: redis.Redis, config: SecurityConfig):
        self.redis = redis_client
        self.config = config
        self.lock = threading.Lock()
        # Backoff management when Redis is unavailable or errors occur
        self._skip_until_ts = 0.0
        self._backoff_seconds = 1.0
        self._max_backoff_seconds = 60.0
    
    def _get_client_ip(self) -> str:
        """Get client IP address"""
        if request.headers.get('X-Forwarded-For'):
            return request.headers.get('X-Forwarded-For').split(',')[0]
        return request.remote_addr
    
    def _get_user_id(self) -> str:
        """Get user ID from JWT token or API key"""
        auth_header = request.headers.get('Authorization')
        if auth_header and auth_header.startswith('Bearer '):
            try:
                token = auth_header.split(' ')[1]
                payload = jwt.decode(token, self.config.jwt_secret, algorithms=['HS256'])
                return payload.get('user_id', 'anonymous')
            except jwt.InvalidTokenError:
                return 'anonymous'
        
        api_key = request.headers.get(self.config.api_key_header)
        if api_key:
            return f"api_key_{hashlib.md5(api_key.encode()).hexdigest()[:8]}"
        
        return 'anonymous'
    
    def is_rate_limited(self) -> tuple[bool, Dict[str, Any]]:
        """Check if request is rate limited"""
        if not self.config.rate_limit_enabled:
            return False, {}
        # If Redis is not available, skip rate limiting gracefully
        if self.redis is None:
            return False, {}
        # Honor backoff window after an error
        now = time.time()
        if now < self._skip_until_ts:
            return False, {}
        
        client_id = f"{self._get_client_ip()}_{self._get_user_id()}"
        
        # Check per-minute limit
        minute_key = f"rate_limit:minute:{client_id}"
        try:
            minute_count = self.redis.get(minute_key)
        except Exception as e:
            logger.warning(f"Rate limiter Redis error on get minute count: {e}")
            # Exponential backoff before trying again
            self._skip_until_ts = now + self._backoff_seconds
            self._backoff_seconds = min(self._backoff_seconds * 2.0, self._max_backoff_seconds)
            return False, {}
        
        if minute_count and int(minute_count) >= self.config.max_requests_per_minute:
            return True, {
                'limit_type': 'minute',
                'limit': self.config.max_requests_per_minute,
                'reset_time': self.redis.ttl(minute_key)
            }
        
        # Check per-hour limit
        hour_key = f"rate_limit:hour:{client_id}"
        try:
            hour_count = self.redis.get(hour_key)
        except Exception as e:
            logger.warning(f"Rate limiter Redis error on get hour count: {e}")
            self._skip_until_ts = now + self._backoff_seconds
            self._backoff_seconds = min(self._backoff_seconds * 2.0, self._max_backoff_seconds)
            return False, {}
        
        if hour_count and int(hour_count) >= self.config.max_requests_per_hour:
            return True, {
                'limit_type': 'hour',
                'limit': self.config.max_requests_per_hour,
                'reset_time': self.redis.ttl(hour_key)
            }
        
        # Increment counters
        try:
            pipe = self.redis.pipeline()
            pipe.incr(minute_key)
            pipe.expire(minute_key, 60)
            pipe.incr(hour_key)
            pipe.expire(hour_key, 3600)
            pipe.execute()
            # Reset backoff on success
            self._backoff_seconds = 1.0
        except Exception as e:
            logger.warning(f"Rate limiter Redis error on increment: {e}")
            self._skip_until_ts = now + self._backoff_seconds
            self._backoff_seconds = min(self._backoff_seconds * 2.0, self._max_backoff_seconds)
            return False, {}
        
        return False, {}

class InputValidator:
    """Input validation and sanitization"""
    
    def __init__(self, config: SecurityConfig):
        self.config = config
    
    def validate_ticker(self, ticker: str) -> bool:
        """Validate stock ticker"""
        if not ticker or not isinstance(ticker, str):
            return False
        
        ticker = ticker.upper().strip()
        return ticker in self.config.allowed_tickers
    
    def validate_tickers_list(self, tickers: list) -> tuple[bool, str]:
        """Validate list of tickers"""
        if not isinstance(tickers, list):
            return False, "Tickers must be a list"
        
        if len(tickers) > self.config.max_tickers_per_request:
            return False, f"Maximum {self.config.max_tickers_per_request} tickers allowed"
        
        for ticker in tickers:
            if not self.validate_ticker(ticker):
                return False, f"Invalid ticker: {ticker}"
        
        return True, ""
    
    def validate_json_payload(self, data: Dict[str, Any]) -> tuple[bool, str]:
        """Validate JSON payload structure and content"""
        if not isinstance(data, dict):
            return False, "Payload must be a JSON object"
        
        # Check for suspicious patterns
        suspicious_patterns = [
            '<script>', 'javascript:', 'data:text/html',
            'eval(', 'document.cookie', 'localStorage'
        ]
        
        payload_str = json.dumps(data, default=str).lower()
        for pattern in suspicious_patterns:
            if pattern in payload_str:
                return False, f"Suspicious content detected: {pattern}"
        
        return True, ""
    
    def sanitize_string(self, value: str) -> str:
        """Sanitize string input"""
        if not isinstance(value, str):
            return ""
        
        # Remove potentially dangerous characters
        dangerous_chars = ['<', '>', '"', "'", '&', ';']
        for char in dangerous_chars:
            value = value.replace(char, '')
        
        return value.strip()

class AuditLogger:
    """Audit logging for security events"""
    
    def __init__(self, log_file: str = 'audit.log'):
        self.log_file = log_file
        self.logger = logging.getLogger('audit')
        self.logger.setLevel(logging.INFO)
        
        # Create file handler
        handler = logging.FileHandler(log_file)
        handler.setLevel(logging.INFO)
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
    
    def log_security_event(self, event_type: str, details: Dict[str, Any]):
        """Log security event"""
        log_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'event_type': event_type,
            'ip_address': request.remote_addr,
            'user_agent': request.headers.get('User-Agent', ''),
            'endpoint': request.endpoint,
            'method': request.method,
            'details': details
        }
        
        self.logger.info(f"SECURITY_EVENT: {json.dumps(log_entry)}")
    
    def log_rate_limit_violation(self, client_id: str, limit_info: Dict[str, Any]):
        """Log rate limit violation"""
        self.log_security_event('rate_limit_violation', {
            'client_id': client_id,
            'limit_info': limit_info
        })
    
    def log_authentication_failure(self, reason: str):
        """Log authentication failure"""
        self.log_security_event('authentication_failure', {
            'reason': reason,
            'headers': dict(request.headers)
        })
    
    def log_input_validation_failure(self, field: str, value: str, reason: str):
        """Log input validation failure"""
        self.log_security_event('input_validation_failure', {
            'field': field,
            'value': value,
            'reason': reason
        })

class SecurityMiddleware:
    """Main security middleware class"""
    
    def __init__(self, app: Flask, config: SecurityConfig):
        self.app = app
        self.config = config
        
        # Initialize components
        self.rate_limiter = RateLimiter(self._get_redis_client(), config)
        self.input_validator = InputValidator(config)
        self.audit_logger = AuditLogger()
        
        # Register middleware
        self._register_middleware()
    
    def _get_redis_client(self) -> redis.Redis:
        """Get Redis client for rate limiting"""
        try:
            return redis.Redis(
                host=os.getenv('REDIS_HOST', 'localhost'),
                port=int(os.getenv('REDIS_PORT', 6379)),
                password=os.getenv('REDIS_PASSWORD'),
                decode_responses=True
            )
        except Exception as e:
            logger.warning(f"Redis not available for rate limiting: {e}")
            return None
    
    def _register_middleware(self):
        """Register security middleware with Flask app"""
        
        @self.app.before_request
        def security_middleware():
            """Main security middleware"""
            # Add security headers
            if self.config.enable_security_headers:
                self._add_security_headers()
            
            # Check rate limiting
            is_limited, limit_info = self.rate_limiter.is_rate_limited()
            if is_limited:
                self.audit_logger.log_rate_limit_violation(
                    f"{request.remote_addr}_{self.rate_limiter._get_user_id()}",
                    limit_info
                )
                return jsonify({
                    'error': 'Rate limit exceeded',
                    'details': limit_info
                }), 429
            
            # Validate request size
            if request.content_length and request.content_length > self.config.max_request_size:
                return jsonify({'error': 'Request too large'}), 413
            
            # Store request start time for performance tracking
            g.request_start_time = time.time()
        
        @self.app.after_request
        def after_request(response):
            """After request processing"""
            # Add security headers to response
            if self.config.enable_security_headers:
                response.headers['X-Content-Type-Options'] = 'nosniff'
                response.headers['X-Frame-Options'] = 'DENY'
                response.headers['X-XSS-Protection'] = '1; mode=block'
                response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
                response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'"
            
            # Log request performance
            if hasattr(g, 'request_start_time'):
                duration = time.time() - g.request_start_time
                logger.info(f"Request to {request.endpoint} took {duration:.3f}s")
            
            return response
    
    def _add_security_headers(self):
        """Add security headers to response"""
        # Security headers will be added in after_request middleware
        # This method is kept for compatibility but doesn't modify request headers
        pass

def require_auth(f: Callable) -> Callable:
    """Decorator to require authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        
        if not auth_header or not auth_header.startswith('Bearer '):
            current_app.security_middleware.audit_logger.log_authentication_failure(
                'Missing or invalid Authorization header'
            )
            return jsonify({'error': 'Authentication required'}), 401
        
        try:
            token = auth_header.split(' ')[1]
            # Prefer validating Supabase JWT via Auth endpoint when configured
            supabase_url = os.getenv('SUPABASE_URL')
            supabase_anon_key = os.getenv('SUPABASE_ANON_KEY') or os.getenv('NEXT_PUBLIC_SUPABASE_ANON_KEY')
            if supabase_url and supabase_anon_key:
                try:
                    resp = requests.get(
                        f"{supabase_url.rstrip('/')}/auth/v1/user",
                        headers={
                            'apikey': supabase_anon_key,
                            'Authorization': f"Bearer {token}"
                        },
                        timeout=5
                    )
                    if resp.status_code == 200:
                        user = resp.json() or {}
                        # Standardize shape
                        g.current_user = {
                            'id': user.get('id') or user.get('sub') or 'unknown',
                            'email': user.get('email'),
                            'provider': 'supabase',
                            'raw': user
                        }
                        return f(*args, **kwargs)
                    else:
                        current_app.security_middleware.audit_logger.log_authentication_failure(
                            f"Supabase token validation failed: {resp.status_code}"
                        )
                except Exception as e:
                    logger.warning(f"Supabase validation error: {e}")
            # Fallback to local JWT validation if configured
            try:
                payload = jwt.decode(
                    token,
                    current_app.security_middleware.config.jwt_secret,
                    algorithms=['HS256']
                )
                user_id = payload.get('user_id') or payload.get('sub') or 'unknown'
                g.current_user = {
                    'id': user_id,
                    'email': payload.get('email'),
                    'provider': 'jwt',
                    'raw': payload
                }
                return f(*args, **kwargs)
            except jwt.ExpiredSignatureError:
                current_app.security_middleware.audit_logger.log_authentication_failure(
                    'Token expired'
                )
                return jsonify({'error': 'Token expired'}), 401
            except jwt.InvalidTokenError:
                current_app.security_middleware.audit_logger.log_authentication_failure(
                    'Invalid token'
                )
                return jsonify({'error': 'Invalid token'}), 401
        except Exception as e:
            current_app.security_middleware.audit_logger.log_authentication_failure(
                f"Auth validation error: {e}"
            )
            return jsonify({'error': 'Authentication validation failed'}), 401
    
    return decorated_function

def validate_input(validator_func: Callable) -> Callable:
    """Decorator to validate input using a custom validator function"""
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                # Validate request data
                if request.is_json:
                    data = request.get_json()
                    is_valid, error_msg = validator_func(data)
                    if not is_valid:
                        current_app.security_middleware.audit_logger.log_input_validation_failure(
                            'request_body', str(data), error_msg
                        )
                        return jsonify({'error': f'Invalid input: {error_msg}'}), 400
                
                # Validate URL parameters
                for param, value in request.args.items():
                    if param == 'ticker':
                        if not current_app.security_middleware.input_validator.validate_ticker(value):
                            current_app.security_middleware.audit_logger.log_input_validation_failure(
                                'ticker', value, 'Invalid ticker symbol'
                            )
                            return jsonify({'error': f'Invalid ticker: {value}'}), 400
                
                return f(*args, **kwargs)
            except Exception as e:
                current_app.security_middleware.audit_logger.log_security_event(
                    'validation_error', {'error': str(e)}
                )
                return jsonify({'error': 'Input validation failed'}), 400
        
        return decorated_function
    return decorator

def init_security(app: Flask, config: SecurityConfig):
    """Initialize security middleware"""
    app.security_middleware = SecurityMiddleware(app, config)
    return app.security_middleware 