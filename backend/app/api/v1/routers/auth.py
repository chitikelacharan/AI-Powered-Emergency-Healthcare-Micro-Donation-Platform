"""
LifeLink India — Auth API Router
==================================
Authentication endpoints: register, login, OTP, refresh,
forgot/reset password, logout.
"""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user_payload
from app.services.auth_service import AuthService
from app.schemas.schemas import (
    RegisterRequest, LoginRequest, TokenResponse,
    OTPVerifyRequest, ForgotPasswordRequest, ResetPasswordRequest,
    RefreshTokenRequest
)

router = APIRouter()


@router.post("/register", status_code=201, summary="Register new user")
async def register(
    data: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Register a new user account.

    **Roles:** citizen, patient, hospital, government, admin

    Returns user ID and sends OTP to registered email (demo mode shows OTP in response).
    """
    service = AuthService(db)
    return await service.register(data)


@router.post("/verify-otp", summary="Verify email OTP")
async def verify_otp(
    data: OTPVerifyRequest,
    db: AsyncSession = Depends(get_db),
):
    """Verify the 6-digit OTP sent to user's email after registration."""
    service = AuthService(db)
    return await service.verify_otp(data.email, data.otp)


@router.post("/login", response_model=TokenResponse, summary="Login")
async def login(
    data: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Authenticate user and receive JWT access + refresh tokens.

    Returns access token (30 min) and refresh token (7 days).
    """
    service = AuthService(db)
    return await service.login(data)


@router.post("/refresh", summary="Refresh access token")
async def refresh_token(
    data: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
):
    """Use a valid refresh token to get a new access token."""
    service = AuthService(db)
    return await service.refresh_access_token(data.refresh_token)


@router.post("/logout", summary="Logout user")
async def logout(
    payload: dict = Depends(get_current_user_payload),
    db: AsyncSession = Depends(get_db),
):
    """Revoke the current user's refresh token."""
    service = AuthService(db)
    return await service.logout(payload["sub"])


@router.post("/forgot-password", summary="Request password reset")
async def forgot_password(
    data: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    """Send password reset email with secure token (demo shows token in response)."""
    service = AuthService(db)
    return await service.forgot_password(data.email)


@router.post("/reset-password", summary="Reset password with token")
async def reset_password(
    data: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    """Reset password using the token received via email."""
    service = AuthService(db)
    return await service.reset_password(data.token, data.new_password)


@router.get("/me", summary="Get current user profile")
async def get_me(
    payload: dict = Depends(get_current_user_payload),
    db: AsyncSession = Depends(get_db),
):
    """Return the authenticated user's profile."""
    from sqlalchemy import select
    from app.models.models import User
    import uuid

    result = await db.execute(
        select(User).where(User.id == uuid.UUID(payload["sub"]))
    )
    user = result.scalar_one_or_none()
    if not user:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="User not found")

    from app.schemas.schemas import UserPublic
    return UserPublic.model_validate(user)
