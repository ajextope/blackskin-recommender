"""Redis cache utility for prediction caching."""
import json
import redis.asyncio as aioredis
from app.core.config import settings


_redis_client = None


async def get_redis() -> aioredis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
    return _redis_client


async def cache_set(key: str, value: dict, ttl: int = None) -> None:
    r = await get_redis()
    ttl = ttl or settings.CACHE_TTL_SECONDS
    await r.setex(key, ttl, json.dumps(value))


async def cache_get(key: str) -> dict | None:
    r = await get_redis()
    data = await r.get(key)
    return json.loads(data) if data else None


async def cache_delete(key: str) -> None:
    r = await get_redis()
    await r.delete(key)


async def close_redis():
    global _redis_client
    if _redis_client:
        await _redis_client.aclose()
        _redis_client = None
