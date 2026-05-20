import redis.asyncio as aioredis
from app.core.config import settings

# Singleton Redis pool
_redis_pool: aioredis.Redis | None = None


async def get_redis() -> aioredis.Redis:
    global _redis_pool
    if _redis_pool is None:
        _redis_pool = await aioredis.from_url(
            settings.REDIS_URL,
            password=settings.REDIS_PASSWORD or None,
            encoding="utf-8",
            decode_responses=True,
        )
    return _redis_pool


# ── Cart Cache ────────────────────────────────────────────────────────────────
async def cache_cart(user_id: str, store_id: str, cart_data: str, ttl: int = 3600):
    r = await get_redis()
    await r.setex(f"cart:{user_id}:{store_id}", ttl, cart_data)


async def get_cached_cart(user_id: str, store_id: str) -> str | None:
    r = await get_redis()
    return await r.get(f"cart:{user_id}:{store_id}")


async def invalidate_cart_cache(user_id: str, store_id: str):
    r = await get_redis()
    await r.delete(f"cart:{user_id}:{store_id}")


# ── QR Token Cache ────────────────────────────────────────────────────────────
async def store_qr_token(token: str, order_id: str, ttl: int = 300):
    """Store QR token — one time use, auto expires."""
    r = await get_redis()
    await r.setex(f"qr:{token}", ttl, order_id)


async def validate_and_consume_qr(token: str) -> str | None:
    """Atomic check + delete (one-time use)."""
    r = await get_redis()
    order_id = await r.get(f"qr:{token}")
    if order_id:
        await r.delete(f"qr:{token}")  # Invalidate immediately
    return order_id


# ── OTP Cache ─────────────────────────────────────────────────────────────────
async def store_otp(phone: str, otp: str, ttl: int = 300):
    r = await get_redis()
    await r.setex(f"otp:{phone}", ttl, otp)


async def verify_otp(phone: str, otp: str) -> bool:
    r = await get_redis()
    stored = await r.get(f"otp:{phone}")
    if stored == otp:
        await r.delete(f"otp:{phone}")
        return True
    return False


# ── AI Response Cache ─────────────────────────────────────────────────────────
async def cache_ai_response(query_hash: str, response: str, ttl: int = 3600):
    r = await get_redis()
    await r.setex(f"ai:{query_hash}", ttl, response)


async def get_cached_ai_response(query_hash: str) -> str | None:
    r = await get_redis()
    return await r.get(f"ai:{query_hash}")


# ── Scan Cache ────────────────────────────────────────────────────────────────
async def cache_product_scan(barcode: str, product_json: str, ttl: int = 1800):
    r = await get_redis()
    await r.setex(f"scan:{barcode}", ttl, product_json)


async def get_cached_product(barcode: str) -> str | None:
    r = await get_redis()
    return await r.get(f"scan:{barcode}")


# ── Session Management ────────────────────────────────────────────────────────
async def store_session(user_id: str, session_data: str, ttl: int = 86400):
    r = await get_redis()
    await r.setex(f"session:{user_id}", ttl, session_data)


async def invalidate_session(user_id: str):
    r = await get_redis()
    await r.delete(f"session:{user_id}")
