"""
Cache service for storing and retrieving metrics data.
Uses Redis for distributed caching with TTL support.
"""
import json
from typing import Optional, Any
import redis
from redis.exceptions import RedisError

from app.utils.logger import get_logger

logger = get_logger(__name__)


class CacheService:
    """
    Redis-based cache service with automatic serialization.
    Falls back gracefully if Redis is unavailable.
    """
    
    def __init__(self, redis_url: str, enabled: bool = True, ttl_minutes: int = 15):
        """
        Initialize cache service.
        
        Args:
            redis_url: Redis connection URL
            enabled: Enable/disable caching
            ttl_minutes: Default TTL in minutes
        """
        self.enabled = enabled
        self.ttl_seconds = ttl_minutes * 60
        self.redis_client = None
        
        if self.enabled:
            try:
                self.redis_client = redis.from_url(
                    redis_url,
                    decode_responses=True,
                    socket_connect_timeout=5,
                    socket_timeout=5
                )
                # Test connection
                self.redis_client.ping()
                logger.info(f"Cache service initialized with TTL {ttl_minutes}m")
            except RedisError as e:
                logger.error(f"Failed to connect to Redis: {e}")
                logger.warning("Cache disabled - will fetch data directly")
                self.enabled = False
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.
        
        Args:
            key: Cache key
        
        Returns:
            Cached value or None if not found/cache disabled
        """
        if not self.enabled or not self.redis_client:
            return None
        
        try:
            value = self.redis_client.get(key)
            if value:
                logger.debug(f"Cache hit: {key}")
                return json.loads(value)
            else:
                logger.debug(f"Cache miss: {key}")
                return None
        except RedisError as e:
            logger.error(f"Cache get error for {key}: {e}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"Cache value decode error for {key}: {e}")
            return None
    
    def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None) -> bool:
        """
        Set value in cache.
        
        Args:
            key: Cache key
            value: Value to cache (will be JSON serialized)
            ttl_seconds: TTL in seconds (uses default if not provided)
        
        Returns:
            True if successful, False otherwise
        """
        if not self.enabled or not self.redis_client:
            return False
        
        ttl = ttl_seconds or self.ttl_seconds
        
        try:
            serialized = json.dumps(value)
            self.redis_client.setex(key, ttl, serialized)
            logger.debug(f"Cache set: {key} (TTL: {ttl}s)")
            return True
        except RedisError as e:
            logger.error(f"Cache set error for {key}: {e}")
            return False
        except (TypeError, ValueError) as e:
            logger.error(f"Cache value serialization error for {key}: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """
        Delete value from cache.
        
        Args:
            key: Cache key
        
        Returns:
            True if successful, False otherwise
        """
        if not self.enabled or not self.redis_client:
            return False
        
        try:
            self.redis_client.delete(key)
            logger.debug(f"Cache delete: {key}")
            return True
        except RedisError as e:
            logger.error(f"Cache delete error for {key}: {e}")
            return False
    
    def clear_pattern(self, pattern: str) -> int:
        """
        Delete all keys matching pattern.
        
        Args:
            pattern: Key pattern (e.g., 'metrics:*')
        
        Returns:
            Number of keys deleted
        """
        if not self.enabled or not self.redis_client:
            return 0
        
        try:
            keys = self.redis_client.keys(pattern)
            if keys:
                deleted = self.redis_client.delete(*keys)
                logger.info(f"Cache cleared: {deleted} keys matching '{pattern}'")
                return deleted
            return 0
        except RedisError as e:
            logger.error(f"Cache clear pattern error for {pattern}: {e}")
            return 0
    
    def get_cache_key(self, prefix: str, *args) -> str:
        """
        Generate cache key from prefix and arguments.
        
        Args:
            prefix: Key prefix (e.g., 'metrics', 'projects')
            *args: Additional key components
        
        Returns:
            Cache key string
        """
        parts = [prefix] + [str(arg) for arg in args]
        return ':'.join(parts)
    
    def is_available(self) -> bool:
        """
        Check if cache is available.
        
        Returns:
            True if cache is enabled and connected
        """
        if not self.enabled or not self.redis_client:
            return False
        
        try:
            self.redis_client.ping()
            return True
        except RedisError:
            return False
