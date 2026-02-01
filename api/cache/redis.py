"""Redis connection management."""
import logging
from typing import Optional

import redis.asyncio as redis

from api.config import REDIS_URL, CACHE_ENABLED

logger = logging.getLogger(__name__)

# Global Redis client
_redis_client: Optional[redis.Redis] = None


async def init_redis() -> Optional[redis.Redis]:
    """Initialize Redis connection.

    Call during application startup.
    Returns None if caching is disabled or connection fails.
    """
    global _redis_client

    if not CACHE_ENABLED:
        logger.info("Cache disabled via CACHE_ENABLED=false")
        return None

    try:
        _redis_client = redis.from_url(
            REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
        # Test connection
        await _redis_client.ping()
        logger.info(f"Redis connected: {REDIS_URL}")
        return _redis_client
    except Exception as e:
        logger.warning(f"Redis connection failed: {e}. Caching disabled.")
        _redis_client = None
        return None


async def close_redis() -> None:
    """Close Redis connection.

    Call during application shutdown.
    """
    global _redis_client
    if _redis_client is not None:
        await _redis_client.close()
        _redis_client = None
        logger.info("Redis connection closed")


def get_redis() -> Optional[redis.Redis]:
    """Get the Redis client instance.

    Returns None if Redis is not connected.
    """
    return _redis_client


def redis_client() -> Optional[redis.Redis]:
    """Alias for get_redis() for dependency injection."""
    return _redis_client
