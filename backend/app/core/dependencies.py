"""Reusable FastAPI dependencies for auth, DB, and resource lookup."""

import uuid
from typing import AsyncGenerator, List, Optional

from fastapi import Depends, HTTPException, Path, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import UserRole
from app.core.security import extract_token_data
from app.database import get_db

_bearer = HTTPBearer(auto_error=True)


# ---------------------------------------------------------------------------
# Database session
# ---------------------------------------------------------------------------

async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Alias for :func:`app.database.get_db` that can be used as a dependency."""
    async for session in get_db():
        yield session


# ---------------------------------------------------------------------------
# Current user
# ---------------------------------------------------------------------------

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
    session: AsyncSession = Depends(get_db_session),
):
    """Decode the Bearer token and return the matching User ORM object.

    Raises:
        HTTPException 401 if the token is invalid.
        HTTPException 404 if the user no longer exists.
    """
    from app.models.user import User  # local import to avoid circular deps

    token_data = extract_token_data(credentials.credentials)

    result = await session.execute(
        select(User).where(User.id == token_data.user_id)
    )
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return user


async def get_current_active_user(
    current_user=Depends(get_current_user),
):
    """Like :func:`get_current_user` but also checks that the account is active.

    Raises:
        HTTPException 403 if the account is inactive.
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account has been deactivated.",
        )
    return current_user


# ---------------------------------------------------------------------------
# Role guard factory
# ---------------------------------------------------------------------------

def require_role(*roles: UserRole):
    """Return a dependency that asserts the current user has one of *roles*.

    Usage::

        @router.get("/admin-only")
        async def admin_only(user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN))):
            ...
    """

    async def _check_role(current_user=Depends(get_current_active_user)):
        if current_user.role is None or current_user.role.name not in {r.value for r in roles}:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    f"This operation requires one of the following roles: "
                    f"{', '.join(r.value for r in roles)}"
                ),
            )
        return current_user

    return _check_role


# ---------------------------------------------------------------------------
# Building lookup
# ---------------------------------------------------------------------------

async def get_building_or_404(
    building_id: uuid.UUID = Path(..., description="UUID of the building"),
    session: AsyncSession = Depends(get_db_session),
):
    """Fetch a Building by path parameter *building_id* or raise 404.

    Args:
        building_id: UUID from the URL path.
        session:     Active DB session.

    Returns:
        The :class:`~app.models.building.Building` ORM instance.

    Raises:
        HTTPException 404 if not found.
    """
    from app.models.building import Building  # local import to avoid circular deps

    result = await session.execute(
        select(Building).where(
            Building.id == building_id,
            Building.deleted_at.is_(None),
        )
    )
    building = result.scalar_one_or_none()
    if building is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Building with id '{building_id}' was not found.",
        )
    return building


async def get_optional_building_id(
    current_user=Depends(get_current_active_user),
) -> Optional[uuid.UUID]:
    """Return the building_id scoped to the current user.

    Super-admins have no building scope (returns ``None``).
    All other users are scoped to their assigned building.
    """
    if current_user.role and current_user.role.name == UserRole.SUPER_ADMIN.value:
        return None
    return current_user.building_id
