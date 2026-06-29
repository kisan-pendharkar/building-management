"""Authentication API routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_active_user, get_db_session
from app.schemas.auth import (
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LoginRequest,
    RefreshTokenRequest,
    ResetPasswordRequest,
    TokenResponse,
    UserProfile,
    UserProfileUpdate,
)
from app.schemas.common import MessageResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])
_service = AuthService()


@router.post("/login", response_model=TokenResponse)
async def login(
    data: LoginRequest,
    db: AsyncSession = Depends(get_db_session),
):
    """Authenticate with email/password and receive JWT tokens."""
    return await _service.login(data.email, data.password, db)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    data: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db_session),
):
    """Exchange a refresh token for a new token pair."""
    return await _service.refresh_token(data.refresh_token, db)


@router.post("/logout", response_model=MessageResponse)
async def logout(
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Invalidate the current user's refresh token."""
    await _service.logout(current_user.id, db)
    return MessageResponse(message="Successfully logged out.")


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(
    data: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_db_session),
):
    """Request a password reset email."""
    await _service.forgot_password(data.email, db)
    return MessageResponse(message="If the email exists, a reset link has been sent.")


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(
    data: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db_session),
):
    """Reset password using a valid reset token."""
    await _service.reset_password(data.token, data.new_password, db)
    return MessageResponse(message="Password has been reset successfully.")


@router.post("/change-password", response_model=MessageResponse)
async def change_password(
    data: ChangePasswordRequest,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Change the password for the authenticated user."""
    await _service.change_password(
        current_user.id, data.current_password, data.new_password, db
    )
    return MessageResponse(message="Password changed successfully.")


@router.get("/me", response_model=UserProfile)
async def get_me(
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Return the authenticated user's profile."""
    return await _service.get_user_profile(current_user.id, db)


@router.put("/me", response_model=UserProfile)
async def update_me(
    data: UserProfileUpdate,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Update the authenticated user's profile."""
    return await _service.update_user_profile(
        current_user.id, data.model_dump(exclude_none=True), db
    )
