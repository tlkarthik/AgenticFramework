"""
Nexora Production - Team Management API
Multi-tenant team member invite, role management, and removal.
"""

from datetime import datetime, timedelta
from typing import List, Optional
from enum import Enum
import uuid
import secrets

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field, EmailStr
from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db, set_tenant_context
from app.core.models import TeamMember
from app.auth.dependencies import get_current_tenant, require_owner
from app.auth.jwt_handler import TenantContext

router = APIRouter(tags=["Team Management"])


# ============================================================================
# PYDANTIC MODELS
# ============================================================================


class MemberRole(str, Enum):
    """Available team member roles."""
    owner = "owner"
    manager = "manager"
    analyst = "analyst"
    developer = "developer"


class MemberStatus(str, Enum):
    """Team member status."""
    active = "active"
    invited = "invited"
    inactive = "inactive"


class TeamMemberResponse(BaseModel):
    """Team member details for dashboard display."""

    id: uuid.UUID = Field(..., description="Team member UUID")
    email: str = Field(..., description="Email address")
    role: str = Field(..., description="Role (owner, manager, analyst, developer)")
    last_login_at: Optional[datetime] = Field(None, description="Last login timestamp")
    status: str = Field(..., description="Status (active, invited, inactive)")
    created_at: datetime = Field(..., description="When member was added")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "email": "john@example.com",
                "role": "manager",
                "last_login_at": "2026-06-10T14:30:00Z",
                "status": "active",
                "created_at": "2026-05-01T10:00:00Z"
            }
        }


class MembersListResponse(BaseModel):
    """List of team members."""

    members: List[TeamMemberResponse] = Field(..., description="Team members")
    total: int = Field(..., description="Total count")


class InviteRequest(BaseModel):
    """Request to invite new team member."""

    email: EmailStr = Field(..., description="Email address to invite")
    role: MemberRole = Field(..., description="Role to assign")

    class Config:
        json_schema_extra = {
            "example": {
                "email": "newuser@example.com",
                "role": "analyst"
            }
        }


class InviteResponse(BaseModel):
    """Response after sending invite."""

    invite_token: str = Field(..., description="Invite token (for URL)")
    invite_url: str = Field(..., description="Full invite URL to send to user")
    expires_at: datetime = Field(..., description="When invite expires")

    class Config:
        json_schema_extra = {
            "example": {
                "invite_token": "inv_abc123def456",
                "invite_url": "https://dashboard.nexora.ai/accept-invite?token=inv_abc123def456",
                "expires_at": "2026-06-20T14:30:00Z"
            }
        }


class UpdateRoleRequest(BaseModel):
    """Request to update team member role."""

    role: MemberRole = Field(..., description="New role")

    class Config:
        json_schema_extra = {
            "example": {
                "role": "manager"
            }
        }


class UpdateRoleResponse(BaseModel):
    """Response after updating role."""

    success: bool = Field(..., description="Whether update succeeded")
    message: str = Field(..., description="Confirmation message")


class RemoveMemberResponse(BaseModel):
    """Response after removing team member."""

    success: bool = Field(..., description="Whether removal succeeded")
    message: str = Field(..., description="Confirmation message")


# ============================================================================
# ENDPOINTS
# ============================================================================


@router.get("/members", response_model=MembersListResponse)
async def list_team_members(
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    List all team members for this tenant.

    Returns team members with their roles, status, and last login.
    Available to all authenticated users (to see their team).

    Args:
        tenant: Current tenant context from JWT
        db: Database session

    Returns:
        MembersListResponse with list of team members

    Raises:
        401: Unauthorized - missing or invalid auth
        500: Database error

    Example:
        GET /api/team/members
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Query all team members for this tenant
    stmt = (
        select(TeamMember)
        .order_by(TeamMember.created_at.asc())
    )

    result = await db.execute(stmt)
    members = result.scalars().all()

    # Build response with status calculation
    members_response = []
    for member in members:
        # Determine status
        if member.accepted_at:
            status = MemberStatus.active
        elif member.invite_token and member.invite_expires_at:
            if member.invite_expires_at > datetime.utcnow():
                status = MemberStatus.invited
            else:
                status = MemberStatus.inactive  # Expired invite
        else:
            status = MemberStatus.active

        members_response.append(
            TeamMemberResponse(
                id=member.id,
                email=member.email,
                role=member.role,
                last_login_at=member.last_login_at,
                status=status.value,
                created_at=member.created_at,
            )
        )

    return MembersListResponse(
        members=members_response,
        total=len(members_response),
    )


@router.post("/invite", response_model=InviteResponse)
@require_owner
async def invite_team_member(
    body: InviteRequest,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Invite new team member.

    Sends email invite with token. User accepts invite to join team.
    Only tenant owners can invite new members.

    Prevents duplicate invites to the same email.

    Args:
        body: Email and role for new member
        tenant: Current tenant context from JWT
        db: Database session

    Returns:
        InviteResponse with invite token and URL

    Raises:
        400: Email already exists in this tenant
        403: Forbidden - only owners can invite
        500: Database error

    Example:
        POST /api/team/invite
        {
            "email": "analyst@example.com",
            "role": "analyst"
        }
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Check if email already exists in this tenant
    existing_stmt = select(TeamMember).where(
        TeamMember.email == body.email
    )
    existing_result = await db.execute(existing_stmt)
    existing_member = existing_result.scalar_one_or_none()

    if existing_member:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"User {body.email} is already a member of this workspace"
        )

    # Generate invite token
    invite_token = f"inv_{secrets.token_urlsafe(32)}"
    invite_expires_at = datetime.utcnow() + timedelta(days=7)

    # Create TeamMember record with invite
    member = TeamMember(
        tenant_id=tenant.tenant_id,
        email=body.email,
        role=body.role.value,
        invite_token=invite_token,
        invite_expires_at=invite_expires_at,
        # password_hash, google_id, accepted_at all NULL until invite accepted
    )

    db.add(member)
    await db.commit()
    await db.refresh(member)

    # Build invite URL
    # TODO: Replace with actual dashboard domain from config
    invite_url = f"https://dashboard.nexora.ai/accept-invite?token={invite_token}"

    # TODO: Send email via email service (SendGrid, AWS SES, etc)
    # For MVP, return the invite URL for manual sharing
    # await send_invite_email(body.email, invite_url, tenant.tenant_slug)

    return InviteResponse(
        invite_token=invite_token,
        invite_url=invite_url,
        expires_at=invite_expires_at,
    )


@router.patch("/member/{member_id}/role", response_model=UpdateRoleResponse)
@require_owner
async def update_member_role(
    member_id: uuid.UUID,
    body: UpdateRoleRequest,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Update team member's role.

    Changes a member's role (e.g., analyst → manager).
    Only tenant owners can change roles.

    Prevents owner from demoting themselves (must transfer ownership first).

    Args:
        member_id: Team member UUID to update
        body: New role
        tenant: Current tenant context from JWT
        db: Database session

    Returns:
        UpdateRoleResponse with success confirmation

    Raises:
        400: Cannot demote yourself as owner
        403: Forbidden - only owners can change roles
        404: Team member not found
        500: Database error

    Example:
        PATCH /api/team/member/123e4567-e89b-12d3-a456-426614174000/role
        {
            "role": "manager"
        }
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Find team member
    stmt = select(TeamMember).where(TeamMember.id == member_id)
    result = await db.execute(stmt)
    member = result.scalar_one_or_none()

    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team member {member_id} not found"
        )

    # Prevent owner from demoting themselves
    if member.id == tenant.user_id and member.role == "owner" and body.role != MemberRole.owner:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot demote yourself as owner. Transfer ownership first."
        )

    # Update role
    old_role = member.role
    member.role = body.role.value
    await db.commit()

    return UpdateRoleResponse(
        success=True,
        message=f"Updated {member.email} from {old_role} to {body.role.value}",
    )


@router.delete("/member/{member_id}", response_model=RemoveMemberResponse)
@require_owner
async def remove_team_member(
    member_id: uuid.UUID,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Remove team member from workspace.

    Deletes the team member record (hard delete).
    Revokes their access immediately.

    Only tenant owners can remove members.
    Prevents owner from removing themselves (must transfer ownership first).

    Args:
        member_id: Team member UUID to remove
        tenant: Current tenant context from JWT
        db: Database session

    Returns:
        RemoveMemberResponse with success confirmation

    Raises:
        400: Cannot remove yourself as owner
        403: Forbidden - only owners can remove members
        404: Team member not found
        500: Database error

    Example:
        DELETE /api/team/member/123e4567-e89b-12d3-a456-426614174000
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Find team member
    stmt = select(TeamMember).where(TeamMember.id == member_id)
    result = await db.execute(stmt)
    member = result.scalar_one_or_none()

    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team member {member_id} not found"
        )

    # Prevent owner from removing themselves
    if member.id == tenant.user_id and member.role == "owner":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot remove yourself as owner. Transfer ownership first."
        )

    # Hard delete
    # Alternative: Soft delete by adding deleted_at timestamp
    # member.deleted_at = datetime.utcnow()
    email = member.email
    await db.delete(member)
    await db.commit()

    return RemoveMemberResponse(
        success=True,
        message=f"Removed {email} from workspace",
    )
