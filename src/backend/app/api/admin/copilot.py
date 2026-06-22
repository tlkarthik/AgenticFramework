"""
Nexora Production - Copilot API
AI-powered search optimization suggestions and rule management.
"""

from datetime import datetime, timedelta
from typing import Optional, List
from enum import Enum
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
import openai

from app.core.database import get_db, set_tenant_context
from app.core.config import get_settings
from app.core.models import CopilotAction
from app.auth.dependencies import get_current_tenant, require_copilot_access
from app.auth.jwt_handler import TenantContext

settings = get_settings()
openai.api_key = settings.OPENAI_API_KEY

router = APIRouter(tags=["Copilot"])


# ============================================================================
# PYDANTIC MODELS
# ============================================================================


class ChatRequest(BaseModel):
    """Request body for copilot chat."""

    message: str = Field(..., description="User message to copilot")
    context: Optional[dict] = Field(None, description="Additional context (top queries, zero results, etc)")

    class Config:
        json_schema_extra = {
            "example": {
                "message": "How can I improve my search CTR?",
                "context": {
                    "ctr": 18.5,
                    "top_zero_result_queries": ["oled tv 55 inch", "4k monitor"]
                }
            }
        }


class SuggestedAction(BaseModel):
    """AI-suggested action to improve search."""

    action_type: str = Field(..., description="Type of action (add_synonym, boost_product, etc)")
    parameters: dict = Field(..., description="Action parameters")
    rationale: str = Field(..., description="Why this action is suggested")
    estimated_impact: str = Field(..., description="Expected impact (e.g., '5-10% CTR increase')")


class ChatResponse(BaseModel):
    """Response from copilot chat."""

    response: str = Field(..., description="Copilot's natural language response")
    intent: str = Field(..., description="Detected user intent (analyze, suggest, fix)")
    suggested_actions: List[SuggestedAction] = Field(default_factory=list, description="Actionable suggestions")


class ApplyRuleRequest(BaseModel):
    """Request to apply a copilot suggestion."""

    rule_type: str = Field(..., description="Action type from suggested_actions")
    parameters: dict = Field(..., description="Action parameters")
    duration_days: Optional[int] = Field(None, description="Auto-expire after N days (default: permanent)")

    class Config:
        json_schema_extra = {
            "example": {
                "rule_type": "add_synonym",
                "parameters": {
                    "query": "oled tv",
                    "synonyms": ["oled television", "organic led tv"]
                },
                "duration_days": 30
            }
        }


class ApplyRuleResponse(BaseModel):
    """Response after applying a rule."""

    rule_id: uuid.UUID = Field(..., description="Created rule ID")
    affected_skus: List[str] = Field(default_factory=list, description="SKUs affected by this rule")
    confirmation: str = Field(..., description="Confirmation message")


class ActiveRule(BaseModel):
    """Active copilot rule."""

    id: uuid.UUID = Field(..., description="Rule ID")
    action_type: str = Field(..., description="Action type")
    parameters: dict = Field(..., description="Rule parameters")
    applied_at: datetime = Field(..., description="When rule was applied")
    expires_at: Optional[datetime] = Field(None, description="When rule expires (None = permanent)")
    estimated_impact: Optional[str] = Field(None, description="Expected impact")
    affected_skus: List[str] = Field(default_factory=list, description="SKUs affected")


class ActiveRulesResponse(BaseModel):
    """List of active copilot rules."""

    rules: List[ActiveRule] = Field(..., description="Active rules")
    total: int = Field(..., description="Total count")


class UndoResponse(BaseModel):
    """Response after undoing a rule."""

    success: bool = Field(..., description="Whether undo succeeded")
    message: str = Field(..., description="Result message")


# ============================================================================
# ENDPOINTS
# ============================================================================


@router.post("/chat", response_model=ChatResponse)
@require_copilot_access
async def copilot_chat(
    body: ChatRequest,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Chat with AI copilot for search optimization advice.

    Copilot analyzes your search data and provides:
    - Insights into search performance
    - Suggestions to improve CTR and conversions
    - Actionable rules (synonyms, boosts, etc)

    Requires copilot access (owner or manager role).

    Args:
        body: Chat message and optional context
        tenant: Current tenant context from JWT
        db: Database session

    Returns:
        ChatResponse with copilot's advice and suggested actions

    Raises:
        403: Forbidden - insufficient permissions
        500: OpenAI API error

    Example:
        POST /api/copilot/chat
        {
            "message": "Why is my CTR so low?",
            "context": {"ctr": 15.2, "searches_today": 1200}
        }
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Build system prompt with tenant context
    system_prompt = f"""You are a search optimization expert for {tenant.tenant_slug}'s e-commerce store.
Your role is to analyze search performance and provide actionable recommendations.

Available actions you can suggest:
- add_synonym: Add search query synonyms
- remove_synonym: Remove outdated synonyms
- boost_product: Boost specific products in results
- demote_product: Demote specific products in results
- boost_category: Boost entire category
- pin_to_query: Pin product to top of specific query
- exclude_product: Exclude product from search results
- zero_result_fallback: Suggest alternatives for zero-result queries

When suggesting actions, provide:
1. Clear rationale based on data
2. Specific parameters (SKUs, queries, etc)
3. Estimated impact (quantified if possible)

Be concise, data-driven, and actionable."""

    # Build user message with context
    user_message = body.message
    if body.context:
        user_message += f"\n\nContext:\n{body.context}"

    try:
        # Call OpenAI GPT-4o
        response = openai.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            temperature=0.7,
            max_tokens=1000,
        )

        copilot_response = response.choices[0].message.content

        # Parse intent and extract suggestions
        # For MVP, use simple keyword detection
        # TODO: Fine-tune model to output structured JSON
        intent = "analyze"
        if any(word in body.message.lower() for word in ["suggest", "recommend", "improve", "fix"]):
            intent = "suggest"
        elif any(word in body.message.lower() for word in ["zero", "no results", "missing"]):
            intent = "fix"

        # Extract suggested actions (simple parsing for MVP)
        suggested_actions = []
        if "synonym" in copilot_response.lower():
            suggested_actions.append(
                SuggestedAction(
                    action_type="add_synonym",
                    parameters={"query": "", "synonyms": []},  # User fills in
                    rationale="Adding synonyms can help users find products with different search terms",
                    estimated_impact="5-10% increase in result relevance"
                )
            )

        return ChatResponse(
            response=copilot_response,
            intent=intent,
            suggested_actions=suggested_actions,
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"OpenAI API error: {str(e)}"
        )


@router.post("/apply-rule", response_model=ApplyRuleResponse)
@require_copilot_access
async def apply_copilot_rule(
    body: ApplyRuleRequest,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Apply a copilot-suggested rule.

    Creates a CopilotAction record and applies the rule to search behavior.
    Rules can be temporary (auto-expire) or permanent.

    Requires copilot access (owner or manager role).

    Args:
        body: Rule type, parameters, and optional expiry
        tenant: Current tenant context from JWT
        db: Database session

    Returns:
        ApplyRuleResponse with rule ID and confirmation

    Raises:
        400: Invalid rule type or parameters
        403: Forbidden - insufficient permissions
        500: Database error

    Example:
        POST /api/copilot/apply-rule
        {
            "rule_type": "add_synonym",
            "parameters": {"query": "oled tv", "synonyms": ["oled television"]},
            "duration_days": 30
        }
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Validate rule type
    valid_rule_types = [
        "add_synonym", "remove_synonym", "boost_product", "demote_product",
        "boost_category", "demote_category", "pin_to_query", "exclude_product",
        "zero_result_fallback", "create_bundle", "cultural_mapping"
    ]

    if body.rule_type not in valid_rule_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid rule_type. Must be one of: {', '.join(valid_rule_types)}"
        )

    # Calculate expiry
    expires_at = None
    if body.duration_days:
        expires_at = datetime.utcnow() + timedelta(days=body.duration_days)

    # Extract affected SKUs from parameters
    affected_skus = []
    if "sku" in body.parameters:
        affected_skus = [body.parameters["sku"]]
    elif "skus" in body.parameters:
        affected_skus = body.parameters["skus"]

    # Create CopilotAction record
    action = CopilotAction(
        tenant_id=tenant.tenant_id,
        actor=tenant.user_id,
        action_type=body.rule_type,
        parameters=body.parameters,
        affected_skus=affected_skus,
        expires_at=expires_at,
        estimated_impact=f"Applied via copilot by {tenant.user_id}",
    )

    db.add(action)
    await db.commit()
    await db.refresh(action)

    # Build confirmation message
    expiry_msg = f" (expires in {body.duration_days} days)" if body.duration_days else " (permanent)"
    confirmation = f"Rule '{body.rule_type}' applied successfully{expiry_msg}"

    return ApplyRuleResponse(
        rule_id=action.id,
        affected_skus=affected_skus,
        confirmation=confirmation,
    )


@router.get("/active-rules", response_model=ActiveRulesResponse)
@require_copilot_access
async def get_active_rules(
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    List all active copilot rules.

    Returns rules that have been applied and not reverted.
    Filters out expired rules.

    Requires copilot access (owner or manager role).

    Args:
        tenant: Current tenant context from JWT
        db: Database session

    Returns:
        ActiveRulesResponse with list of active rules

    Raises:
        403: Forbidden - insufficient permissions
        500: Database error

    Example:
        GET /api/copilot/active-rules
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Query active rules
    stmt = (
        select(CopilotAction)
        .where(
            and_(
                CopilotAction.reverted_at.is_(None),
                (CopilotAction.expires_at.is_(None)) | (CopilotAction.expires_at > datetime.utcnow())
            )
        )
        .order_by(CopilotAction.applied_at.desc())
    )

    result = await db.execute(stmt)
    actions = result.scalars().all()

    # Build response
    rules = [
        ActiveRule(
            id=action.id,
            action_type=action.action_type,
            parameters=action.parameters,
            applied_at=action.applied_at,
            expires_at=action.expires_at,
            estimated_impact=action.estimated_impact,
            affected_skus=action.affected_skus or [],
        )
        for action in actions
    ]

    return ActiveRulesResponse(
        rules=rules,
        total=len(rules),
    )


@router.post("/undo/{rule_id}", response_model=UndoResponse)
@require_copilot_access
async def undo_copilot_rule(
    rule_id: uuid.UUID,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """
    Undo a copilot rule.

    Sets reverted_at timestamp, effectively disabling the rule.
    The rule remains in the database for audit purposes.

    Requires copilot access (owner or manager role).

    Args:
        rule_id: Rule UUID to undo
        tenant: Current tenant context from JWT
        db: Database session

    Returns:
        UndoResponse with success status

    Raises:
        403: Forbidden - insufficient permissions
        404: Rule not found
        500: Database error

    Example:
        POST /api/copilot/undo/123e4567-e89b-12d3-a456-426614174000
    """
    await set_tenant_context(db, tenant.tenant_id)

    # Find rule
    stmt = select(CopilotAction).where(
        and_(
            CopilotAction.id == rule_id,
            CopilotAction.reverted_at.is_(None),
        )
    )

    result = await db.execute(stmt)
    action = result.scalar_one_or_none()

    if not action:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Rule {rule_id} not found or already reverted"
        )

    # Revert rule
    action.reverted_at = datetime.utcnow()
    await db.commit()

    return UndoResponse(
        success=True,
        message=f"Rule '{action.action_type}' reverted successfully",
    )
