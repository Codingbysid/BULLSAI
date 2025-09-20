#!/usr/bin/env python3
"""
Monitoring System for AI Trading Platform
Provides Prometheus metrics, health checks, and structured logging
"""

import time
import logging
import json
from datetime import datetime
from typing import Dict, Any, Optional
from flask import Flask, request, jsonify, g
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
import redis
import sqlite3
import os

# Prometheus Metrics
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('http_request_duration_seconds', 'HTTP request duration')
ACTIVE_CONNECTIONS = Gauge('active_connections', 'Number of active connections')
MODEL_ACCURACY = Gauge('model_accuracy', 'AI model accuracy percentage')
TRADE_COUNT = Counter('trades_total', 'Total trades executed', ['type', 'ticker'])
API_ERRORS = Counter('api_errors_total', 'Total API errors', ['endpoint', 'error_type'])

class MonitoringSystem:
    """Main monitoring system"""
    
    def __init__(self, app: Flask):
        self.app = app
        self.logger = self._setup_logger()
        self._register_metrics_endpoints()
        self._register_middleware()
    
    def _setup_logger(self) -> logging.Logger:
        """Setup structured logging"""
        logger = logging.getLogger('trading_monitor')
        logger.setLevel(logging.INFO)
        
        # File handler
        handler = logging.FileHandler('trading_monitor.log')
        handler.setLevel(logging.INFO)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger
    
    def _register_metrics_endpoints(self):
        """Register Prometheus metrics endpoints"""
        
        @self.app.route('/metrics')
        def metrics():
            """Prometheus metrics endpoint"""
            return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}
        
        @self.app.route('/health')
        def monitoring_health_check():
            """Health check endpoint"""
            health_status = self._check_system_health()
            status_code = 200 if health_status['healthy'] else 503
            return jsonify(health_status), status_code
    
    def _register_middleware(self):
        """Register monitoring middleware"""
        
        @self.app.before_request
        def before_request():
            """Before request processing"""
            g.start_time = time.time()
            ACTIVE_CONNECTIONS.inc()
        
        @self.app.after_request
        def after_request(response):
            """After request processing"""
            # Record metrics
            duration = time.time() - g.start_time
            REQUEST_DURATION.observe(duration)
            REQUEST_COUNT.labels(
                method=request.method,
                endpoint=request.endpoint or 'unknown',
                status=response.status_code
            ).inc()
            
            # Log request
            self.logger.info('Request processed', extra={
                'method': request.method,
                'endpoint': request.endpoint,
                'status_code': response.status_code,
                'duration': duration,
                'ip': request.remote_addr
            })
            
            ACTIVE_CONNECTIONS.dec()
            return response
    
    def _check_system_health(self) -> Dict[str, Any]:
        """Check system health"""
        health_status = {
            'healthy': True,
            'timestamp': datetime.utcnow().isoformat(),
            'services': {}
        }
        
        # Check Redis
        try:
            redis_client = redis.Redis(
                host=os.getenv('REDIS_HOST', 'localhost'),
                port=int(os.getenv('REDIS_PORT', 6379)),
                password=os.getenv('REDIS_PASSWORD'),
                socket_timeout=5
            )
            redis_client.ping()
            health_status['services']['redis'] = {'status': 'healthy'}
        except Exception as e:
            health_status['services']['redis'] = {'status': 'unhealthy', 'error': str(e)}
            health_status['healthy'] = False
        
        # Check database
        try:
            db_path = os.getenv('SQLITE_DATABASE_PATH', 'data/trading_assistant.db')
            if os.path.exists(db_path):
                conn = sqlite3.connect(db_path)
                conn.execute('SELECT 1')
                conn.close()
                health_status['services']['database'] = {'status': 'healthy'}
            else:
                health_status['services']['database'] = {'status': 'unhealthy', 'error': 'Database file not found'}
                health_status['healthy'] = False
        except Exception as e:
            health_status['services']['database'] = {'status': 'unhealthy', 'error': str(e)}
            health_status['healthy'] = False
        
        # Check API keys
        api_keys = {
            'alpaca': bool(os.getenv('ALPACA_API_KEY')),
            'news': bool(os.getenv('NEWS_API_KEY')),
            'alpha_vantage': bool(os.getenv('ALPHA_VANTAGE_API_KEY'))
        }
        health_status['services']['api_keys'] = api_keys
        
        return health_status
    
    def record_trade(self, trade_type: str, ticker: str, success: bool = True):
        """Record trade metrics"""
        TRADE_COUNT.labels(type=trade_type, ticker=ticker).inc()
        if not success:
            API_ERRORS.labels(endpoint='trade', error_type='execution_failed').inc()
    
    def record_model_accuracy(self, accuracy: float):
        """Record model accuracy"""
        MODEL_ACCURACY.set(accuracy)
    
    def record_api_error(self, endpoint: str, error_type: str):
        """Record API error"""
        API_ERRORS.labels(endpoint=endpoint, error_type=error_type).inc()

def init_monitoring(app: Flask) -> MonitoringSystem:
    """Initialize monitoring system"""
    return MonitoringSystem(app) 