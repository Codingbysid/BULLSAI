"""
Connection Pool Manager for API Calls
Implements connection pooling, circuit breakers, and retry mechanisms for external APIs
"""

import asyncio
import aiohttp
import time
import logging
from typing import Dict, Optional, Any, Callable
from dataclasses import dataclass
from enum import Enum
import random
from contextlib import asynccontextmanager

from utils.logger import get_logger

class CircuitState(Enum):
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Circuit is open (failing)
    HALF_OPEN = "half_open"  # Testing if service is back

@dataclass
class CircuitBreakerConfig:
    failure_threshold: int = 5
    recovery_timeout: float = 60.0  # seconds
    expected_exception: type = Exception
    monitor_interval: float = 10.0  # seconds

@dataclass
class RetryConfig:
    max_retries: int = 3
    base_delay: float = 1.0  # seconds
    max_delay: float = 60.0  # seconds
    exponential_base: float = 2.0
    jitter: bool = True

class CircuitBreaker:
    """Circuit breaker pattern implementation for API calls"""
    
    def __init__(self, name: str, config: CircuitBreakerConfig):
        self.name = name
        self.config = config
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time = 0
        self.logger = get_logger(f"{__name__}.{name}")
    
    def can_execute(self) -> bool:
        """Check if the circuit breaker allows execution"""
        if self.state == CircuitState.CLOSED:
            return True
        
        if self.state == CircuitState.OPEN:
            if time.time() - self.last_failure_time >= self.config.recovery_timeout:
                self.state = CircuitState.HALF_OPEN
                self.logger.info(f"Circuit {self.name} transitioning to HALF_OPEN")
                return True
            return False
        
        return True  # HALF_OPEN allows one attempt
    
    def on_success(self):
        """Handle successful execution"""
        if self.state == CircuitState.HALF_OPEN:
            self.state = CircuitState.CLOSED
            self.failure_count = 0
            self.logger.info(f"Circuit {self.name} reset to CLOSED")
    
    def on_failure(self):
        """Handle failed execution"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.state == CircuitState.HALF_OPEN:
            self.state = CircuitState.OPEN
            self.logger.warning(f"Circuit {self.name} opened again after HALF_OPEN failure")
        elif self.failure_count >= self.config.failure_threshold:
            self.state = CircuitState.OPEN
            self.logger.error(f"Circuit {self.name} opened after {self.failure_count} failures")

class ConnectionPool:
    """Connection pool manager for API calls with circuit breakers and retry logic"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.session: Optional[aiohttp.ClientSession] = None
        self.circuit_breakers: Dict[str, CircuitBreaker] = {}
        self.retry_configs: Dict[str, RetryConfig] = {}
        self._lock = asyncio.Lock()
    
    async def get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session with connection pooling"""
        if self.session is None or self.session.closed:
            connector = aiohttp.TCPConnector(
                limit=100,  # Total connection pool size
                limit_per_host=30,  # Connections per host
                ttl_dns_cache=300,  # DNS cache TTL
                use_dns_cache=True,
                keepalive_timeout=30,
                enable_cleanup_closed=True
            )
            
            timeout = aiohttp.ClientTimeout(
                total=30,
                connect=10,
                sock_read=30
            )
            
            self.session = aiohttp.ClientSession(
                connector=connector,
                timeout=timeout,
                headers={
                    'User-Agent': 'RL-Trading-Assistant/1.0'
                }
            )
            self.logger.info("Created new aiohttp session with connection pooling")
        
        return self.session
    
    def add_circuit_breaker(self, name: str, config: CircuitBreakerConfig):
        """Add a circuit breaker for an API endpoint"""
        self.circuit_breakers[name] = CircuitBreaker(name, config)
        self.logger.info(f"Added circuit breaker for {name}")
    
    def add_retry_config(self, name: str, config: RetryConfig):
        """Add retry configuration for an API endpoint"""
        self.retry_configs[name] = config
        self.logger.info(f"Added retry config for {name}")
    
    async def execute_with_retry(
        self,
        name: str,
        func: Callable,
        *args,
        **kwargs
    ) -> Any:
        """Execute function with circuit breaker and retry logic"""
        
        # Get circuit breaker and retry config
        circuit_breaker = self.circuit_breakers.get(name)
        retry_config = self.retry_configs.get(name, RetryConfig())
        
        # Check circuit breaker
        if circuit_breaker and not circuit_breaker.can_execute():
            raise Exception(f"Circuit breaker {name} is OPEN")
        
        # Execute with retry logic
        last_exception = None
        for attempt in range(retry_config.max_retries + 1):
            try:
                result = await func(*args, **kwargs)
                
                # Mark success in circuit breaker
                if circuit_breaker:
                    circuit_breaker.on_success()
                
                return result
                
            except Exception as e:
                last_exception = e
                
                # Mark failure in circuit breaker
                if circuit_breaker:
                    circuit_breaker.on_failure()
                
                # Don't retry on last attempt
                if attempt == retry_config.max_retries:
                    break
                
                # Calculate delay with exponential backoff and jitter
                delay = min(
                    retry_config.base_delay * (retry_config.exponential_base ** attempt),
                    retry_config.max_delay
                )
                
                if retry_config.jitter:
                    delay *= (0.5 + random.random() * 0.5)  # Add 50% jitter
                
                self.logger.warning(
                    f"Attempt {attempt + 1} failed for {name}: {str(e)}. "
                    f"Retrying in {delay:.2f}s..."
                )
                
                await asyncio.sleep(delay)
        
        # All retries failed
        error_msg = f"All {retry_config.max_retries + 1} attempts failed for {name}"
        self.logger.error(f"{error_msg}: {str(last_exception)}")
        raise Exception(f"{error_msg}: {str(last_exception)}")
    
    async def make_request(
        self,
        name: str,
        method: str,
        url: str,
        **kwargs
    ) -> aiohttp.ClientResponse:
        """Make HTTP request with connection pooling, circuit breaker, and retry"""
        
        async def _make_request():
            session = await self.get_session()
            return await session.request(method, url, **kwargs)
        
        return await self.execute_with_retry(name, _make_request)
    
    async def close(self):
        """Close the connection pool"""
        if self.session and not self.session.closed:
            await self.session.close()
            self.logger.info("Closed aiohttp session")

# Global connection pool instance
connection_pool = ConnectionPool()

# Initialize default circuit breakers for common APIs
def initialize_default_circuit_breakers():
    """Initialize circuit breakers for common US market APIs"""
    
    # Alpaca API circuit breaker
    connection_pool.add_circuit_breaker("alpaca", CircuitBreakerConfig(
        failure_threshold=3,
        recovery_timeout=30.0,
        expected_exception=Exception
    ))
    
    # Alpha Vantage API circuit breaker
    connection_pool.add_circuit_breaker("alpha_vantage", CircuitBreakerConfig(
        failure_threshold=5,
        recovery_timeout=60.0,
        expected_exception=Exception
    ))
    
    # News API circuit breaker
    connection_pool.add_circuit_breaker("news_api", CircuitBreakerConfig(
        failure_threshold=3,
        recovery_timeout=30.0,
        expected_exception=Exception
    ))
    
    # FactSet API circuit breaker
    connection_pool.add_circuit_breaker("factset", CircuitBreakerConfig(
        failure_threshold=2,
        recovery_timeout=120.0,
        expected_exception=Exception
    ))

# Initialize retry configurations
def initialize_default_retry_configs():
    """Initialize retry configurations for common APIs"""
    
    # Alpaca API retry config
    connection_pool.add_retry_config("alpaca", RetryConfig(
        max_retries=3,
        base_delay=1.0,
        max_delay=10.0,
        exponential_base=2.0,
        jitter=True
    ))
    
    # Alpha Vantage API retry config
    connection_pool.add_retry_config("alpha_vantage", RetryConfig(
        max_retries=2,
        base_delay=2.0,
        max_delay=30.0,
        exponential_base=2.0,
        jitter=True
    ))
    
    # News API retry config
    connection_pool.add_retry_config("news_api", RetryConfig(
        max_retries=2,
        base_delay=1.0,
        max_delay=15.0,
        exponential_base=2.0,
        jitter=True
    ))

# Initialize on module import
initialize_default_circuit_breakers()
initialize_default_retry_configs() 