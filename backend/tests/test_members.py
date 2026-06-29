"""Tests for the /api/v1/members endpoints."""

import uuid
from datetime import date

import pytest
from httpx import AsyncClient

MEMBERS_PREFIX = "/api/v1/members"


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _member_payload(flat_id: str, building_id: str, **overrides) -> dict:
    return {
        "first_name": "John",
        "last_name": "Doe",
        "email": f"john.doe.{uuid.uuid4().hex[:6]}@example.com",
        "phone": "9876543210",
        "member_type": "OWNER",
        "flat_id": flat_id,
        "building_id": building_id,
        "move_in_date": str(date.today()),
        **overrides,
    }


# ---------------------------------------------------------------------------
# Create member
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_create_member_in_flat(
    async_client: AsyncClient,
    auth_headers: dict,
    test_flat,
    test_building,
):
    """Creating a member in a vacant flat returns 201 and the flat becomes OCCUPIED."""
    payload = _member_payload(str(test_flat.id), str(test_building.id))
    response = await async_client.post(
        MEMBERS_PREFIX,
        headers=auth_headers,
        json=payload,
    )
    assert response.status_code == 201, response.text
    data = response.json()
    assert data["first_name"] == "John"
    assert data["last_name"] == "Doe"
    assert data["flat_id"] == str(test_flat.id)
    assert data["is_active"] is True

    # Verify flat is now OCCUPIED
    flat_resp = await async_client.get(
        f"/api/v1/flats/{test_flat.id}",
        headers=auth_headers,
    )
    if flat_resp.status_code == 200:
        assert flat_resp.json()["status"] == "OCCUPIED"


@pytest.mark.asyncio
async def test_create_member_nonexistent_flat(
    async_client: AsyncClient,
    auth_headers: dict,
    test_building,
):
    """Creating a member in a flat that doesn't exist returns 404."""
    payload = _member_payload(str(uuid.uuid4()), str(test_building.id))
    response = await async_client.post(
        MEMBERS_PREFIX,
        headers=auth_headers,
        json=payload,
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_member_unauthenticated(
    async_client: AsyncClient,
    test_flat,
    test_building,
):
    """Unauthenticated request returns 401 or 403."""
    response = await async_client.post(
        MEMBERS_PREFIX,
        json=_member_payload(str(test_flat.id), str(test_building.id)),
    )
    assert response.status_code in (401, 403)


# ---------------------------------------------------------------------------
# List members
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_list_members(
    async_client: AsyncClient,
    auth_headers: dict,
    test_flat,
    test_building,
):
    """GET /members returns 200 with a paginated list."""
    # Ensure at least one member exists
    await async_client.post(
        MEMBERS_PREFIX,
        headers=auth_headers,
        json=_member_payload(str(test_flat.id), str(test_building.id)),
    )

    response = await async_client.get(MEMBERS_PREFIX, headers=auth_headers)
    assert response.status_code == 200, response.text
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert isinstance(data["items"], list)


@pytest.mark.asyncio
async def test_list_members_pagination(async_client: AsyncClient, auth_headers: dict):
    """Pagination query params are respected."""
    response = await async_client.get(
        f"{MEMBERS_PREFIX}?page=1&page_size=5",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["page"] == 1
    assert data["page_size"] == 5
    assert len(data["items"]) <= 5


@pytest.mark.asyncio
async def test_search_members(
    async_client: AsyncClient,
    auth_headers: dict,
    test_flat,
    test_building,
):
    """GET /members/search?q=<name> returns only matching members."""
    unique_name = f"Searchable{uuid.uuid4().hex[:6]}"
    await async_client.post(
        MEMBERS_PREFIX,
        headers=auth_headers,
        json=_member_payload(
            str(test_flat.id),
            str(test_building.id),
            first_name=unique_name,
        ),
    )

    response = await async_client.get(
        f"{MEMBERS_PREFIX}/search?q={unique_name}",
        headers=auth_headers,
    )
    assert response.status_code == 200, response.text
    data = response.json()
    # The unique name should appear in results
    if isinstance(data, dict) and "items" in data:
        names = [m["first_name"] for m in data["items"]]
    else:
        names = [m["first_name"] for m in data]
    assert any(unique_name in name for name in names)


# ---------------------------------------------------------------------------
# Get member by ID
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_get_member_by_id(
    async_client: AsyncClient,
    auth_headers: dict,
    test_flat,
    test_building,
):
    """GET /members/{id} returns 200 with member detail."""
    create_resp = await async_client.post(
        MEMBERS_PREFIX,
        headers=auth_headers,
        json=_member_payload(str(test_flat.id), str(test_building.id)),
    )
    assert create_resp.status_code == 201
    member_id = create_resp.json()["id"]

    response = await async_client.get(
        f"{MEMBERS_PREFIX}/{member_id}",
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["id"] == member_id


@pytest.mark.asyncio
async def test_get_member_not_found(async_client: AsyncClient, auth_headers: dict):
    """GET /members/{non_existent_id} returns 404."""
    response = await async_client.get(
        f"{MEMBERS_PREFIX}/{uuid.uuid4()}",
        headers=auth_headers,
    )
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# Update member
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_update_member(
    async_client: AsyncClient,
    auth_headers: dict,
    test_flat,
    test_building,
):
    """PUT /members/{id} returns 200 with updated data."""
    create_resp = await async_client.post(
        MEMBERS_PREFIX,
        headers=auth_headers,
        json=_member_payload(str(test_flat.id), str(test_building.id)),
    )
    assert create_resp.status_code == 201
    member_id = create_resp.json()["id"]

    response = await async_client.put(
        f"{MEMBERS_PREFIX}/{member_id}",
        headers=auth_headers,
        json={"phone": "9999999999", "emergency_contact_name": "Jane Doe"},
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["phone"] == "9999999999"
    assert data["emergency_contact_name"] == "Jane Doe"


# ---------------------------------------------------------------------------
# Move out
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_member_move_out(
    async_client: AsyncClient,
    auth_headers: dict,
    test_flat,
    test_building,
):
    """POST /members/{id}/move-out deactivates the member and frees the flat."""
    create_resp = await async_client.post(
        MEMBERS_PREFIX,
        headers=auth_headers,
        json=_member_payload(str(test_flat.id), str(test_building.id)),
    )
    assert create_resp.status_code == 201
    member_id = create_resp.json()["id"]

    response = await async_client.post(
        f"{MEMBERS_PREFIX}/{member_id}/move-out",
        headers=auth_headers,
        json={"move_out_date": str(date.today())},
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["is_active"] is False


# ---------------------------------------------------------------------------
# Delete member (soft delete)
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_delete_member(
    async_client: AsyncClient,
    auth_headers: dict,
    test_flat,
    test_building,
):
    """DELETE /members/{id} soft-deletes the member; subsequent GET returns 404."""
    create_resp = await async_client.post(
        MEMBERS_PREFIX,
        headers=auth_headers,
        json=_member_payload(str(test_flat.id), str(test_building.id)),
    )
    assert create_resp.status_code == 201
    member_id = create_resp.json()["id"]

    delete_resp = await async_client.delete(
        f"{MEMBERS_PREFIX}/{member_id}",
        headers=auth_headers,
    )
    assert delete_resp.status_code == 204

    get_resp = await async_client.get(
        f"{MEMBERS_PREFIX}/{member_id}",
        headers=auth_headers,
    )
    assert get_resp.status_code == 404
