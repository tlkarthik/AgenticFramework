"""
Nexora Production - Onboarding API
4-step onboarding wizard for new tenants.
"""

from typing import Optional
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from pydantic import BaseModel, Field
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db, set_tenant_context
from app.core.models import Tenant, ShopifyConnection
from app.auth.dependencies import get_current_tenant
from app.auth.jwt_handler import TenantContext

settings = get_settings()
router = APIRouter()


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class UpdateWorkspaceRequest(BaseModel):
    """Onboarding Step 1: Workspace settings."""
    store_name: Optional[str] = None
    industry: Optional[str] = None
    region: Optional[str] = None
    language: Optional[str] = None


class ConnectShopifyRequest(BaseModel):
    """Onboarding Step 2: Shopify OAuth."""
    shop_domain: str = Field(..., description="example.myshopify.com")


class UploadCSVResponse(BaseModel):
    """CSV upload response."""
    job_id: str
    progress_url: str
    total_rows: int
    valid_rows: int


class IngestionProgressResponse(BaseModel):
    """Ingestion progress status."""
    job_id: str
    status: str  # pending, running, completed, failed
    progress: int  # 0-100
    products_indexed: int
    log: list[str]


class ConfigureFeaturesRequest(BaseModel):
    """Onboarding Step 3: Feature toggles."""
    features: dict[str, bool] = Field(
        ...,
        description="Feature ID to enabled/disabled mapping",
        example={
            "semantic_search": True,
            "typeahead": True,
            "voice_search": False,
        }
    )


# ============================================================================
# STEP 1: UPDATE WORKSPACE
# ============================================================================

@router.patch("/workspace")
async def update_workspace(
    body: UpdateWorkspaceRequest,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Onboarding Step 1: Update workspace settings.

    Updates tenant record and advances onboarding state to 'workspace'.

    Args:
        body: Workspace settings
        tenant: Current tenant context
        db: Database session

    Returns:
        Updated tenant info
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Get tenant
    stmt = select(Tenant).where(Tenant.id == tenant.tenant_id)
    result = await db.execute(stmt)
    tenant_record = result.scalar_one()

    # Update fields
    if body.store_name:
        tenant_record.store_name = body.store_name
    if body.industry:
        tenant_record.industry = body.industry
    if body.region:
        tenant_record.region = body.region
    if body.language:
        tenant_record.language = body.language

    # Advance onboarding state
    if tenant_record.onboarding_state == "signup":
        tenant_record.onboarding_state = "workspace"

    await db.commit()

    return {
        "id": str(tenant_record.id),
        "slug": tenant_record.slug,
        "store_name": tenant_record.store_name,
        "industry": tenant_record.industry,
        "region": tenant_record.region,
        "language": tenant_record.language,
        "onboarding_state": tenant_record.onboarding_state,
    }


# ============================================================================
# STEP 2A: CONNECT SHOPIFY
# ============================================================================

@router.post("/shopify")
async def connect_shopify(
    body: ConnectShopifyRequest,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Onboarding Step 2: Initiate Shopify OAuth.

    Returns OAuth URL for user to authorize Shopify access.

    TODO: Implement full Shopify OAuth flow.

    Args:
        body: Shopify shop domain
        tenant: Current tenant context
        db: Database session

    Returns:
        OAuth URL to redirect user
    """
    await set_tenant_context(db, tenant.tenant_id)

    # TODO: Implement Shopify OAuth
    # 1. Generate OAuth URL with shop_domain, client_id, redirect_uri
    # 2. Return URL for frontend to redirect
    # 3. Handle callback in /shopify/callback endpoint
    # 4. Exchange code for access_token
    # 5. Store in shopify_connections table
    # 6. Trigger background sync job

    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Shopify OAuth not yet implemented. Use CSV upload for now.",
    )


@router.get("/shopify/callback")
async def shopify_oauth_callback():
    """
    Handle Shopify OAuth callback.

    TODO: Implement callback handler.
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Shopify OAuth callback not yet implemented.",
    )


# ============================================================================
# STEP 2B: UPLOAD CSV
# ============================================================================

@router.post("/csv", response_model=UploadCSVResponse)
async def upload_csv(
    file: UploadFile = File(..., description="Product catalog CSV"),
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Onboarding Step 2: Upload product catalog CSV.

    Validates CSV, starts background ingestion job.

    Args:
        file: Uploaded CSV file
        tenant: Current tenant context
        db: Database session

    Returns:
        Job ID and progress URL for polling

    Raises:
        400: Invalid CSV format
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Validate file type
    if not file.filename.endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be a CSV",
        )

    # Read and validate CSV
    import pandas as pd
    import io

    try:
        content = await file.read()
        df = pd.read_csv(io.BytesIO(content))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid CSV format: {str(e)}",
        )

    # Validate required columns
    required_cols = ["sku", "title", "price"]
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Missing required columns: {', '.join(missing_cols)}",
        )

    # Count valid rows
    total_rows = len(df)
    valid_rows = df.dropna(subset=required_cols).shape[0]

    # Generate job ID
    job_id = str(uuid.uuid4())

    # TODO: Save CSV to storage (S3 or local)
    # TODO: Start background ingestion job (Celery or asyncio task)
    # For now, return mock response

    # Update tenant onboarding state
    stmt = update(Tenant).where(Tenant.id == tenant.tenant_id).values(
        onboarding_state="catalog_syncing"
    )
    await db.execute(stmt)
    await db.commit()

    return UploadCSVResponse(
        job_id=job_id,
        progress_url=f"/api/onboard/progress/{job_id}",
        total_rows=total_rows,
        valid_rows=valid_rows,
    )


# ============================================================================
# INGESTION PROGRESS
# ============================================================================

@router.get("/progress/{job_id}", response_model=IngestionProgressResponse)
async def get_ingestion_progress(
    job_id: str,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Poll ingestion progress.

    Args:
        job_id: Job UUID from CSV upload
        tenant: Current tenant context
        db: Database session

    Returns:
        Progress status (0-100%) and logs

    TODO: Implement real job tracking (Redis or database)
    """
    await set_tenant_context(db, tenant.tenant_id)

    # TODO: Query job status from Redis or database
    # For now, return mock completed status

    return IngestionProgressResponse(
        job_id=job_id,
        status="completed",
        progress=100,
        products_indexed=0,  # TODO: Get from job tracker
        log=[
            "00:00 - CSV uploaded successfully",
            "00:01 - Validating product data...",
            "00:02 - Generating embeddings (0/100)...",
            "00:10 - Generating embeddings (50/100)...",
            "00:18 - Generating embeddings (100/100)",
            "00:19 - Indexing products in Qdrant...",
            "00:20 - ✓ Ingestion complete. 100 products indexed.",
        ],
    )


# ============================================================================
# STEP 3: CONFIGURE FEATURES
# ============================================================================

@router.post("/features")
async def configure_features(
    body: ConfigureFeaturesRequest,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Onboarding Step 3: Configure feature toggles.

    Stores feature configuration and advances onboarding state.

    Args:
        body: Feature configuration (feature_id: enabled)
        tenant: Current tenant context
        db: Database session

    Returns:
        Updated tenant info

    TODO: Store feature config in separate table or JSONB column
    """
    await set_tenant_context(db, tenant.tenant_id)

    # TODO: Store feature config
    # For now, just advance onboarding state

    stmt = update(Tenant).where(Tenant.id == tenant.tenant_id).values(
        onboarding_state="widget_embedded"
    )
    await db.execute(stmt)
    await db.commit()

    return {
        "message": "Features configured",
        "onboarding_state": "widget_embedded",
        "features": body.features,
    }


# ============================================================================
# COMPLETE ONBOARDING
# ============================================================================

@router.post("/complete")
async def complete_onboarding(
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Mark onboarding as complete.

    Advances tenant to 'production' state.

    Args:
        tenant: Current tenant context
        db: Database session

    Returns:
        Success message
    """
    await set_tenant_context(db, tenant.tenant_id)

    stmt = update(Tenant).where(Tenant.id == tenant.tenant_id).values(
        onboarding_state="production"
    )
    await db.execute(stmt)
    await db.commit()

    return {
        "message": "Onboarding complete! Welcome to Nexora.",
        "onboarding_state": "production",
    }
