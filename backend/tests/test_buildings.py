"""Tests for the /api/v1/buildings endpoints."""

import uuid

import pytest
from httpx import AsyncClient

BUILDINGS_PREFIX = "/api/v1/buildings"


# ---------------------------------------------------------------------------
# Helper payloads
# ---------------------------------------------------------------------------

def _new_building_payload(**overrides) -> dict:
    return {
        "name": f"Test Tower {uuid.uuid4().hex[:6]}",
        "address": "456 Integration Test Road",
        "city": "Pune",
        "state": "Maharashtra",
        "pincode": "411001",
        "total_floors": 8,
        "total_flats": 32,
        "contact_email": "contact@testtower.com",
        "contact_phone": "9876543210",
        **overrides,
    }


# ---------------------------------------------------------------------------
# Create building
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_create_building_superadmin(
    async_client: AsyncClient, auth_headers: dict
):
    """Superadmin can create a building – should return 201 with building data."""
    payload = _new_building_payload()
    response = await async_client.post(
        BUILDINGS_PREFIX,
        headers=auth_headers,
        json=payload,
    )
    assert response.status_code == 201, response.text
    data = response.json()
    assert data["name"] == payload["name"]
    assert data["city"] == payload["city"]
    assert "id" in data
    assert data["is_active"] is True


@pytest.mark.asyncio
async def test_create_building_admin_forbidden(
    async_client: AsyncClient, admin_auth_headers: dict
):
    """A building-scoped ADMIN cannot create a new building – should return 403."""
    response = await async_client.post(
        BUILDINGS_PREFIX,
        headers=admin_auth_headers,
        json=_new_building_payload(),
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_create_building_unauthenticated(async_client: AsyncClient):
    """Unauthenticated request returns 403 (HTTPBearer)."""
    response = await async_client.post(
        BUILDINGS_PREFIX,
        json=_new_building_payload(),
    )
    assert response.status_code in (401, 403)


@pytest.mark.asyncio
async def test_create_building_duplicate_name(
    async_client: AsyncClient, auth_headers: dict, test_building
):
    """Creating a building with the same name returns 409 Conflict."""
    response = await async_client.post(
        BUILDINGS_PREFIX,
        headers=auth_headers,
        json=_new_building_payload(name=test_building.name),
    )
    assert response.status_code == 409


# ---------------------------------------------------------------------------
# List buildings
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_list_buildings(
    async_client: AsyncClient, auth_headers: dict, test_building
):
    """GET /buildings returns 200 with a paginated list."""
    response = await async_client.get(BUILDINGS_PREFIX, headers=auth_headers)
    assert response.status_code == 200, response.text
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert "page_size" in data
    assert isinstance(data["items"], list)
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_list_buildings_pagination(
    async_client: AsyncClient, auth_headers: dict
):
    """Pagination parameters are respected."""
    response = await async_client.get(
        f"{BUILDINGS_PREFIX}?page=1&page_size=5",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["page"] == 1
    assert data["page_size"] == 5
    assert len(data["items"]) <= 5


# ---------------------------------------------------------------------------
# Get building by ID
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_get_building_by_id(
    async_client: AsyncClient, auth_headers: dict, test_building
):
    """GET /buildings/{id} returns 200 with building detail and stats."""
    response = await async_client.get(
        f"{BUILDINGS_PREFIX}/{test_building.id}",
        headers=auth_headers,
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["id"] == str(test_building.id)
    assert data["name"] == test_building.name


@pytest.mark.asyncio
async def test_get_building_not_found(
    async_client: AsyncClient, auth_headers: dict
):
    """GET /buildings/{non_existent_id} returns 404."""
    non_existent = uuid.uuid4()
    response = await async_client.get(
        f"{BUILDINGS_PREFIX}/{non_existent}",
        headers=auth_headers,
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_building_invalid_uuid(
    async_client: AsyncClient, auth_headers: dict
):
    """GET /buildings/not-a-uuid returns 422 Unprocessable Entity."""
    response = await async_client.get(
        f"{BUILDINGS_PREFIX}/not-a-uuid",
        headers=auth_headers,
    )
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# Update building
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_update_building(
    async_client: AsyncClient, auth_headers: dict, test_building
):
    """PUT /buildings/{id} returns 200 with the updated data."""
    updated_city = "Nagpur"
    response = await async_client.put(
        f"{BUILDINGS_PREFIX}/{test_building.id}",
        headers=auth_headers,
        json={"city": updated_city},
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["city"] == updated_city
    assert data["id"] == str(test_building.id)


@pytest.mark.asyncio
async def test_update_building_not_found(
    async_client: AsyncClient, auth_headers: dict
):
    """PUT /buildings/{non_existent_id} returns 404."""
    response = await async_client.put(
        f"{BUILDINGS_PREFIX}/{uuid.uuid4()}",
        headers=auth_headers,
        json={"city": "Nowhere"},
    )
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# Delete building
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_delete_building(
    async_client: AsyncClient, auth_headers: dict
):
    """DELETE /buildings/{id} returns 204; subsequent GET returns 404."""
    # Create a building to delete
    create_resp = await async_client.post(
        BUILDINGS_PREFIX,
        headers=auth_headers,
        json=_new_building_payload(),
    )
    assert create_resp.status_code == 201
    building_id = create_resp.json()["id"]

    # Delete it
    delete_resp = await async_client.delete(
        f"{BUILDINGS_PREFIX}/{building_id}",
        headers=auth_headers,
    )
    assert delete_resp.status_code == 204

    # Verify it's gone
    get_resp = await async_client.get(
        f"{BUILDINGS_PREFIX}/{building_id}",
        headers=auth_headers,
    )
    assert get_resp.status_code == 404
