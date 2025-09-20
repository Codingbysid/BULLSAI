"""
Cache Manager for Frequently Accessed Data
Implements multi-level caching with Redis and in-memory storage
"""

import asyncio
import json
import hashlib
import time
from typing import Dict, Any, Optional, Union, List
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import logging

from utils.logger import get_logger

class CacheLevel(Enum):
    MEMORY = "memory"
    REDIS = "redis"
    DISK = "disk"

@dataclass
class CacheConfig:
    ttl: int = 300  # seconds
    max_size: int = 1000  # max items in cache
    compression: bool = True
    level: CacheLevel = CacheLevel.REDIS

class CacheItem:
    """Cache item with metadata"""
    
    def __init__(self, key: str, value: Any, ttl: int = 300):
        self.key = key
        self.value = value
        self.created_at = time.time()
        self.ttl = ttl
        self.access_count = 0
        self.last_accessed = time.time()
    
    def is_expired(self) -> bool:
        """Check if cache item is expired"""
        return time.time() - self.created_at > self.ttl
    
    def access(self):
        """Mark item as accessed"""
        self.access_count += 1
        self.last_accessed = time.time()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization"""
        return {
            'key': self.key,
            'value': self.value,
            'created_at': self.created_at,
            'ttl': self.ttl,
            'access_count': self.access_count,
            'last_accessed': self.last_accessed
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'CacheItem':
        """Create from dictionary"""
        item = cls(data['key'], data['value'], data['ttl'])
        item.created_at = data['created_at']
        item.access_count = data['access_count']
        item.last_accessed = data['last_accessed']
        return item

class MemoryCache:
    """In-memory cache with LRU eviction"""
    
    def __init__(self, max_size: int = 1000):
        self.max_size = max_size
        self.cache: Dict[str, CacheItem] = {}
        self.logger = get_logger(f"{__name__}.memory")
    
    def get(self, key: str) -> Optional[Any]:
        """Get item from memory cache"""
        if key in self.cache:
            item = self.cache[key]
            if item.is_expired():
                del self.cache[key]
                return None
            
            item.access()
            return item.value
        
        return None
    
    def set(self, key: str, value: Any, ttl: int = 300) -> bool:
        """Set item in memory cache"""
        # Evict expired items first
        self._evict_expired()
        
        # Evict LRU items if cache is full
        if len(self.cache) >= self.max_size:
            self._evict_lru()
        
        self.cache[key] = CacheItem(key, value, ttl)
        return True
    
    def delete(self, key: str) -> bool:
        """Delete item from memory cache"""
        if key in self.cache:
            del self.cache[key]
            return True
        return False
    
    def clear(self):
        """Clear all items from memory cache"""
        self.cache.clear()
    
    def _evict_expired(self):
        """Remove expired items"""
        expired_keys = [
            key for key, item in self.cache.items()
            if item.is_expired()
        ]
        for key in expired_keys:
            del self.cache[key]
    
    def _evict_lru(self):
        """Evict least recently used item"""
        if not self.cache:
            return
        
        lru_key = min(
            self.cache.keys(),
            key=lambda k: self.cache[k].last_accessed
        )
        del self.cache[lru_key]

class CacheManager:
    """Multi-level cache manager with Redis and memory caching"""
    
    def __init__(self, redis_client=None):
        self.logger = get_logger(__name__)
        self.redis_client = redis_client
        self.memory_cache = MemoryCache()
        self.stats = {
            'memory_hits': 0,
            'memory_misses': 0,
            'redis_hits': 0,
            'redis_misses': 0,
            'total_requests': 0
        }
    
    def _generate_key(self, prefix: str, *args) -> str:
        """Generate cache key from prefix and arguments"""
        key_parts = [prefix] + [str(arg) for arg in args]
        key_string = ":".join(key_parts)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    async def get(self, prefix: str, *args, use_memory: bool = True) -> Optional[Any]:
        """Get item from cache with fallback levels"""
        self.stats['total_requests'] += 1
        cache_key = self._generate_key(prefix, *args)
        
        # Try memory cache first
        if use_memory:
            value = self.memory_cache.get(cache_key)
            if value is not None:
                self.stats['memory_hits'] += 1
                return value
            else:
                self.stats['memory_misses'] += 1
        
        # Try Redis cache
        if self.redis_client:
            try:
                value = await self._get_from_redis(cache_key)
                if value is not None:
                    self.stats['redis_hits'] += 1
                    # Store in memory cache for faster access
                    if use_memory:
                        self.memory_cache.set(cache_key, value, ttl=60)
                    return value
                else:
                    self.stats['redis_misses'] += 1
            except Exception as e:
                self.logger.warning(f"Redis cache error: {str(e)}")
                self.stats['redis_misses'] += 1
        
        return None
    
    async def set(self, prefix: str, value: Any, ttl: int = 300, *args, use_memory: bool = True) -> bool:
        """Set item in cache at multiple levels"""
        cache_key = self._generate_key(prefix, *args)
        success = True
        
        # Set in memory cache
        if use_memory:
            self.memory_cache.set(cache_key, value, ttl=min(ttl, 60))
        
        # Set in Redis cache
        if self.redis_client:
            try:
                await self._set_in_redis(cache_key, value, ttl)
            except Exception as e:
                self.logger.warning(f"Redis cache set error: {str(e)}")
                success = False
        
        return success
    
    async def delete(self, prefix: str, *args, use_memory: bool = True) -> bool:
        """Delete item from cache at all levels"""
        cache_key = self._generate_key(prefix, *args)
        success = True
        
        # Delete from memory cache
        if use_memory:
            self.memory_cache.delete(cache_key)
        
        # Delete from Redis cache
        if self.redis_client:
            try:
                await self._delete_from_redis(cache_key)
            except Exception as e:
                self.logger.warning(f"Redis cache delete error: {str(e)}")
                success = False
        
        return success
    
    async def _get_from_redis(self, key: str) -> Optional[Any]:
        """Get item from Redis cache"""
        try:
            if self.redis_client is None:
                return None
            data = self.redis_client.get(key)
            if data:
                return json.loads(data.decode())
            return None
        except Exception as e:
            self.logger.error(f"Error getting from Redis: {str(e)}")
            return None
    
    async def _set_in_redis(self, key: str, value: Any, ttl: int):
        """Set item in Redis cache"""
        try:
            if self.redis_client is None:
                return
            data = json.dumps(value).encode()
            self.redis_client.setex(key, ttl, data)
        except Exception as e:
            self.logger.error(f"Error setting in Redis: {str(e)}")
            raise
    
    async def _delete_from_redis(self, key: str):
        """Delete item from Redis cache"""
        try:
            if self.redis_client is None:
                return
            self.redis_client.delete(key)
        except Exception as e:
            self.logger.error(f"Error deleting from Redis: {str(e)}")
            raise
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total_requests = self.stats['total_requests']
        if total_requests == 0:
            return self.stats
        
        memory_hit_rate = self.stats['memory_hits'] / total_requests
        redis_hit_rate = self.stats['redis_hits'] / total_requests
        
        return {
            **self.stats,
            'memory_hit_rate': memory_hit_rate,
            'redis_hit_rate': redis_hit_rate,
            'overall_hit_rate': (self.stats['memory_hits'] + self.stats['redis_hits']) / total_requests,
            'memory_cache_size': len(self.memory_cache.cache)
        }
    
    def clear_memory_cache(self):
        """Clear memory cache"""
        self.memory_cache.clear()
        self.logger.info("Memory cache cleared")

# Global cache manager instance
cache_manager = CacheManager()

# Cache key prefixes for different data types
class CachePrefixes:
    MARKET_DATA = "market_data"
    SENTIMENT = "sentiment"
    FUNDAMENTALS = "fundamentals"
    TECHNICAL_INDICATORS = "technical"
    PORTFOLIO = "portfolio"
    BACKTEST = "backtest"
    USER_PROFILE = "user_profile"
    CONVERSATION = "conversation"

# Convenience functions for common cache operations
async def cache_market_data(ticker: str, data: Dict, ttl: int = 300):
    """Cache market data for a ticker"""
    return await cache_manager.set(CachePrefixes.MARKET_DATA, data, ttl, ticker)

async def get_cached_market_data(ticker: str) -> Optional[Dict]:
    """Get cached market data for a ticker"""
    return await cache_manager.get(CachePrefixes.MARKET_DATA, ticker)

async def cache_sentiment(ticker: str, sentiment_data: Dict, ttl: int = 600):
    """Cache sentiment data for a ticker"""
    return await cache_manager.set(CachePrefixes.SENTIMENT, sentiment_data, ttl, ticker)

async def get_cached_sentiment(ticker: str) -> Optional[Dict]:
    """Get cached sentiment data for a ticker"""
    return await cache_manager.get(CachePrefixes.SENTIMENT, ticker)

async def cache_fundamentals(ticker: str, fundamental_data: Dict, ttl: int = 3600):
    """Cache fundamental data for a ticker"""
    return await cache_manager.set(CachePrefixes.FUNDAMENTALS, fundamental_data, ttl, ticker)

async def get_cached_fundamentals(ticker: str) -> Optional[Dict]:
    """Get cached fundamental data for a ticker"""
    return await cache_manager.get(CachePrefixes.FUNDAMENTALS, ticker)

async def cache_portfolio_state(session_id: str, portfolio_data: Dict, ttl: int = 1800):
    """Cache portfolio state"""
    return await cache_manager.set(CachePrefixes.PORTFOLIO, portfolio_data, ttl, session_id)

async def get_cached_portfolio_state(session_id: str) -> Optional[Dict]:
    """Get cached portfolio state"""
    return await cache_manager.get(CachePrefixes.PORTFOLIO, session_id) 