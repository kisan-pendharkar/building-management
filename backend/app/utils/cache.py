"""Redis-backed cache with a simple decorator."""

import functools
import json
import logging
from typing import Any, Callable, Optional, TypeVar, cast

import redis.asyncio as aioredis

from app.config import settings

logger = logging.getLogger(__name__)

F = TypeVar("F", bound=Callable[..., Any])


# ---------------------------------------------------------------------------
# Key helper
# ---------------------------------------------------------------------------

def cache_key(*parts: Any) -> str:
    """Build a colon-separated cache key from *parts*.

    Example::

        cache_key("buildings", building_id, "flats")  -> "buildings:uuid:flats"
    """
    return ":".join(str(p) for p in parts)


# ---------------------------------------------------------------------------
# RedisCache class
# ---------------------------------------------------------------------------

class RedisCache:
    """Thin async wrapper around a Redis connection pool."""

    def __init__(self, url: str, max_connections: int = 20) -> None:
        self._pool = aioredis.ConnectionPool.from_url(
            url,
            max_connections=max_connections,
            decode_responses=True,
        )
        self._client: aioredis.Redis = aioredis.Redis(connection_pool=self._pool)

    # ------------------------------------------------------------------ #
    # Core CRUD methods
    # ------------------------------------------------------------------ #

    async def get(self, key: str) -> Optional[Any]:
        """Return the deserialized value stored at *key*, or ``None``."""
        try:
            raw = await self._client.get(key)
            if raw is None:
                return None
            return json.loads(raw)
        except Exception as exc:
            logger.warning("Cache GET error for key %r: %s", key, exc)
            return None

    async def set(self, key: str, value: Any, ttl: int = 300) -> bool:
        """Serialize *value* to JSON and store it at *key* for *ttl* seconds.

        Args:
            key:   Cache key.
            value: Any JSON-serializable value.
            ttl:   Time-to-live in seconds (default 5 minutes).

        Returns:
            ``True`` on success, ``False`` on error.
        """
        try:
            serialized = json.dumps(value, default=str)
            await self._client.set(key, serialized, ex=ttl)
            return True
        except Exception as exc:
            logger.warning("Cache SET error for key %r: %s", key, exc)
            return False

    async def delete(self, key: str) -> int:
        """Delete *key* from the cache.

        Returns:
            Number of keys deleted (0 or 1).
        """
        try:
            return await self._client.delete(key)
        except Exception as exc:
            logger.warning("Cache DELETE error for key %r: %s", key, exc)
            return 0

    async def exists(self, key: str) -> bool:
        """Return ``True`` if *key* exists in the cache."""
        try:
            return bool(await self._client.exists(key))
        except Exception as exc:
            logger.warning("Cache EXISTS error for key %r: %s", key, exc)
            return False

    async def clear_prefix(self, prefix: str) -> int:
        """Delete all keys matching *prefix*:.

        Args:
            prefix: Key prefix (without trailing colon).

        Returns:
            Number of keys deleted.
        """
        try:
            pattern = f"{prefix}:*"
            keys = await self._client.keys(pattern)
            if keys:
                return await self._client.delete(*keys)
            return 0
        except Exception as exc:
            logger.warning("Cache CLEAR_PREFIX error for prefix %r: %s", prefix, exc)
            return 0

    async def close(self) -> None:
        """Close the connection pool."""
        await self._pool.aclose()


# ---------------------------------------------------------------------------
# Singleton instance
# ---------------------------------------------------------------------------

cache = RedisCache(
    url=settings.redis_url,
    max_connections=settings.redis_max_connections,
)


# ---------------------------------------------------------------------------
# @cached decorator
# ---------------------------------------------------------------------------

def cached(ttl: int = 300, key_prefix: Optional[str] = None) -> Callable[[F], F]:
    """Decorator that caches an async function's return value in Redis.

    The cache key is built from *key_prefix* (defaults to the function's
    qualified name) and all positional / keyword arguments.

    Usage::

        @cached(ttl=60, key_prefix="building")
        async def get_building(building_id: str) -> dict:
            ...

    Args:
        ttl:        Seconds before the cached value expires.
        key_prefix: Optional override for the key prefix; defaults to
                    ``<module>.<func_name>``.
    """

    def decorator(func: F) -> F:
        prefix = key_prefix or f"{func.__module__}.{func.__qualname__}"

        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            key_parts = [prefix] + [str(a) for a in args] + [f"{k}={v}" for k, v in sorted(kwargs.items())]
            key = cache_key(*key_parts)

            cached_value = await cache.get(key)
            if cached_value is not None:
                return cached_value

            result = await func(*args, **kwargs)
            await cache.set(key, result, ttl=ttl)
            return result

        return cast(F, wrapper)

    return decorator
