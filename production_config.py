"""
Phase 4: Production Configuration
"""
import os
from typing import Dict, Any, Optional

class ProductionConfig:
    """Production configuration settings"""
    
    # Server Configuration
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('API_PORT', 8080))
    WORKERS = int(os.getenv('WORKERS', 4))
    DEBUG = False
    
    # Database Configuration
    DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://postgres:trading123@localhost:5432/trading_db')
    
    # Redis Configuration
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379')
    REDIS_CACHE_TTL = int(os.getenv('REDIS_CACHE_TTL', 300))  # 5 minutes
    
    # API Keys
    NEWS_API_KEY = os.getenv('NEWS_API_KEY')
    FACTSET_API_KEY = os.getenv('FACTSET_API_KEY')
    ALPHA_VANTAGE_API_KEY = os.getenv('ALPHA_VANTAGE_API_KEY')
    COINAPI_KEY = os.getenv('COINAPI_KEY')
    
    # Security
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-here')
    JWT_SECRET = os.getenv('JWT_SECRET', 'your-jwt-secret-here')
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*').split(',')
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    LOG_FILE = os.getenv('LOG_FILE', '/app/logs/trading-api.log')
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS = int(os.getenv('RATE_LIMIT_REQUESTS', 100))
    RATE_LIMIT_WINDOW = int(os.getenv('RATE_LIMIT_WINDOW', 60))  # seconds
    
    # Model Configuration
    MODEL_CACHE_TTL = int(os.getenv('MODEL_CACHE_TTL', 3600))  # 1 hour
    MAX_CONCURRENT_REQUESTS = int(os.getenv('MAX_CONCURRENT_REQUESTS', 10))
    
    # Monitoring
    PROMETHEUS_ENABLED = os.getenv('PROMETHEUS_ENABLED', 'true').lower() == 'true'
    METRICS_PORT = int(os.getenv('METRICS_PORT', 8081))
    
    # Performance
    ASYNC_TIMEOUT = int(os.getenv('ASYNC_TIMEOUT', 30))
    MAX_RETRIES = int(os.getenv('MAX_RETRIES', 3))
    RETRY_DELAY = float(os.getenv('RETRY_DELAY', 1.0))
    
    # Feature Flags
    ENABLE_CRYPTO_TRADING = os.getenv('ENABLE_CRYPTO_TRADING', 'true').lower() == 'true'
    ENABLE_OPTIONS_ANALYSIS = os.getenv('ENABLE_OPTIONS_ANALYSIS', 'true').lower() == 'true'
    ENABLE_SECTOR_ANALYSIS = os.getenv('ENABLE_SECTOR_ANALYSIS', 'true').lower() == 'true'
    ENABLE_REAL_TIME_DATA = os.getenv('ENABLE_REAL_TIME_DATA', 'false').lower() == 'true'
    
    @classmethod
    def get_gunicorn_config(cls) -> Dict[str, Any]:
        """Get Gunicorn configuration"""
        return {
            'bind': f'{cls.HOST}:{cls.PORT}',
            'workers': cls.WORKERS,
            'worker_class': 'uvicorn.workers.UvicornWorker',
            'worker_connections': 1000,
            'max_requests': 1000,
            'max_requests_jitter': 50,
            'timeout': 30,
            'keepalive': 2,
            'preload_app': True,
            'access_log': '-',
            'error_log': '-',
            'log_level': cls.LOG_LEVEL.lower(),
            'capture_output': True,
            'enable_stdio_inheritance': True
        }
    
    @classmethod
    def validate_config(cls) -> Dict[str, Any]:
        """Validate production configuration"""
        errors = []
        warnings = []
        
        # Check required API keys
        if not cls.NEWS_API_KEY:
            warnings.append("NEWS_API_KEY not set - using mock data")
        
        if not cls.FACTSET_API_KEY:
            warnings.append("FACTSET_API_KEY not set - using mock data")
        
        if not cls.ALPHA_VANTAGE_API_KEY:
            warnings.append("ALPHA_VANTAGE_API_KEY not set - limited stock data")
        
        if not cls.COINAPI_KEY:
            warnings.append("COINAPI_KEY not set - using mock crypto data")
        
        # Check database connection
        if 'localhost' in cls.DATABASE_URL:
            warnings.append("Database URL points to localhost - may not work in containers")
        
        # Check Redis connection
        if 'localhost' in cls.REDIS_URL:
            warnings.append("Redis URL points to localhost - may not work in containers")
        
        # Security checks
        if cls.SECRET_KEY == 'your-secret-key-here':
            errors.append("SECRET_KEY must be changed from default value")
        
        if cls.JWT_SECRET == 'your-jwt-secret-here':
            errors.append("JWT_SECRET must be changed from default value")
        
        return {
            'errors': errors,
            'warnings': warnings,
            'status': 'valid' if not errors else 'invalid'
        }

# Environment-specific configurations
class DevelopmentConfig(ProductionConfig):
    """Development configuration"""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'
    WORKERS = 1

class StagingConfig(ProductionConfig):
    """Staging configuration"""
    DEBUG = False
    LOG_LEVEL = 'INFO'
    WORKERS = 2

class TestingConfig(ProductionConfig):
    """Testing configuration"""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'
    WORKERS = 1
    DATABASE_URL = 'sqlite:///test.db'
    REDIS_URL = 'redis://localhost:6379/1'

# Configuration factory
CONFIG_MAP = {
    'development': DevelopmentConfig,
    'staging': StagingConfig,
    'production': ProductionConfig,
    'testing': TestingConfig
}

def get_config(env: Optional[str] = None) -> ProductionConfig:
    """Get configuration based on environment"""
    if env is None:
        env = os.getenv('ENVIRONMENT', 'development') or 'development'
    
    config_class = CONFIG_MAP.get(env, ProductionConfig)
    return config_class()

# Default configuration instance
config = get_config() 