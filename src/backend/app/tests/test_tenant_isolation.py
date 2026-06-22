"""
Nexora Production - Tenant Isolation Tests
CRITICAL: These tests MUST pass before any deployment.

Tests verify that tenant data never crosses tenant boundaries:
- Search results isolation
- Analytics events isolation
- Cache isolation
- API key scoping
"""

import pytest
import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from httpx import AsyncClient

from app.core.database import AsyncSessionLocal, set_tenant_context
from app.core.models import Tenant, TeamMember, APIKey, SearchEvent, ClickEvent
from app.auth.api_keys import APIKeyManager
from app.cache.redis_client import TenantScopedCache, get_redis_client


# ============================================================================
# FIXTURES
# ============================================================================





