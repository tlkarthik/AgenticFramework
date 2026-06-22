"""
Nexora Production - SQLAlchemy ORM Models
Database models matching the schema in 001_multi_tenant_schema.sql
"""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Column, String, Integer, Boolean, DateTime, Text, ARRAY,
    ForeignKey, CheckConstraint, Index, text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB, INET
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


# ============================================================================
# TENANTS
# ============================================================================

class Tenant(Base):
    __tablename__ = "tenants"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    slug = Column(String, unique=True, nullable=False, index=True)
    store_name = Column(String, nullable=False)
    industry = Column(String)
    region = Column(String)
    language = Column(String, default="en")
    timezone = Column(String, default="UTC")

    # Onboarding state
    onboarding_state = Column(
        String,
        nullable=False,
        default="signup",
        server_default=text("'signup'")
    )

    # Subscription
    plan = Column(String, nullable=False, default="trial")
    trial_ends_at = Column(DateTime(timezone=True))
    monthly_search_quota = Column(Integer, default=10000)

    # Qdrant reference
    qdrant_collection_name = Column(String)

    # Timestamps
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    deleted_at = Column(DateTime(timezone=True))

    # Relationships
    team_members = relationship("TeamMember", back_populates="tenant", cascade="all, delete-orphan")
    api_keys = relationship("APIKey", back_populates="tenant", cascade="all, delete-orphan")
    shopify_connection = relationship("ShopifyConnection", back_populates="tenant", uselist=False, cascade="all, delete-orphan")
    copilot_actions = relationship("CopilotAction", back_populates="tenant", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="tenant", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("slug ~ '^[a-z0-9_]+$'", name="valid_slug"),
        CheckConstraint(
            "onboarding_state IN ('signup', 'workspace', 'data_connecting', 'catalog_syncing', 'catalog_synced', 'widget_embedded', 'analytics_active', 'production')",
            name="valid_onboarding_state"
        ),
    )

    def __repr__(self):
        return f"<Tenant {self.slug} ({self.plan})>"


# ============================================================================
# TEAM MEMBERS
# ============================================================================

class TeamMember(Base):
    __tablename__ = "team_members"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    email = Column(String, nullable=False)
    password_hash = Column(String)  # NULL for OAuth-only users
    role = Column(String, nullable=False)

    # Invite flow
    invite_token = Column(String, unique=True)
    invite_expires_at = Column(DateTime(timezone=True))
    accepted_at = Column(DateTime(timezone=True))

    # OAuth
    google_id = Column(String, unique=True)

    # Activity
    last_login_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Relationships
    tenant = relationship("Tenant", back_populates="team_members")

    __table_args__ = (
        Index("idx_team_members_tenant", "tenant_id"),
        Index("idx_team_members_email", "email"),
        CheckConstraint(
            "role IN ('owner', 'manager', 'analyst', 'developer')",
            name="valid_role"
        ),
    )

    def __repr__(self):
        return f"<TeamMember {self.email} ({self.role})>"


# ============================================================================
# API KEYS
# ============================================================================

class APIKey(Base):
    __tablename__ = "api_keys"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    key_hash = Column(String, nullable=False, unique=True)
    key_prefix = Column(String, nullable=False)
    name = Column(String, nullable=False)
    scope = Column(String, nullable=False)

    # Audit
    created_by = Column(UUID(as_uuid=True), ForeignKey("team_members.id"))
    last_used_at = Column(DateTime(timezone=True))
    expires_at = Column(DateTime(timezone=True))
    revoked_at = Column(DateTime(timezone=True))

    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Relationships
    tenant = relationship("Tenant", back_populates="api_keys")

    __table_args__ = (
        Index("idx_api_keys_tenant", "tenant_id"),
        Index("idx_api_keys_hash", "key_hash"),
        CheckConstraint(
            "scope IN ('search', 'analytics', 'admin')",
            name="valid_scope"
        ),
    )

    def __repr__(self):
        return f"<APIKey {self.key_prefix}... ({self.scope})>"


# ============================================================================
# SHOPIFY CONNECTIONS
# ============================================================================

class ShopifyConnection(Base):
    __tablename__ = "shopify_connections"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, unique=True)
    shop_domain = Column(String, nullable=False)
    access_token = Column(String, nullable=False)  # Encrypted at app layer

    # Sync state
    last_sync_at = Column(DateTime(timezone=True))
    sync_status = Column(String, nullable=False, default="pending")
    products_synced = Column(Integer, default=0)
    sync_error = Column(Text)

    # Webhooks
    webhook_id = Column(String)
    webhook_verified_at = Column(DateTime(timezone=True))

    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Relationships
    tenant = relationship("Tenant", back_populates="shopify_connection")

    __table_args__ = (
        Index("idx_shopify_tenant", "tenant_id"),
        CheckConstraint(
            "sync_status IN ('pending', 'running', 'completed', 'failed')",
            name="valid_sync_status"
        ),
    )

    def __repr__(self):
        return f"<ShopifyConnection {self.shop_domain} ({self.sync_status})>"


# ============================================================================
# COPILOT ACTIONS
# ============================================================================

class CopilotAction(Base):
    __tablename__ = "copilot_actions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    actor = Column(UUID(as_uuid=True), ForeignKey("team_members.id"))
    action_type = Column(String, nullable=False)
    parameters = Column(JSONB, nullable=False)
    affected_skus = Column(ARRAY(String))

    # Impact
    estimated_impact = Column(String)
    actual_impact = Column(JSONB)

    # Lifecycle
    applied_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    expires_at = Column(DateTime(timezone=True))
    reverted_at = Column(DateTime(timezone=True))

    # Relationships
    tenant = relationship("Tenant", back_populates="copilot_actions")

    __table_args__ = (
        Index("idx_copilot_actions_tenant", "tenant_id", "applied_at"),
        Index("idx_copilot_actions_active", "tenant_id", "expires_at"),
        CheckConstraint(
            "action_type IN ('add_synonym', 'remove_synonym', 'boost_product', 'demote_product', 'boost_category', 'demote_category', 'pin_to_query', 'exclude_product', 'zero_result_fallback', 'create_bundle', 'cultural_mapping')",
            name="valid_action_type"
        ),
    )

    def __repr__(self):
        return f"<CopilotAction {self.action_type} ({self.applied_at})>"


# ============================================================================
# AUDIT LOGS
# ============================================================================

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    event_type = Column(String, nullable=False)
    actor = Column(UUID(as_uuid=True), ForeignKey("team_members.id"))
    context = Column(JSONB, nullable=False)
    ip_address = Column(INET)
    user_agent = Column(Text)
    timestamp = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Relationships
    tenant = relationship("Tenant", back_populates="audit_logs")

    __table_args__ = (
        Index("idx_audit_logs_tenant", "tenant_id", "timestamp"),
        Index("idx_audit_logs_type", "event_type", "timestamp"),
    )

    def __repr__(self):
        return f"<AuditLog {self.event_type} @ {self.timestamp}>"


# ============================================================================
# ANALYTICS EVENTS (Migrated from POC)
# ============================================================================

class SearchEvent(Base):
    __tablename__ = "search_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    session_id = Column(String, nullable=False)
    query = Column(String, nullable=False)
    result_count = Column(Integer, nullable=False)
    latency_ms = Column(Integer)
    timestamp = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Legacy POC field (keep for backward compatibility)
    retailer = Column(String)

    __table_args__ = (
        Index("idx_search_events_tenant", "tenant_id", "timestamp"),
        Index("idx_search_events_session", "session_id"),
    )


class ClickEvent(Base):
    __tablename__ = "click_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    session_id = Column(String, nullable=False)
    query = Column(String, nullable=False)
    clicked_sku = Column(String, nullable=False)
    rank = Column(Integer)  # Position in results (1-indexed)
    timestamp = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    __table_args__ = (
        Index("idx_click_events_tenant", "tenant_id", "timestamp"),
        Index("idx_click_events_session", "session_id"),
    )
