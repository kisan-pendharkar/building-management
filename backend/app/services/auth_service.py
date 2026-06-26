"""Authentication service handling login, tokens, and password management."""

import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.schemas.auth import TokenResponse, UserProfile, UserProfileUpdate


class AuthService:
    async def login(
        self, email: str, password: str, db: AsyncSession
    ) -> TokenResponse:
        """Authenticate user and return JWT tokens."""
        result = await db.execute(
            select(User).where(User.email == email.lower(), User.deleted_at.is_(None))
        )
        user = result.scalar_one_or_none()

        if not user or not verify_password(password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is deactivated.",
            )

        token_data = {
            "sub": str(user.id),
            "email": user.email,
            "role": user.role.name if user.role else "MEMBER",
            "building_id": str(user.building_id) if user.building_id else None,
        }
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)

        user.refresh_token = refresh_token
        user.last_login = datetime.now(timezone.utc)
        db.add(user)
        await db.flush()

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=settings.access_token_expire_minutes * 60,
        )

    async def refresh_token(
        self, refresh_token: str, db: AsyncSession
    ) -> TokenResponse:
        """Issue new token pair from a valid refresh token."""
        payload = decode_token(refresh_token)
        if payload.get("token_type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type.",
            )

        user_id = payload.get("sub")
        result = await db.execute(
            select(User).where(
                User.id == user_id,
                User.refresh_token == refresh_token,
                User.deleted_at.is_(None),
            )
        )
        user = result.scalar_one_or_none()
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token.",
            )

        token_data = {
            "sub": str(user.id),
            "email": user.email,
            "role": user.role.name if user.role else "MEMBER",
            "building_id": str(user.building_id) if user.building_id else None,
        }
        new_access = create_access_token(token_data)
        new_refresh = create_refresh_token(token_data)

        user.refresh_token = new_refresh
        db.add(user)
        await db.flush()

        return TokenResponse(
            access_token=new_access,
            refresh_token=new_refresh,
            token_type="bearer",
            expires_in=settings.access_token_expire_minutes * 60,
        )

    async def logout(self, user_id: UUID, db: AsyncSession) -> None:
        """Invalidate the user's refresh token."""
        result = await db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        if user:
            user.refresh_token = None
            db.add(user)
            await db.flush()

    async def forgot_password(self, email: str, db: AsyncSession) -> None:
        """Generate a password reset token (token stored; email sending is async task)."""
        result = await db.execute(
            select(User).where(User.email == email.lower(), User.deleted_at.is_(None))
        )
        user = result.scalar_one_or_none()
        if not user:
            # Do not reveal if email exists
            return

        token = secrets.token_urlsafe(32)
        user.reset_token = token
        user.reset_token_expiry = datetime.now(timezone.utc) + timedelta(hours=24)
        db.add(user)
        await db.flush()

        # Trigger async email task (import here to avoid circular deps)
        try:
            from app.workers.email_tasks import send_password_reset_email
            send_password_reset_email.delay(user.email, token)
        except Exception:
            pass  # Email is best-effort

    async def reset_password(
        self, token: str, new_password: str, db: AsyncSession
    ) -> None:
        """Reset password using a valid reset token."""
        result = await db.execute(
            select(User).where(User.reset_token == token, User.deleted_at.is_(None))
        )
        user = result.scalar_one_or_none()

        if not user or not user.reset_token_expiry:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired reset token.",
            )

        if datetime.now(timezone.utc) > user.reset_token_expiry:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Reset token has expired.",
            )

        user.password_hash = hash_password(new_password)
        user.reset_token = None
        user.reset_token_expiry = None
        user.refresh_token = None
        db.add(user)
        await db.flush()

    async def change_password(
        self,
        user_id: UUID,
        current: str,
        new: str,
        db: AsyncSession,
    ) -> None:
        """Change password for authenticated user."""
        result = await db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()

        if not user or not verify_password(current, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect.",
            )

        user.password_hash = hash_password(new)
        user.refresh_token = None  # Force re-login
        db.add(user)
        await db.flush()

    async def get_user_profile(self, user_id: UUID, db: AsyncSession) -> UserProfile:
        """Fetch user profile by id."""
        result = await db.execute(
            select(User).where(User.id == user_id, User.deleted_at.is_(None))
        )
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )
        return UserProfile(
            id=user.id,
            email=user.email,
            phone=user.phone,
            first_name=user.first_name,
            last_name=user.last_name,
            role_name=user.role.name if user.role else None,
            building_id=user.building_id,
            profile_photo=user.profile_photo,
            is_active=user.is_active,
            is_verified=user.is_verified,
        )

    async def update_user_profile(
        self, user_id: UUID, data: dict, db: AsyncSession
    ) -> UserProfile:
        """Update basic profile fields for a user."""
        result = await db.execute(
            select(User).where(User.id == user_id, User.deleted_at.is_(None))
        )
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )
        for field, value in data.items():
            if hasattr(user, field) and value is not None:
                setattr(user, field, value)
        db.add(user)
        await db.flush()
        await db.refresh(user)

        return UserProfile(
            id=user.id,
            email=user.email,
            phone=user.phone,
            first_name=user.first_name,
            last_name=user.last_name,
            role_name=user.role.name if user.role else None,
            building_id=user.building_id,
            profile_photo=user.profile_photo,
            is_active=user.is_active,
            is_verified=user.is_verified,
        )
