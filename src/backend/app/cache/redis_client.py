"""
Nexora Production - Redis Cache Client
Tenant-scoped caching to replace POC's global in-memory dicts.
"""

import json
from typing import Optional, Any
import hashlib

import redis.asyncio as redis
from redis.asyncio import Redis

from app.core.config import get_settings, get_redis_key

settings = get_settings()


class TenantScopedCache:
    """
    Redis cache with automatic tenant scoping.

    CRITICAL: Prevents cache poisoning across tenants.
    All keys are prefixed with tenant_slug.

    Replaces POC's global dicts:
    - _embed_cache: dict[str, list[float]]
    - _filter_cache: dict[str, dict]
    """

    def __init__(self, redis_client: Redis):
        self.redis = redis_client
        self.default_ttl = settings.REDIS_CACHE_TTL

    async def get_embedding(
        self, tenant_slug: str, query: str
    ) -> Optional[list[float]]:
        """
        Get cached embedding vector for a query.

        Args:
            tenant_slug: Tenant identifier
            query: Search query text

        Returns:
            Embedding vector [1536 dims] or None if not cached
        """
        key = get_redis_key(tenant_slug, "embed", self._hash_query(query))
        cached = await self.redis.get(key)

        if cached:
            return json.loads(cached)
        return None

    async def set_embedding(
        self,
        tenant_slug: str,
        query: str,
        vector: list[float],
        ttl: Optional[int] = None,
    ) -> None:
        """
        Cache embedding vector for a query.

        Args:
            tenant_slug: Tenant identifier
            query: Search query text
            vector: Embedding vector [1536 dims]
            ttl: Time-to-live in seconds (default: 15 min)
        """
        key = get_redis_key(tenant_slug, "embed", self._hash_query(query))
        ttl = ttl or self.default_ttl

        await self.redis.setex(
            key,
            ttl,
            json.dumps(vector),
        )

    async def get_filter_cache(
        self, tenant_slug: str, filter_hash: str
    ) -> Optional[dict]:
        """
        Get cached Qdrant filter object.

        Args:
            tenant_slug: Tenant identifier
            filter_hash: Hash of filter parameters

        Returns:
            Qdrant Filter object or None
        """
        key = get_redis_key(tenant_slug, "filter", filter_hash)
        cached = await self.redis.get(key)

        if cached:
            return json.loads(cached)
        return None

    async def set_filter_cache(
        self,
        tenant_slug: str,
        filter_hash: str,
        filter_obj: dict,
        ttl: Optional[int] = None,
    ) -> None:
        """Cache Qdrant filter object."""
        key = get_redis_key(tenant_slug, "filter", filter_hash)
        ttl = ttl or self.default_ttl

        await self.redis.setex(
            key,
            ttl,
            json.dumps(filter_obj),
        )

    async def get_session(
        self, tenant_slug: str, session_id: str
    ) -> Optional[dict]:
        """
        Get session data (for widget state persistence).

        Args:
            tenant_slug: Tenant identifier
            session_id: Widget session UUID

        Returns:
            Session data dict or None
        """
        key = get_redis_key(tenant_slug, "session", session_id)
        cached = await self.redis.get(key)

        if cached:
            return json.loads(cached)
        return None

    async def set_session(
        self,
        tenant_slug: str,
        session_id: str,
        session_data: dict,
        ttl: int = 1800,  # 30 minutes for anonymous sessions
    ) -> None:
        """Store session data."""
        key = get_redis_key(tenant_slug, "session", session_id)

        await self.redis.setex(
            key,
            ttl,
            json.dumps(session_data),
        )

    async def delete_session(self, tenant_slug: str, session_id: str) -> None:
        """Delete session (on logout or expiry)."""
        key = get_redis_key(tenant_slug, "session", session_id)
        await self.redis.delete(key)

    async def invalidate_tenant_cache(self, tenant_slug: str) -> int:
        """
        Invalidate ALL cache entries for a tenant.

        Called when:
        - Catalog is re-indexed
        - Tenant is deleted
        - Manual cache clear requested

        Returns:
            Number of keys deleted
        """
        pattern = f"{tenant_slug}:*"
        keys = []

        async for key in self.redis.scan_iter(match=pattern, count=100):
            keys.append(key)

        if keys:
            return await self.redis.delete(*keys)
        return 0

    async def get_cache_stats(self, tenant_slug: str) -> dict:
        """
        Get cache statistics for a tenant (for analytics dashboard).

        Returns:
            {
                "embed_count": int,
                "filter_count": int,
                "session_count": int,
                "total_memory_bytes": int
            }
        """
        embed_pattern = f"{tenant_slug}:embed:*"
        filter_pattern = f"{tenant_slug}:filter:*"
        session_pattern = f"{tenant_slug}:session:*"

        embed_count = 0
        filter_count = 0
        session_count = 0

        async for key in self.redis.scan_iter(match=embed_pattern):
            embed_count += 1

        async for key in self.redis.scan_iter(match=filter_pattern):
            filter_count += 1

        async for key in self.redis.scan_iter(match=session_pattern):
            session_count += 1

        # Estimate memory (rough approximation)
        total_memory = (
            embed_count * 6144  # 1536 floats × 4 bytes
            + filter_count * 512
            + session_count * 1024
        )

        return {
            "embed_count": embed_count,
            "filter_count": filter_count,
            "session_count": session_count,
            "total_memory_bytes": total_memory,
        }

    @staticmethod
    def _hash_query(query: str) -> str:
        """
        Create consistent hash of query for cache key.

        Lowercases and strips whitespace before hashing.
        """
        normalized = query.lower().strip()
        return hashlib.sha256(normalized.encode()).hexdigest()[:16]


# ============================================================================
# Redis Connection Pool (singleton)
# ============================================================================

_redis_pool: Optional[Redis] = None


async def get_redis_client() -> Redis:
    """
    Get Redis client (connection pool singleton).

    Usage in FastAPI:
        redis = await get_redis_client()
        cache = TenantScopedCache(redis)
    """
    global _redis_pool

    if _redis_pool is None:
        _redis_pool = await redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
            max_connections=50,
        )

    return _redis_pool


async def close_redis_client():
    """Close Redis connection pool (called on app shutdown)."""
    global _redis_pool

    if _redis_pool:
        await _redis_pool.close()
        _redis_pool = None


# ============================================================================
# Dependency for FastAPI
# ============================================================================

async def get_cache() -> TenantScopedCache:
    """
    FastAPI dependency to inject cache client.

    Usage:
        @app.get("/api/endpoint")
        async def endpoint(cache: TenantScopedCache = Depends(get_cache)):
            embedding = await cache.get_embedding(tenant.slug, query)
    """
    redis_client = await get_redis_client()
    return TenantScopedCache(redis_client)
