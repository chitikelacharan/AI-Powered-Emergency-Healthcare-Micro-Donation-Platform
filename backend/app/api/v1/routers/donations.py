"""
LifeLink India — Donations API Router
=======================================
Micro-donation flow with Razorpay test integration,
UPI simulation, receipt generation, and real-time updates.
"""

import uuid
from decimal import Decimal
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.core.database import get_db
from app.core.security import get_current_user_payload, require_roles, UserRole
from app.models.models import Campaign, Donation, Payment, Receipt, User
from app.schemas.schemas import (
    DonationCreateRequest, DonationResponse,
    PaymentInitResponse, DonationReceiptResponse
)
from app.services.donation_service import DonationService

router = APIRouter()


@router.post("/initiate", summary="Initiate a donation payment")
async def initiate_donation(
    data: DonationCreateRequest,
    payload: dict = Depends(get_current_user_payload),
    db: AsyncSession = Depends(get_db),
):
    """
    Create a Razorpay test order and return payment details.
    Supports: UPI, Card, Netbanking, Wallet, Simulation.

    Quick amounts: ₹1, ₹5, ₹10, ₹20, ₹50, ₹100, Custom
    """
    service = DonationService(db)
    return await service.initiate_donation(
        donor_id=payload["sub"],
        data=data,
    )


@router.post("/confirm", summary="Confirm donation after payment")
async def confirm_donation(
    payment_id: str,
    razorpay_payment_id: str = "",
    razorpay_signature: str = "",
    background_tasks: BackgroundTasks = BackgroundTasks(),
    payload: dict = Depends(get_current_user_payload),
    db: AsyncSession = Depends(get_db),
):
    """
    Confirm payment and update campaign raised amount.
    Triggers: receipt generation, real-time WebSocket update, notifications.
    """
    service = DonationService(db)
    return await service.confirm_donation(
        payment_id=payment_id,
        razorpay_payment_id=razorpay_payment_id,
        razorpay_signature=razorpay_signature,
        donor_id=payload["sub"],
        background_tasks=background_tasks,
    )


@router.get("/my-history", summary="Get my donation history")
async def get_my_donations(
    page: int = 1,
    page_size: int = 20,
    payload: dict = Depends(get_current_user_payload),
    db: AsyncSession = Depends(get_db),
):
    """Get authenticated user's full donation history."""
    service = DonationService(db)
    return await service.get_donor_history(
        donor_id=payload["sub"],
        page=page,
        page_size=page_size,
    )


@router.get("/receipt/{donation_id}", summary="Download donation receipt")
async def get_receipt(
    donation_id: uuid.UUID,
    payload: dict = Depends(get_current_user_payload),
    db: AsyncSession = Depends(get_db),
):
    """Get/generate PDF receipt for a donation."""
    service = DonationService(db)
    return await service.get_or_generate_receipt(
        donation_id=str(donation_id),
        donor_id=payload["sub"],
    )


@router.get("/campaign/{campaign_id}/donors", summary="Get campaign donors")
async def get_campaign_donors(
    campaign_id: uuid.UUID,
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db),
):
    """Get list of donors for a campaign (anonymous donors shown as 'Anonymous Donor')."""
    result = await db.execute(
        select(Donation, User)
        .join(User, Donation.donor_id == User.id, isouter=True)
        .where(
            Donation.campaign_id == campaign_id,
            Donation.status == "success"
        )
        .order_by(Donation.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    rows = result.all()
    donors = []
    for donation, user in rows:
        donors.append({
            "amount": float(donation.amount),
            "message": donation.message,
            "donor_name": "Anonymous Donor" if donation.is_anonymous else (user.full_name if user else "Unknown"),
            "donated_at": donation.created_at.isoformat(),
        })

    return {"donors": donors, "page": page}


@router.get("/leaderboard", summary="Get top donors leaderboard")
async def get_leaderboard(
    period: str = "all",  # all, month, week
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
):
    """
    Get top donors leaderboard.
    Calculates total donations, campaign count, and badges.
    """
    from sqlalchemy import func
    from datetime import timedelta

    query = (
        select(
            User.id,
            User.full_name,
            User.profile_image,
            func.sum(Donation.amount).label("total_donated"),
            func.count(Donation.campaign_id.distinct()).label("campaigns_supported"),
            func.count(Donation.id).label("donation_count"),
        )
        .join(Donation, User.id == Donation.donor_id)
        .where(Donation.status == "success", Donation.is_anonymous == False)
    )

    if period == "month":
        since = datetime.now(timezone.utc) - timedelta(days=30)
        query = query.where(Donation.created_at >= since)
    elif period == "week":
        since = datetime.now(timezone.utc) - timedelta(days=7)
        query = query.where(Donation.created_at >= since)

    query = query.group_by(User.id, User.full_name, User.profile_image)
    query = query.order_by(func.sum(Donation.amount).desc())
    query = query.limit(limit)

    result = await db.execute(query)
    rows = result.all()

    leaderboard = []
    for i, row in enumerate(rows, 1):
        badge = _get_donor_badge(float(row.total_donated), row.donation_count)
        leaderboard.append({
            "rank": i,
            "user_id": str(row.id),
            "name": row.full_name,
            "profile_image": row.profile_image,
            "total_donated": float(row.total_donated),
            "campaigns_supported": row.campaigns_supported,
            "donation_count": row.donation_count,
            "badge": badge,
        })

    return {"leaderboard": leaderboard, "period": period}


def _get_donor_badge(total: float, count: int) -> dict:
    """Calculate donor badge based on total donations."""
    if total >= 100000:
        return {"name": "Legendary Lifesaver", "icon": "🏆", "color": "gold"}
    elif total >= 10000:
        return {"name": "Hero Donor", "icon": "⭐", "color": "silver"}
    elif total >= 1000:
        return {"name": "Community Champion", "icon": "💚", "color": "green"}
    elif count >= 50:
        return {"name": "Consistent Helper", "icon": "🤝", "color": "blue"}
    elif count >= 10:
        return {"name": "Regular Donor", "icon": "❤️", "color": "red"}
    else:
        return {"name": "Kind Soul", "icon": "🌟", "color": "purple"}
