"""Cache service for common caching operations."""
import json
import logging
from typing import Any, Callable, Optional, TypeVar

from api.cache.redis import get_redis
from api.config import (
    CACHE_TTL_GENRES,
    CACHE_TTL_LANGUAGES,
    CACHE_TTL_MOVIE_DETAIL,
    CACHE_TTL_RECOMMENDATIONS,
    CACHE_TTL_USER_STATS,
)

logger = logging.getLogger(__name__)

T = TypeVar("T")


class CacheService:
    """Service for caching operations with typed keys."""

    # Cache key prefixes
    PREFIX_GENRES = "genres"
    PREFIX_LANGUAGES = "languages"
    PREFIX_MOVIE = "movie"
    PREFIX_RECOMMENDATIONS = "recs"
    PREFIX_USER_STATS = "user_stats"

    @staticmethod
    def _get_client():
        """Get Redis client, returns None if unavailable."""
        return get_redis()

    @staticmethod
    def _serialize(data: Any) -> str:
        """Serialize data to JSON string."""
        return json.dumps(data, default=str)

    @staticmethod
    def _deserialize(data: str) -> Any:
        """Deserialize JSON string to data."""
        return json.loads(data)

    # Generic cache operations

    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        client = self._get_client()
        if client is None:
            return None

        try:
            data = await client.get(key)
            if data is not None:
                logger.debug(f"Cache HIT: {key}")
                return self._deserialize(data)
            logger.debug(f"Cache MISS: {key}")
            return None
        except Exception as e:
            logger.warning(f"Cache get error: {e}")
            return None

    async def set(self, key: str, value: Any, ttl: int) -> bool:
        """Set value in cache with TTL."""
        client = self._get_client()
        if client is None:
            return False

        try:
            await client.setex(key, ttl, self._serialize(value))
            logger.debug(f"Cache SET: {key} (TTL: {ttl}s)")
            return True
        except Exception as e:
            logger.warning(f"Cache set error: {e}")
            return False

    async def delete(self, key: str) -> bool:
        """Delete key from cache."""
        client = self._get_client()
        if client is None:
            return False

        try:
            await client.delete(key)
            logger.debug(f"Cache DELETE: {key}")
            return True
        except Exception as e:
            logger.warning(f"Cache delete error: {e}")
            return False

    async def delete_pattern(self, pattern: str) -> int:
        """Delete all keys matching pattern."""
        client = self._get_client()
        if client is None:
            return 0

        try:
            keys = []
            async for key in client.scan_iter(match=pattern):
                keys.append(key)
            if keys:
                await client.delete(*keys)
                logger.debug(f"Cache DELETE pattern: {pattern} ({len(keys)} keys)")
            return len(keys)
        except Exception as e:
            logger.warning(f"Cache delete pattern error: {e}")
            return 0

    async def get_or_set(
        self,
        key: str,
        ttl: int,
        fetch_fn: Callable[[], Any],
    ) -> Any:
        """Get from cache or fetch and cache the result.

        Args:
            key: Cache key
            ttl: Time to live in seconds
            fetch_fn: Async function to call if cache miss

        Returns:
            Cached or freshly fetched data
        """
        # Try cache first
        cached = await self.get(key)
        if cached is not None:
            return cached

        # Fetch fresh data
        data = await fetch_fn()

        # Cache the result
        await self.set(key, data, ttl)

        return data

    # Typed cache operations for specific data types

    async def get_genres(self) -> Optional[list[str]]:
        """Get cached genres list."""
        return await self.get(self.PREFIX_GENRES)

    async def set_genres(self, genres: list[str]) -> bool:
        """Cache genres list."""
        return await self.set(self.PREFIX_GENRES, genres, CACHE_TTL_GENRES)

    async def get_languages(self) -> Optional[list[dict]]:
        """Get cached languages list."""
        return await self.get(self.PREFIX_LANGUAGES)

    async def set_languages(self, languages: list[dict]) -> bool:
        """Cache languages list."""
        return await self.set(self.PREFIX_LANGUAGES, languages, CACHE_TTL_LANGUAGES)

    async def get_movie(self, movie_id: str) -> Optional[dict]:
        """Get cached movie detail (non-user-specific fields only)."""
        key = f"{self.PREFIX_MOVIE}:{movie_id}"
        return await self.get(key)

    async def set_movie(self, movie_id: str, movie: dict) -> bool:
        """Cache movie detail."""
        key = f"{self.PREFIX_MOVIE}:{movie_id}"
        return await self.set(key, movie, CACHE_TTL_MOVIE_DETAIL)

    async def invalidate_movie(self, movie_id: str) -> bool:
        """Invalidate movie cache."""
        key = f"{self.PREFIX_MOVIE}:{movie_id}"
        return await self.delete(key)

    async def get_recommendations(self, movie_id: str) -> Optional[list[dict]]:
        """Get cached recommendations for a movie."""
        key = f"{self.PREFIX_RECOMMENDATIONS}:{movie_id}"
        return await self.get(key)

    async def set_recommendations(self, movie_id: str, recs: list[dict]) -> bool:
        """Cache recommendations for a movie."""
        key = f"{self.PREFIX_RECOMMENDATIONS}:{movie_id}"
        return await self.set(key, recs, CACHE_TTL_RECOMMENDATIONS)

    async def get_user_stats(self, user_id: int) -> Optional[dict]:
        """Get cached user stats."""
        key = f"{self.PREFIX_USER_STATS}:{user_id}"
        return await self.get(key)

    async def set_user_stats(self, user_id: int, stats: dict) -> bool:
        """Cache user stats."""
        key = f"{self.PREFIX_USER_STATS}:{user_id}"
        return await self.set(key, stats, CACHE_TTL_USER_STATS)

    async def invalidate_user_stats(self, user_id: int) -> bool:
        """Invalidate user stats cache."""
        key = f"{self.PREFIX_USER_STATS}:{user_id}"
        return await self.delete(key)


# Global cache service instance
cache_service = CacheService()
