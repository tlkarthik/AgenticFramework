"""
Nexora Production - API Onboarding Integration Tests
Tests for onboarding flow via HTTP endpoints.
"""

import pytest
from httpx import AsyncClient
import io


@pytest.mark.integration
@pytest.mark.asyncio
async def test_onboarding_workspace_update(authenticated_client: AsyncClient):
    """
    Test PATCH /api/onboard/workspace
    
    Given: Authenticated user
    When: Workspace info updated
    Then: 200 OK with updated tenant
    """
    response = await authenticated_client.patch(
        "/api/onboard/workspace",
        json={
            "industry": "fashion",
            "region": "mumbai",
            "language": "en"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["industry"] == "fashion"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_csv_upload_creates_ingestion_job(authenticated_client: AsyncClient):
    """
    Test POST /api/onboard/csv
    
    Given: Valid CSV file
    When: Upload requested
    Then: 200 OK with job_id
    """
    csv_content = b"sku,title,price\nSKU001,Product 1,999\nSKU002,Product 2,1999"
    
    response = await authenticated_client.post(
        "/api/onboard/csv",
        files={"file": ("products.csv", io.BytesIO(csv_content), "text/csv")}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "job_id" in data


@pytest.mark.integration
@pytest.mark.asyncio
async def test_csv_upload_validation_rejects_invalid_format(authenticated_client: AsyncClient):
    """
    Test POST /api/onboard/csv with invalid CSV
    
    Given: CSV missing required columns
    When: Upload attempted
    Then: 422 Validation Error
    """
    csv_content = b"title,price\nProduct,999"  # Missing 'sku'
    
    response = await authenticated_client.post(
        "/api/onboard/csv",
        files={"file": ("bad.csv", io.BytesIO(csv_content), "text/csv")}
    )
    
    assert response.status_code == 422


@pytest.mark.integration
@pytest.mark.asyncio
async def test_onboarding_progress_tracking(authenticated_client: AsyncClient):
    """
    Test GET /api/onboard/progress/{job_id}
    
    Given: CSV upload job ID
    When: Progress requested
    Then: Returns progress percentage
    """
    # Create job first
    csv_content = b"sku,title,price\nSKU001,Test,100"
    upload_response = await authenticated_client.post(
        "/api/onboard/csv",
        files={"file": ("products.csv", io.BytesIO(csv_content), "text/csv")}
    )
    job_id = upload_response.json()["job_id"]
    
    # Check progress
    response = await authenticated_client.get(f"/api/onboard/progress/{job_id}")
    
    assert response.status_code == 200
    data = response.json()
    assert "progress" in data
    assert 0 <= data["progress"] <= 100


@pytest.mark.integration
@pytest.mark.asyncio
async def test_feature_toggles_update(authenticated_client: AsyncClient):
    """
    Test POST /api/onboard/features
    
    Given: Feature configuration
    When: Features enabled/disabled
    Then: 200 OK
    """
    response = await authenticated_client.post(
        "/api/onboard/features",
        json={
            "hybrid_search": True,
            "recommendations": True,
            "voice_search": False
        }
    )
    
    assert response.status_code == 200


@pytest.mark.integration
@pytest.mark.asyncio
async def test_onboarding_complete(authenticated_client: AsyncClient):
    """
    Test POST /api/onboard/complete
    
    Given: All onboarding steps done
    When: Complete endpoint called
    Then: 200 OK, onboarding marked complete
    """
    response = await authenticated_client.post("/api/onboard/complete")
    
    assert response.status_code == 200
    data = response.json()
    assert data["onboarding_state"] == "complete"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_shopify_connection_initiation(authenticated_client: AsyncClient):
    """
    Test POST /api/onboard/shopify/connect
    
    Given: Shopify shop domain
    When: Connection requested
    Then: Returns OAuth URL
    """
    response = await authenticated_client.post(
        "/api/onboard/shopify/connect",
        json={"shop_domain": "test-store.myshopify.com"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "oauth_url" in data
