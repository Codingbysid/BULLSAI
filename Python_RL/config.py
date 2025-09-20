"""
Configuration Management with Security Best Practices
Uses environment variables for sensitive data and implements security measures
"""

import os
from typing import Dict, Optional, Tuple, List
from dotenv import load_dotenv
import logging

# Load environment variables from .env file
load_dotenv()

class Config:
    """Secure configuration management with environment variables"""
    
    # API Configuration - Load from environment variables ONLY
    ALPACA_API_KEY = os.getenv('ALPACA_API_KEY')
    ALPACA_SECRET_KEY = os.getenv('ALPACA_SECRET_KEY')
    ALPACA_BASE_URL = os.getenv('ALPACA_BASE_URL', 'https://paper-api.alpaca.markets')
    
    NEWS_API_KEY = os.getenv('NEWS_API_KEY')
    ALPHA_VANTAGE_API_KEY = os.getenv('ALPHA_VANTAGE_API_KEY')
    
    # FactSet Configuration
    FACTSET_USERNAME = os.getenv('FACTSET_USERNAME')
    FACTSET_CLIENT_ID = os.getenv('FACTSET_CLIENT_ID')
    FACTSET_JWK_KID = os.getenv('FACTSET_JWK_KID')
    FACTSET_API_KEY = os.getenv('FACTSET_API_KEY')
    FACTSET_BASE_URL = os.getenv('FACTSET_BASE_URL', 'https://api.factset.com')
    
    # Google Gemini API
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    
    # Security Configuration
    MAX_REQUESTS_PER_MINUTE = int(os.getenv('MAX_REQUESTS_PER_MINUTE', '60'))
    MAX_CONVERSATION_LENGTH = int(os.getenv('MAX_CONVERSATION_LENGTH', '1000'))
    SESSION_TIMEOUT_MINUTES = int(os.getenv('SESSION_TIMEOUT_MINUTES', '30'))
    
    # Rate Limiting
    RATE_LIMIT_ENABLED = os.getenv('RATE_LIMIT_ENABLED', 'true').lower() == 'true'
    
    # Input Validation
    ALLOWED_TICKERS = set(os.getenv('ALLOWED_TICKERS', 'AAPL,TSLA,GOOGL,MSFT,AMZN,NVDA,META,BRK.A,UNH,JNJ').split(','))
    MAX_TICKERS_PER_REQUEST = int(os.getenv('MAX_TICKERS_PER_REQUEST', '10'))
    
    # AI Security
    MAX_TOKENS_PER_RESPONSE = int(os.getenv('MAX_TOKENS_PER_RESPONSE', '1000'))
    TEMPERATURE_LIMIT = float(os.getenv('TEMPERATURE_LIMIT', '0.7'))
    
    # Database Configuration
    SQLITE_DATABASE_PATH = os.getenv('SQLITE_DATABASE_PATH', 'data/trading_assistant.db')
    
    # Redis Configuration (REQUIRED for hybrid state management)
    REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
    REDIS_PORT = int(os.getenv('REDIS_PORT', '6379'))
    REDIS_DB = int(os.getenv('REDIS_DB', '0'))
    REDIS_PASSWORD = os.getenv('REDIS_PASSWORD')  # Optional - only set if Redis requires authentication
    REDIS_TIMEOUT = int(os.getenv('REDIS_TIMEOUT', '5'))  # Connection timeout in seconds
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'rl_trading_assistant.log')
    
    @classmethod
    def validate_config(cls) -> Tuple[List[str], List[str]]:
        """Validate that all required configuration is present"""
        required_vars = [
            'ALPACA_API_KEY',
            'ALPACA_SECRET_KEY'
        ]
        
        missing_vars = []
        warnings = []
        
        for var in required_vars:
            if not getattr(cls, var):
                missing_vars.append(var)
        
        # Check optional APIs and add warnings
        if not cls.NEWS_API_KEY:
            warnings.append('News API key not configured - sentiment analysis limited')
        if not cls.ALPHA_VANTAGE_API_KEY:
            warnings.append('Alpha Vantage API key not configured - additional data limited')
        if not cls.GEMINI_API_KEY:
            warnings.append('Google Gemini API key not configured - advanced NLP limited')
        if not cls.FACTSET_API_KEY:
            warnings.append('FactSet API key not configured - risk analytics limited')
        
        if missing_vars:
            logging.error(f"Missing required environment variables: {missing_vars}")
            logging.error("Please set these in your .env file")
        
        return missing_vars, warnings
    
    @classmethod
    def get_config_dict(cls) -> Dict:
        """Get configuration as dictionary (excluding sensitive data)"""
        return {
            'alpaca_base_url': cls.ALPACA_BASE_URL,
            'factset_base_url': cls.FACTSET_BASE_URL,
            'max_requests_per_minute': cls.MAX_REQUESTS_PER_MINUTE,
            'max_conversation_length': cls.MAX_CONVERSATION_LENGTH,
            'session_timeout_minutes': cls.SESSION_TIMEOUT_MINUTES,
            'rate_limit_enabled': cls.RATE_LIMIT_ENABLED,
            'allowed_tickers': list(cls.ALLOWED_TICKERS),
            'max_tickers_per_request': cls.MAX_TICKERS_PER_REQUEST,
            'max_tokens_per_response': cls.MAX_TOKENS_PER_RESPONSE,
            'temperature_limit': cls.TEMPERATURE_LIMIT,
            'sqlite_database_path': cls.SQLITE_DATABASE_PATH,
            'redis_host': cls.REDIS_HOST,
            'redis_port': cls.REDIS_PORT,
            'redis_db': cls.REDIS_DB,
            'redis_password': '***' if cls.REDIS_PASSWORD else None,
            'redis_timeout': cls.REDIS_TIMEOUT,
            'log_level': cls.LOG_LEVEL,
            'log_file': cls.LOG_FILE
        }
    
    @classmethod
    def get_api_keys(cls) -> Dict:
        """Get API keys (for internal use only)"""
        return {
            'alpaca_api_key': cls.ALPACA_API_KEY,
            'alpaca_secret_key': cls.ALPACA_SECRET_KEY,
            'news_api_key': cls.NEWS_API_KEY,
            'alpha_vantage_api_key': cls.ALPHA_VANTAGE_API_KEY,
            'factset_username': cls.FACTSET_USERNAME,
            'factset_api_key': cls.FACTSET_API_KEY,
            'gemini_api_key': cls.GEMINI_API_KEY
        }
    
    @classmethod
    def print_config_summary(cls):
        """Print a summary of the current configuration (excluding sensitive data)"""
        print("🔧 Configuration Summary:")
        print("=" * 40)
        
        # Check required API keys
        missing_keys, warnings = cls.validate_config()
        
        print(f"📈 Alpaca API: {'✅ Configured' if cls.ALPACA_API_KEY else '❌ Not configured'}")
        print(f"📰 News API: {'✅ Configured' if cls.NEWS_API_KEY else '❌ Not configured'}")
        print(f"📊 Alpha Vantage API: {'✅ Configured' if cls.ALPHA_VANTAGE_API_KEY else '❌ Not configured'}")
        print(f"🤖 Google Gemini API: {'✅ Configured' if cls.GEMINI_API_KEY else '❌ Not configured'}")
        print(f"🏢 FactSet API: {'✅ Configured' if cls.FACTSET_API_KEY else '❌ Not configured'}")
        
        print(f"\n🗄️ Storage Configuration:")
        print(f"   Redis Host: {cls.REDIS_HOST}:{cls.REDIS_PORT}")
        print(f"   SQLite Database: {cls.SQLITE_DATABASE_PATH}")
        
        print(f"\n⚙️ Security Settings:")
        print(f"   Rate Limiting: {'✅ Enabled' if cls.RATE_LIMIT_ENABLED else '❌ Disabled'}")
        print(f"   Max Requests/Min: {cls.MAX_REQUESTS_PER_MINUTE}")
        print(f"   Allowed Tickers: {len(cls.ALLOWED_TICKERS)} symbols")
        
        if warnings:
            print(f"\n⚠️ Warnings:")
            for warning in warnings:
                print(f"   {warning}")
        
        if missing_keys:
            print(f"\n🔑 Missing Required API Keys:")
            for key in missing_keys:
                print(f"   {key}")
            print(f"\n💡 See env.example for setup instructions")

class SecurityConfig:
    """Security configuration and validation"""
    
    # Input sanitization patterns
    TICKER_PATTERN = r'^[A-Z]{1,5}$'
    PRICE_PATTERN = r'^\d+(\.\d{1,2})?$'
    SHARES_PATTERN = r'^\d+(\.\d{1,4})?$'
    
    # Suspicious patterns to detect
    SUSPICIOUS_PATTERNS = [
        r'(?:password|secret|key|token)\s*[:=]\s*\w+',
        r'(?:api|access)\s*(?:key|token)\s*[:=]\s*\w+',
        r'(?:admin|root|sudo)\s*\w*',
        r'(?:delete|drop|truncate)\s+(?:table|database)',
        r'(?:union|select|insert|update|delete)\s+.*',
        r'(?:<script|javascript:|vbscript:)',
        r'(?:eval\(|exec\(|system\()',
    ]
    
    # Rate limiting configuration
    RATE_LIMIT_WINDOW = 60  # seconds
    MAX_REQUESTS_PER_WINDOW = 100
    MAX_FAILED_ATTEMPTS = 5
    LOCKOUT_DURATION = 300  # seconds
    
    @classmethod
    def validate_ticker(cls, ticker: str) -> bool:
        """Validate stock ticker format"""
        import re
        if not ticker or not isinstance(ticker, str):
            return False
        return bool(re.match(cls.TICKER_PATTERN, ticker.upper()))
    
    @classmethod
    def validate_price(cls, price: str) -> bool:
        """Validate price format"""
        import re
        if not price or not isinstance(price, str):
            return False
        return bool(re.match(cls.PRICE_PATTERN, price))
    
    @classmethod
    def validate_shares(cls, shares: str) -> bool:
        """Validate shares format"""
        import re
        if not shares or not isinstance(shares, str):
            return False
        return bool(re.match(cls.SHARES_PATTERN, shares))
    
    @classmethod
    def detect_suspicious_input(cls, text: str) -> bool:
        """Detect potentially malicious input"""
        import re
        if not text or not isinstance(text, str):
            return False
        
        text_lower = text.lower()
        for pattern in cls.SUSPICIOUS_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True
        return False
    
    @classmethod
    def sanitize_input(cls, text: str) -> str:
        """Sanitize user input"""
        if not text or not isinstance(text, str):
            return ""
        
        # Remove potentially dangerous characters
        import re
        text = re.sub(r'[<>"\']', '', text)
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text[:1000]  # Limit length
