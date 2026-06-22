-- ============================================================================
-- NEXORA PRODUCTION - MULTI-TENANT DATABASE SCHEMA
-- Migration 001: Core multi-tenant foundation
-- ============================================================================
-- Created: 2026-06-12
-- Purpose: Transform single-tenant POC into production multi-tenant SaaS

-- ============================================================================
-- TENANTS & AUTHENTICATION
-- ============================================================================

CREATE TABLE tenants (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug            TEXT NOT NULL UNIQUE,  -- URL-safe identifier: "lg_electronics", "samsung_india"
    store_name      TEXT NOT NULL,
    industry        TEXT,
    region          TEXT,
    language        TEXT DEFAULT 'en',
    timezone        TEXT DEFAULT 'UTC',

    -- Onboarding state machine
    onboarding_state TEXT NOT NULL DEFAULT 'signup',
    -- States: signup → workspace → data_connecting → catalog_syncing →
    --         catalog_synced → widget_embedded → analytics_active → production

    -- Subscription & limits
    plan            TEXT NOT NULL DEFAULT 'trial',  -- trial, starter, growth, enterprise
    trial_ends_at   TIMESTAMPTZ,
    monthly_search_quota INTEGER DEFAULT 10000,

    -- Qdrant collection reference
    qdrant_collection_name TEXT,  -- Computed: {slug}_products

    -- Metadata
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at      TIMESTAMPTZ,  -- Soft delete for GDPR compliance

    CONSTRAINT valid_slug CHECK (slug ~ '^[a-z0-9_]+$'),
    CONSTRAINT valid_onboarding_state CHECK (onboarding_state IN (
        'signup', 'workspace', 'data_connecting', 'catalog_syncing',
        'catalog_synced', 'widget_embedded', 'analytics_active', 'production'
    ))
);

CREATE INDEX idx_tenants_slug ON tenants(slug) WHERE deleted_at IS NULL;
CREATE INDEX idx_tenants_plan ON tenants(plan);

-- Auto-update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER tenants_updated_at BEFORE UPDATE ON tenants
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- TEAM MEMBERS & RBAC
-- ============================================================================

CREATE TABLE team_members (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    email           TEXT NOT NULL,
    password_hash   TEXT,  -- NULL for OAuth-only users
    role            TEXT NOT NULL,  -- owner, manager, analyst, developer

    -- Invite flow
    invite_token    TEXT UNIQUE,
    invite_expires_at TIMESTAMPTZ,
    accepted_at     TIMESTAMPTZ,

    -- OAuth identities
    google_id       TEXT UNIQUE,

    -- Activity tracking
    last_login_at   TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (tenant_id, email),
    CONSTRAINT valid_role CHECK (role IN ('owner', 'manager', 'analyst', 'developer'))
);

CREATE INDEX idx_team_members_tenant ON team_members(tenant_id);
CREATE INDEX idx_team_members_email ON team_members(email);
CREATE INDEX idx_team_members_invite_token ON team_members(invite_token)
    WHERE invite_token IS NOT NULL;

-- ============================================================================
-- API KEYS
-- ============================================================================

CREATE TABLE api_keys (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    key_hash        TEXT NOT NULL UNIQUE,  -- bcrypt hash of full key
    key_prefix      TEXT NOT NULL,  -- First 8 chars for UI display: "nxr_live_"
    name            TEXT NOT NULL,  -- User-provided name: "Production storefront"
    scope           TEXT NOT NULL,  -- search, analytics, admin

    -- Audit
    created_by      UUID REFERENCES team_members(id),
    last_used_at    TIMESTAMPTZ,
    expires_at      TIMESTAMPTZ,
    revoked_at      TIMESTAMPTZ,

    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT valid_scope CHECK (scope IN ('search', 'analytics', 'admin'))
);

CREATE INDEX idx_api_keys_tenant ON api_keys(tenant_id);
CREATE INDEX idx_api_keys_hash ON api_keys(key_hash) WHERE revoked_at IS NULL;

-- ============================================================================
-- SHOPIFY INTEGRATIONS
-- ============================================================================

CREATE TABLE shopify_connections (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    shop_domain     TEXT NOT NULL,  -- "example.myshopify.com"
    access_token    TEXT NOT NULL,  -- Encrypted at application layer

    -- Sync state
    last_sync_at    TIMESTAMPTZ,
    sync_status     TEXT NOT NULL DEFAULT 'pending',  -- pending, running, completed, failed
    products_synced INTEGER DEFAULT 0,
    sync_error      TEXT,

    -- Webhooks
    webhook_id      TEXT,  -- Shopify webhook ID
    webhook_verified_at TIMESTAMPTZ,

    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (tenant_id),  -- One Shopify connection per tenant
    CONSTRAINT valid_sync_status CHECK (sync_status IN ('pending', 'running', 'completed', 'failed'))
);

CREATE INDEX idx_shopify_tenant ON shopify_connections(tenant_id);

-- ============================================================================
-- ANALYTICS EVENTS
-- ============================================================================

-- Create search_events table
CREATE TABLE IF NOT EXISTS search_events (
    id              SERIAL PRIMARY KEY,
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    session_id      VARCHAR(255) NOT NULL,
    query           TEXT NOT NULL,
    result_count    INTEGER NOT NULL,
    latency_ms      INTEGER,
    timestamp       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    retailer        VARCHAR(255)  -- Legacy POC field
);

CREATE INDEX IF NOT EXISTS idx_search_events_tenant ON search_events(tenant_id, timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_search_events_session ON search_events(session_id);

-- Create click_events table
CREATE TABLE IF NOT EXISTS click_events (
    id              SERIAL PRIMARY KEY,
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    session_id      VARCHAR(255) NOT NULL,
    query           TEXT NOT NULL,
    clicked_sku     VARCHAR(255) NOT NULL,
    rank            INTEGER,
    timestamp       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_click_events_tenant ON click_events(tenant_id, timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_click_events_session ON click_events(session_id);

-- ============================================================================
-- COPILOT ACTIONS & AUDIT LOG
-- ============================================================================

CREATE TABLE copilot_actions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    actor           UUID REFERENCES team_members(id),  -- NULL if AI-initiated
    action_type     TEXT NOT NULL,  -- boost_product, add_synonym, etc.
    parameters      JSONB NOT NULL,
    affected_skus   TEXT[],

    -- Impact tracking
    estimated_impact TEXT,  -- "~2-4% CTR lift"
    actual_impact   JSONB,  -- Measured after 7 days

    -- Lifecycle
    applied_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at      TIMESTAMPTZ,
    reverted_at     TIMESTAMPTZ,

    CONSTRAINT valid_action_type CHECK (action_type IN (
        'add_synonym', 'remove_synonym', 'boost_product', 'demote_product',
        'boost_category', 'demote_category', 'pin_to_query', 'exclude_product',
        'zero_result_fallback', 'create_bundle', 'cultural_mapping'
    ))
);

CREATE INDEX idx_copilot_actions_tenant ON copilot_actions(tenant_id, applied_at DESC);
CREATE INDEX idx_copilot_actions_active ON copilot_actions(tenant_id, expires_at)
    WHERE reverted_at IS NULL;

-- ============================================================================
-- AUDIT LOG (DPDP Compliance - 3 year retention)
-- ============================================================================

CREATE TABLE audit_logs (
    id              BIGSERIAL PRIMARY KEY,
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    event_type      TEXT NOT NULL,  -- search, recommendation, data_export, team_change
    actor           UUID REFERENCES team_members(id),  -- NULL for system events
    context         JSONB NOT NULL,
    ip_address      INET,
    user_agent      TEXT,
    timestamp       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_audit_logs_tenant ON audit_logs(tenant_id, timestamp DESC);
CREATE INDEX idx_audit_logs_type ON audit_logs(event_type, timestamp DESC);

-- Partition by month for performance (3 year retention)
-- (Partitioning setup to be done in application layer)

-- ============================================================================
-- ROW-LEVEL SECURITY (RLS)
-- ============================================================================

-- Enable RLS on all tenant-scoped tables
ALTER TABLE team_members ENABLE ROW LEVEL SECURITY;
ALTER TABLE api_keys ENABLE ROW LEVEL SECURITY;
ALTER TABLE shopify_connections ENABLE ROW LEVEL SECURITY;
ALTER TABLE search_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE click_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE copilot_actions ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;

-- RLS Policy: Users can only access their tenant's data
CREATE POLICY tenant_isolation_policy ON team_members
    USING (tenant_id = current_setting('app.current_tenant_id')::UUID);

CREATE POLICY tenant_isolation_policy ON api_keys
    USING (tenant_id = current_setting('app.current_tenant_id')::UUID);

CREATE POLICY tenant_isolation_policy ON shopify_connections
    USING (tenant_id = current_setting('app.current_tenant_id')::UUID);

CREATE POLICY tenant_isolation_policy ON search_events
    USING (tenant_id = current_setting('app.current_tenant_id')::UUID);

CREATE POLICY tenant_isolation_policy ON click_events
    USING (tenant_id = current_setting('app.current_tenant_id')::UUID);

CREATE POLICY tenant_isolation_policy ON copilot_actions
    USING (tenant_id = current_setting('app.current_tenant_id')::UUID);

CREATE POLICY tenant_isolation_policy ON audit_logs
    USING (tenant_id = current_setting('app.current_tenant_id')::UUID);

-- ============================================================================
-- HELPER FUNCTIONS
-- ============================================================================

-- Set tenant context for RLS (called at start of each request)
CREATE OR REPLACE FUNCTION set_tenant_context(p_tenant_id UUID)
RETURNS VOID AS $$
BEGIN
    PERFORM set_config('app.current_tenant_id', p_tenant_id::TEXT, TRUE);
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Get active copilot rules for a tenant
CREATE OR REPLACE FUNCTION get_active_copilot_rules(p_tenant_id UUID)
RETURNS TABLE (
    rule_id UUID,
    action_type TEXT,
    parameters JSONB,
    affected_skus TEXT[]
) AS $$
BEGIN
    RETURN QUERY
    SELECT id, action_type, parameters, affected_skus
    FROM copilot_actions
    WHERE tenant_id = p_tenant_id
      AND reverted_at IS NULL
      AND (expires_at IS NULL OR expires_at > NOW());
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ============================================================================
-- SEED DATA: Migrate POC to "lg_electronics" tenant
-- ============================================================================

-- Insert LG Electronics as first tenant (POC data)
INSERT INTO tenants (
    slug, store_name, industry, region, language,
    onboarding_state, plan, qdrant_collection_name
) VALUES (
    'lg_electronics',
    'LG Electronics India (POC)',
    'electronics',
    'mumbai',
    'en',
    'production',
    'enterprise',
    'lg_electronics_products'
) ON CONFLICT (slug) DO NOTHING
RETURNING id AS lg_tenant_id;

-- Create owner account for LG (to be linked with actual user)
INSERT INTO team_members (tenant_id, email, role, accepted_at)
SELECT id, 'karthik@lg.com', 'owner', NOW()
FROM tenants WHERE slug = 'lg_electronics'
ON CONFLICT (tenant_id, email) DO NOTHING;

-- Create POC API key
INSERT INTO api_keys (tenant_id, key_hash, key_prefix, name, scope)
SELECT
    id,
    crypt('lg-demo-key-poc', gen_salt('bf')),  -- Requires pgcrypto extension
    'lg-demo-',
    'POC Demo Key',
    'search'
FROM tenants WHERE slug = 'lg_electronics'
ON CONFLICT (key_hash) DO NOTHING;

-- Backfill tenant_id in existing analytics events
-- (Assumes POC data has retailer='lg-electronics' or similar)
UPDATE search_events
SET tenant_id = (SELECT id FROM tenants WHERE slug = 'lg_electronics')
WHERE tenant_id IS NULL AND retailer LIKE '%lg%';

UPDATE click_events
SET tenant_id = (SELECT id FROM tenants WHERE slug = 'lg_electronics')
WHERE tenant_id IS NULL;

-- ============================================================================
-- EXTENSIONS
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";  -- For password hashing

-- ============================================================================
-- GRANTS (Assuming application user is 'nexora_app')
-- ============================================================================

-- Grant necessary permissions to application user
-- (Adjust based on your database user setup)

-- GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO nexora_app;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO nexora_app;

-- ============================================================================
-- MIGRATION COMPLETE
-- ============================================================================

-- Verify migration
DO $$
DECLARE
    tenant_count INTEGER;
    lg_tenant_exists BOOLEAN;
BEGIN
    SELECT COUNT(*) INTO tenant_count FROM tenants;
    SELECT EXISTS(SELECT 1 FROM tenants WHERE slug = 'lg_electronics') INTO lg_tenant_exists;

    RAISE NOTICE 'Migration 001 complete:';
    RAISE NOTICE '  - % tenants created', tenant_count;
    RAISE NOTICE '  - LG Electronics tenant: %', CASE WHEN lg_tenant_exists THEN 'OK' ELSE 'MISSING' END;
    RAISE NOTICE '  - RLS enabled on 7 tables';
    RAISE NOTICE '  - POC data migration: Check search_events and click_events for tenant_id';
END;
$$;
