"""
LifeLink India — Authentication Service
=========================================
Business logic for user registration, login,
OTP verification, and token management.
"""

import uuid
from datetime import datetime, timezone, timedelta
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from fastapi import HTTPException, status
from loguru import logger

from app.models.models import User
from app.core.security import (
    hash_password, verify_password,
    create_access_token, create_refresh_token, decode_token,
    generate_otp, generate_secure_token,
    UserRole
)
from app.core.config import settings
from app.schemas.schemas import RegisterRequest, LoginRequest, TokenResponse, UserPublic
from app.core.redis_client import redis_client


class AuthService:
    """Handles all authentication business logic."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(self, data: RegisterRequest) -> dict:
        """Register a new user and send OTP verification."""
        # Check email uniqueness
        existing = await self.db.execute(
            select(User).where(User.email == data.email, User.is_deleted == False)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered"
            )

        # Check phone uniqueness
        if data.phone:
            phone_check = await self.db.execute(
                select(User).where(User.phone == data.phone, User.is_deleted == False)
            )
            if phone_check.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Phone number already registered"
                )

        # Create user
        otp = generate_otp()
        otp_expires = datetime.now(timezone.utc) + timedelta(minutes=10)

        user = User(
            id=uuid.uuid4(),
            email=data.email,
            phone=data.phone,
            full_name=data.full_name,
            hashed_password=hash_password(data.password),
            role=data.role,
            state=data.state,
            otp_secret=otp,
            otp_expires_at=otp_expires,
        )
        self.db.add(user)
        await self.db.flush()

        # Cache OTP in Redis (backup)
        await redis_client.setex(
            f"otp:{user.email}",
            600,  # 10 minutes
            otp
        )

        # TODO: Send actual email in production
        logger.info(f"📧 OTP for {data.email}: {otp} (demo mode)")

        return {
            "user_id": str(user.id),
            "email": user.email,
            "message": f"Registration successful. OTP sent to {data.email}. [Demo: {otp}]"
        }

    async def verify_otp(self, email: str, otp: str) -> dict:
        """Verify email OTP and activate account."""
        result = await self.db.execute(
            select(User).where(User.email == email, User.is_deleted == False)
        )
        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if user.is_email_verified:
            raise HTTPException(status_code=400, detail="Email already verified")

        # Check OTP validity
        if user.otp_secret != otp:
            raise HTTPException(status_code=400, detail="Invalid OTP")

        if user.otp_expires_at and user.otp_expires_at < datetime.now(timezone.utc):
            raise HTTPException(status_code=400, detail="OTP expired")

        # Mark verified
        user.is_email_verified = True
        user.otp_secret = None
        user.otp_expires_at = None

        # Remove from Redis
        await redis_client.delete(f"otp:{email}")

        return {"message": "Email verified successfully. You can now login."}

    async def login(self, data: LoginRequest) -> TokenResponse:
        """Authenticate user and return JWT tokens."""
        result = await self.db.execute(
            select(User).where(User.email == data.email, User.is_deleted == False)
        )
        user = result.scalar_one_or_none()

        if not user or not verify_password(data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        if not user.is_active:
            raise HTTPException(status_code=403, detail="Account is deactivated")

        if not user.is_email_verified:
            raise HTTPException(status_code=403, detail="Email not verified. Please verify your email first.")

        # Generate tokens
        access_token = create_access_token(
            subject=user.id,
            role=user.role,
            extra_data={"name": user.full_name}
        )
        refresh_token = create_refresh_token(subject=user.id, role=user.role)

        # Store refresh token in Redis
        await redis_client.setex(
            f"refresh:{str(user.id)}",
            settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
            refresh_token
        )

        # Update last login
        user.last_login = datetime.now(timezone.utc)

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=UserPublic.model_validate(user)
        )

    async def refresh_access_token(self, refresh_token: str) -> dict:
        """Issue a new access token using a valid refresh token."""
        try:
            from jose import JWTError
            payload = decode_token(refresh_token)
            if payload.get("type") != "refresh":
                raise HTTPException(status_code=401, detail="Invalid refresh token")

            user_id = payload["sub"]

            # Validate against Redis store
            stored = await redis_client.get(f"refresh:{user_id}")
            if not stored or stored != refresh_token:
                raise HTTPException(status_code=401, detail="Refresh token revoked or invalid")

            # Fetch user
            result = await self.db.execute(
                select(User).where(User.id == uuid.UUID(user_id))
            )
            user = result.scalar_one_or_none()
            if not user or not user.is_active:
                raise HTTPException(status_code=401, detail="User not found or inactive")

            new_access_token = create_access_token(
                subject=user.id,
                role=user.role,
                extra_data={"name": user.full_name}
            )
            return {
                "access_token": new_access_token,
                "token_type": "bearer",
                "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
            }

        except Exception as e:
            raise HTTPException(status_code=401, detail=str(e))

    async def logout(self, user_id: str) -> dict:
        """Revoke refresh token on logout."""
        await redis_client.delete(f"refresh:{user_id}")
        return {"message": "Logged out successfully"}

    async def forgot_password(self, email: str) -> dict:
        """Send password reset token."""
        result = await self.db.execute(
            select(User).where(User.email == email, User.is_deleted == False)
        )
        user = result.scalar_one_or_none()

        # Always return success to prevent email enumeration
        if not user:
            return {"message": "If the email exists, a reset link has been sent"}

        token = generate_secure_token()
        user.password_reset_token = token
        user.password_reset_expires = datetime.now(timezone.utc) + timedelta(hours=1)

        logger.info(f"🔑 Password reset token for {email}: {token} (demo mode)")
        return {
            "message": f"Reset link sent to {email}. [Demo token: {token}]"
        }

    async def reset_password(self, token: str, new_password: str) -> dict:
        """Reset password using valid reset token."""
        result = await self.db.execute(
            select(User).where(
                User.password_reset_token == token,
                User.is_deleted == False
            )
        )
        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(status_code=400, detail="Invalid reset token")

        if user.password_reset_expires < datetime.now(timezone.utc):
            raise HTTPException(status_code=400, detail="Reset token expired")

        user.hashed_password = hash_password(new_password)
        user.password_reset_token = None
        user.password_reset_expires = None

        return {"message": "Password reset successful"}
