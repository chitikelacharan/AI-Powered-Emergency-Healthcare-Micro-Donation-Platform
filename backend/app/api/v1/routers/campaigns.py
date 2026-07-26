"""
LifeLink India — Campaigns API Router
=======================================
Public and authenticated endpoints for browsing,
searching, filtering, and managing donation campaigns.
"""

from typing import Optional
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import get_current_user_payload, require_roles, UserRole
from app.models.models import Campaign, Patient, User
from app.schemas.schemas import (
    CampaignResponse, CampaignListResponse, PaginatedResponse
)

router = APIRouter()


@router.get("", summary="Browse all active campaigns")
async def get_campaigns(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    disease: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    is_emergency: Optional[bool] = Query(None),
    min_amount: Optional[Decimal] = Query(None),
    max_amount: Optional[Decimal] = Query(None),
    sort_by: str = Query("created_at", pattern="^(created_at|raised_amount|priority|deadline)$"),
    db: AsyncSession = Depends(get_db),
):
    """
    Browse all active campaigns with search and filtering.

    - Search by title, disease, patient name
    - Filter by state, disease, priority, amount range, emergency status
    - Sort by date, raised amount, priority, or deadline
    """
    query = select(Campaign).where(Campaign.status == "active")

    # ─── Filters ──────────────────────────────────────────
    if search:
        search_term = f"%{search}%"
        query = query.where(
            or_(
                Campaign.title.ilike(search_term),
                Campaign.disease_category.ilike(search_term),
                Campaign.ai_summary.ilike(search_term),
            )
        )

    if state:
        query = query.where(Campaign.state == state)

    if disease:
        query = query.where(Campaign.disease_category.ilike(f"%{disease}%"))

    if priority:
        query = query.where(Campaign.priority == priority)

    if is_emergency is not None:
        query = query.where(Campaign.is_emergency == is_emergency)

    if min_amount:
        query = query.where(Campaign.goal_amount >= min_amount)

    if max_amount:
        query = query.where(Campaign.goal_amount <= max_amount)

    # ─── Count ────────────────────────────────────────────
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # ─── Sort ─────────────────────────────────────────────
    sort_map = {
        "created_at": Campaign.created_at.desc(),
        "raised_amount": Campaign.raised_amount.desc(),
        "priority": Campaign.priority.asc(),
        "deadline": Campaign.deadline.asc(),
    }
    query = query.order_by(sort_map.get(sort_by, Campaign.created_at.desc()))

    # ─── Paginate ─────────────────────────────────────────
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    campaigns = result.scalars().all()

    return PaginatedResponse(
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        data=[CampaignListResponse.model_validate(c) for c in campaigns],
    )


@router.get("/emergency", summary="Get emergency campaigns")
async def get_emergency_campaigns(
    limit: int = Query(5, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
):
    """Get top emergency campaigns sorted by urgency."""
    result = await db.execute(
        select(Campaign)
        .where(Campaign.status == "active", Campaign.is_emergency == True)
        .order_by(Campaign.priority.asc(), Campaign.deadline.asc())
        .limit(limit)
    )
    campaigns = result.scalars().all()
    return [CampaignListResponse.model_validate(c) for c in campaigns]


@router.get("/featured", summary="Get featured campaigns")
async def get_featured_campaigns(
    limit: int = Query(6, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
):
    """Get featured campaigns for homepage display."""
    result = await db.execute(
        select(Campaign)
        .where(Campaign.status == "active", Campaign.is_featured == True)
        .order_by(Campaign.raised_amount.desc())
        .limit(limit)
    )
    campaigns = result.scalars().all()
    return [CampaignListResponse.model_validate(c) for c in campaigns]


@router.get("/{campaign_id}", summary="Get campaign details")
async def get_campaign_detail(
    campaign_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get full campaign details including patient AI summary and donation progress."""
    result = await db.execute(
        select(Campaign).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()

    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    return CampaignResponse.model_validate(campaign)


@router.get("/stats/overview", summary="Campaign overview statistics")
async def get_campaign_stats(db: AsyncSession = Depends(get_db)):
    """Platform-wide campaign statistics for homepage counters."""
    from sqlalchemy import func

    stats = await db.execute(
        select(
            func.count(Campaign.id).label("total"),
            func.count(Campaign.id).filter(Campaign.status == "active").label("active"),
            func.sum(Campaign.raised_amount).label("total_raised"),
            func.sum(Campaign.donor_count).label("total_donors"),
        )
    )
    row = stats.first()

    return {
        "total_campaigns": row.total or 0,
        "active_campaigns": row.active or 0,
        "total_raised": float(row.total_raised or 0),
        "total_donors": row.total_donors or 0,
        "lives_impacted": row.total or 0,
    }
