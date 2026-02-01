"""Cache module for Redis-based caching."""
from api.cache.redis import get_redis, init_redis, close_redis, redis_client
from api.cache.service import CacheService, cache_service

__all__ = [
    "get_redis",
    "init_redis",
    "close_redis",
    "redis_client",
    "CacheService",
    "cache_service",
]
