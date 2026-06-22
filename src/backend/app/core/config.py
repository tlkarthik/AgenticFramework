"""
Nexora Production - Configuration Module
Replaces POC's hardcoded CLIENT_ID with dynamic tenant resolution.
"""

import os
from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration from environment variables."""

    # Database
    DATABASE_URL: str
    DATABASE_POOL_SIZE: int = 20

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_CACHE_TTL: int = 900  # 15 minutes

    # Qdrant
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_API_KEY: str | None = None

    # OpenAI
    OPENAI_API_KEY: str
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    EMBEDDING_DIMENSIONS: int = 1536

    # LLM (LiteLLM)
    LLM_MODEL: str = "gpt-4o"
    LLM_TEMPERATURE: float = 0.7

    # JWT
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # API Keys
    API_KEY_PREFIX: str = "nxr_"

    # CORS
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",  # Next.js dashboard dev
        "http://localhost:3001",  # Widget dev
        "https://dashboard.nexora.ai",
        "https://api.nexora.ai"
    ]

    # Regional deployment
    REGION: str = "mumbai"  # mumbai, dubai, riyadh

    # Feature flags
    ENABLE_RLS: bool = True  # Row-Level Security enforcement
    ENABLE_CACHE: bool = True
    ENABLE_RATE_LIMITING: bool = True

    # Performance
    SEARCH_TIMEOUT_SECONDS: int = 10
    MAX_SEARCH_RESULTS: int = 50

    # Shopify
    SHOPIFY_CLIENT_ID: str | None = None
    SHOPIFY_CLIENT_SECRET: str | None = None

    # Google OAuth
    GOOGLE_CLIENT_ID: str | None = None
    GOOGLE_CLIENT_SECRET: str | None = None

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


def get_collection_name(tenant_slug: str) -> str:
    """
    Get Qdrant collection name for a tenant.

    CRITICAL: This is the primary tenant isolation mechanism for Qdrant.
    Never hardcode collection names.

    Args:
        tenant_slug: Tenant identifier (e.g., "lg_electronics", "samsung_india")

    Returns:
        Collection name: "{tenant_slug}_products"

    Example:
        >>> get_collection_name("lg_electronics")
        'lg_electronics_products'
    """
    if not tenant_slug:
        raise ValueError("tenant_slug is required for multi-tenant isolation")

    # Validate slug format (security)
    if not tenant_slug.replace("_", "").isalnum():
        raise ValueError(f"Invalid tenant_slug format: {tenant_slug}")

    return f"{tenant_slug}_products"


def get_redis_key(tenant_slug: str, key_type: str, identifier: str) -> str:
    """
    Get tenant-scoped Redis key.

    CRITICAL: This prevents cache poisoning across tenants.

    Args:
        tenant_slug: Tenant identifier
        key_type: Type of cached data (embed, filter, session)
        identifier: Unique identifier within key_type

    Returns:
        Redis key with tenant prefix

    Example:
        >>> get_redis_key("lg_electronics", "embed", "oled tv 55 inch")
        'lg_electronics:embed:oled tv 55 inch'
    """
    if not tenant_slug:
        raise ValueError("tenant_slug is required for cache isolation")

    return f"{tenant_slug}:{key_type}:{identifier}"


# Validate configuration on import
settings = get_settings()

# Validate critical settings
if not settings.JWT_SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY must be set in environment")

if not settings.DATABASE_URL:
    raise RuntimeError("DATABASE_URL must be set in environment")

if not settings.OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY must be set in environment")
