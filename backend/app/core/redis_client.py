"""
LifeLink India — Redis Client
==============================
Async Redis wrapper with connection pooling,
helper methods, and graceful error handling.
"""

import json
from typing import Any, Optional
from loguru import logger

import redis.asyncio as aioredis
from app.core.config import settings


class RedisClient:
    """Async Redis client wrapper with helper methods."""

    def __init__(self):
        self._client: Optional[aioredis.Redis] = None

    async def connect(self) -> None:
        """Initialize Redis connection pool."""
        self._client = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
            max_connections=20,
        )
        await self._client.ping()

    async def disconnect(self) -> None:
        """Close Redis connection."""
        if self._client:
            await self._client.aclose()

    async def ping(self) -> bool:
        """Health check."""
        try:
            return await self._client.ping()
        except Exception:
            return False

    async def get(self, key: str) -> Optional[str]:
        """Get string value."""
        try:
            return await self._client.get(key)
        except Exception as e:
            logger.error(f"Redis GET error [{key}]: {e}")
            return None

    async def set(self, key: str, value: str) -> bool:
        """Set string value."""
        try:
            return await self._client.set(key, value)
        except Exception as e:
            logger.error(f"Redis SET error [{key}]: {e}")
            return False

    async def setex(self, key: str, seconds: int, value: str) -> bool:
        """Set with expiry."""
        try:
            return await self._client.setex(key, seconds, value)
        except Exception as e:
            logger.error(f"Redis SETEX error [{key}]: {e}")
            return False

    async def delete(self, *keys: str) -> int:
        """Delete one or more keys."""
        try:
            return await self._client.delete(*keys)
        except Exception as e:
            logger.error(f"Redis DELETE error: {e}")
            return 0

    async def exists(self, key: str) -> bool:
        """Check if key exists."""
        try:
            return bool(await self._client.exists(key))
        except Exception:
            return False

    async def get_json(self, key: str) -> Optional[Any]:
        """Get and deserialize JSON value."""
        value = await self.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return None
        return None

    async def set_json(self, key: str, value: Any, ex: Optional[int] = None) -> bool:
        """Serialize and set JSON value."""
        try:
            serialized = json.dumps(value, default=str)
            if ex:
                return await self.setex(key, ex, serialized)
            return await self.set(key, serialized)
        except Exception as e:
            logger.error(f"Redis SET_JSON error [{key}]: {e}")
            return False

    async def incr(self, key: str) -> int:
        """Increment integer counter."""
        try:
            return await self._client.incr(key)
        except Exception as e:
            logger.error(f"Redis INCR error [{key}]: {e}")
            return 0

    async def expire(self, key: str, seconds: int) -> bool:
        """Set TTL on existing key."""
        try:
            return await self._client.expire(key, seconds)
        except Exception:
            return False

    async def publish(self, channel: str, message: str) -> int:
        """Publish message to Redis pub/sub channel."""
        try:
            return await self._client.publish(channel, message)
        except Exception as e:
            logger.error(f"Redis PUBLISH error [{channel}]: {e}")
            return 0

    async def lpush(self, key: str, *values: str) -> int:
        """Push to list."""
        try:
            return await self._client.lpush(key, *values)
        except Exception:
            return 0

    async def lrange(self, key: str, start: int, end: int):
        """Get list range."""
        try:
            return await self._client.lrange(key, start, end)
        except Exception:
            return []


# Global singleton
redis_client = RedisClient()
