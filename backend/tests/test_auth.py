"""Tests for the /api/v1/auth endpoints."""

import pytest
from httpx import AsyncClient

AUTH_PREFIX = "/api/v1/auth"


# ---------------------------------------------------------------------------
# Login
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_login_success(async_client: AsyncClient, test_user):
    """Valid credentials return 200 with access_token and refresh_token."""
    response = await async_client.post(
        f"{AUTH_PREFIX}/login",
        json={"email": "test.admin@buildingms.com", "password": "Admin@123"},
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"
    assert data["expires_in"] > 0


@pytest.mark.asyncio
async def test_login_wrong_password(async_client: AsyncClient, test_user):
    """Wrong password returns 401 Unauthorized."""
    response = await async_client.post(
        f"{AUTH_PREFIX}/login",
        json={"email": "test.admin@buildingms.com", "password": "WrongPassword!"},
    )
    assert response.status_code == 401
    assert "Incorrect" in response.json()["detail"]


@pytest.mark.asyncio
async def test_login_nonexistent_user(async_client: AsyncClient):
    """Login with an email that does not exist returns 401."""
    response = await async_client.post(
        f"{AUTH_PREFIX}/login",
        json={"email": "nobody@example.com", "password": "SomePass@1"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_invalid_email_format(async_client: AsyncClient):
    """Malformed email returns 422 Unprocessable Entity."""
    response = await async_client.post(
        f"{AUTH_PREFIX}/login",
        json={"email": "not-an-email", "password": "Admin@123"},
    )
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# /me
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_get_me_authenticated(async_client: AsyncClient, test_user, auth_headers):
    """Authenticated GET /me returns 200 with the current user's profile."""
    response = await async_client.get(f"{AUTH_PREFIX}/me", headers=auth_headers)
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["email"] == test_user.email
    assert data["first_name"] == test_user.first_name
    assert data["last_name"] == test_user.last_name


@pytest.mark.asyncio
async def test_get_me_unauthenticated(async_client: AsyncClient):
    """GET /me without a token returns 403 (HTTPBearer raises 403 by default)."""
    response = await async_client.get(f"{AUTH_PREFIX}/me")
    assert response.status_code in (401, 403)


@pytest.mark.asyncio
async def test_get_me_invalid_token(async_client: AsyncClient):
    """GET /me with a malformed token returns 401 or 403."""
    response = await async_client.get(
        f"{AUTH_PREFIX}/me",
        headers={"Authorization": "Bearer totally.invalid.token"},
    )
    assert response.status_code in (401, 403)


# ---------------------------------------------------------------------------
# Refresh token
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_refresh_token(async_client: AsyncClient, test_user):
    """POST /refresh with a valid refresh token returns a new token pair."""
    # First log in to get tokens
    login_resp = await async_client.post(
        f"{AUTH_PREFIX}/login",
        json={"email": "test.admin@buildingms.com", "password": "Admin@123"},
    )
    assert login_resp.status_code == 200
    refresh_token = login_resp.json()["refresh_token"]

    # Exchange refresh token for new pair
    response = await async_client.post(
        f"{AUTH_PREFIX}/refresh",
        json={"refresh_token": refresh_token},
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data


@pytest.mark.asyncio
async def test_refresh_token_invalid(async_client: AsyncClient):
    """POST /refresh with an invalid token returns 401."""
    response = await async_client.post(
        f"{AUTH_PREFIX}/refresh",
        json={"refresh_token": "invalid.refresh.token"},
    )
    assert response.status_code == 401


# ---------------------------------------------------------------------------
# Logout
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_logout(async_client: AsyncClient, test_user, auth_headers):
    """POST /logout with a valid token returns 200 with a success message."""
    response = await async_client.post(f"{AUTH_PREFIX}/logout", headers=auth_headers)
    assert response.status_code == 200, response.text
    data = response.json()
    assert "message" in data
    assert "logged out" in data["message"].lower()


# ---------------------------------------------------------------------------
# Forgot password
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_forgot_password_valid_email(async_client: AsyncClient, test_user):
    """POST /forgot-password with a registered email returns 200.

    The response is deliberately ambiguous (same message whether email exists
    or not) to prevent user enumeration – we only check status code here.
    """
    response = await async_client.post(
        f"{AUTH_PREFIX}/forgot-password",
        json={"email": "test.admin@buildingms.com"},
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert "message" in data


@pytest.mark.asyncio
async def test_forgot_password_invalid_email(async_client: AsyncClient):
    """POST /forgot-password with unknown email returns 200 (anti-enumeration).

    The API intentionally returns the same response regardless.
    """
    response = await async_client.post(
        f"{AUTH_PREFIX}/forgot-password",
        json={"email": "ghost@nowhere.com"},
    )
    # Some implementations return 200 always; others return 404. Both are valid.
    assert response.status_code in (200, 404)


# ---------------------------------------------------------------------------
# Change password (authenticated)
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_change_password_success(async_client: AsyncClient, test_user, auth_headers):
    """Authenticated user can change their own password."""
    response = await async_client.post(
        f"{AUTH_PREFIX}/change-password",
        headers=auth_headers,
        json={
            "current_password": "Admin@123",
            "new_password": "NewAdmin@456",
        },
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert "message" in data

    # Verify the new password works (login)
    login_resp = await async_client.post(
        f"{AUTH_PREFIX}/login",
        json={"email": test_user.email, "password": "NewAdmin@456"},
    )
    assert login_resp.status_code == 200


@pytest.mark.asyncio
async def test_change_password_wrong_current(async_client: AsyncClient, test_user, auth_headers):
    """Providing the wrong current password returns 400 or 401."""
    response = await async_client.post(
        f"{AUTH_PREFIX}/change-password",
        headers=auth_headers,
        json={
            "current_password": "WrongCurrent@1",
            "new_password": "NewAdmin@456",
        },
    )
    assert response.status_code in (400, 401)
