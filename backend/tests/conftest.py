"""Pytest configuration and shared fixtures for the BMS test suite."""

import asyncio
import uuid
from typing import AsyncGenerator, Dict

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.security import hash_password
from app.database import Base, get_db
from app.main import app

# ---------------------------------------------------------------------------
# Test database URL – use SQLite for isolation or override via env
# ---------------------------------------------------------------------------
import os

TEST_DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://test_user:test_password@localhost:5432/test_bms",
)

# ---------------------------------------------------------------------------
# Engine and session factory for the test database
# ---------------------------------------------------------------------------
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,
)

TestAsyncSessionLocal = async_sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


# ---------------------------------------------------------------------------
# Event loop – session-scoped so all fixtures share one loop
# ---------------------------------------------------------------------------
@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop that lasts the entire test session."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


# ---------------------------------------------------------------------------
# Database lifecycle – create all tables once, drop after session
# ---------------------------------------------------------------------------
@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_database():
    """Create all ORM tables before running tests; drop them when done."""
    import app.models  # noqa: F401 – registers all models on Base.metadata

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await test_engine.dispose()


# ---------------------------------------------------------------------------
# DB session per test – rolls back after each test for isolation
# ---------------------------------------------------------------------------
@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Provide an AsyncSession that is rolled back after each test."""
    async with TestAsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.rollback()
            await session.close()


# ---------------------------------------------------------------------------
# Override the FastAPI get_db dependency to use the test session
# ---------------------------------------------------------------------------
@pytest_asyncio.fixture
async def async_client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Return an AsyncClient bound to the FastAPI app with the test DB injected."""

    async def _override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Seed a Role fixture
# ---------------------------------------------------------------------------
@pytest_asyncio.fixture
async def superadmin_role(db_session: AsyncSession):
    """Create (or reuse) the SUPER_ADMIN role."""
    from sqlalchemy import select
    from app.models.role import Role

    result = await db_session.execute(
        select(Role).where(Role.name == "SUPER_ADMIN")
    )
    role = result.scalar_one_or_none()
    if role is None:
        role = Role(
            id=uuid.uuid4(),
            name="SUPER_ADMIN",
            description="Full system access",
            permissions={},
        )
        db_session.add(role)
        await db_session.flush()
    return role


@pytest_asyncio.fixture
async def admin_role(db_session: AsyncSession):
    """Create (or reuse) the ADMIN role."""
    from sqlalchemy import select
    from app.models.role import Role

    result = await db_session.execute(
        select(Role).where(Role.name == "ADMIN")
    )
    role = result.scalar_one_or_none()
    if role is None:
        role = Role(
            id=uuid.uuid4(),
            name="ADMIN",
            description="Building admin",
            permissions={},
        )
        db_session.add(role)
        await db_session.flush()
    return role


# ---------------------------------------------------------------------------
# Test user fixtures
# ---------------------------------------------------------------------------
@pytest_asyncio.fixture
async def test_user(db_session: AsyncSession, superadmin_role):
    """Create and persist a superadmin user for use in tests."""
    from app.models.user import User

    user = User(
        id=uuid.uuid4(),
        email="test.admin@buildingms.com",
        first_name="Test",
        last_name="Admin",
        password_hash=hash_password("Admin@123"),
        role_id=superadmin_role.id,
        is_active=True,
        is_verified=True,
    )
    db_session.add(user)
    await db_session.flush()
    return user


@pytest_asyncio.fixture
async def test_admin_user(db_session: AsyncSession, admin_role, test_building):
    """Create and persist a building-scoped admin user."""
    from app.models.user import User

    user = User(
        id=uuid.uuid4(),
        email="building.admin@buildingms.com",
        first_name="Building",
        last_name="Admin",
        password_hash=hash_password("Admin@123"),
        role_id=admin_role.id,
        building_id=test_building.id,
        is_active=True,
        is_verified=True,
    )
    db_session.add(user)
    await db_session.flush()
    return user


# ---------------------------------------------------------------------------
# Building fixture
# ---------------------------------------------------------------------------
@pytest_asyncio.fixture
async def test_building(db_session: AsyncSession, test_user):
    """Create a sample building for use in tests."""
    from app.models.building import Building

    building = Building(
        id=uuid.uuid4(),
        name="Test Sunshine Apartments",
        address="123 Test Street",
        city="Mumbai",
        state="Maharashtra",
        pincode="400001",
        total_floors=5,
        total_flats=20,
        is_active=True,
        created_by=test_user.id,
    )
    db_session.add(building)
    await db_session.flush()
    return building


# ---------------------------------------------------------------------------
# Flat fixture
# ---------------------------------------------------------------------------
@pytest_asyncio.fixture
async def test_flat(db_session: AsyncSession, test_building):
    """Create a sample flat linked to test_building."""
    from app.models.flat import Flat
    from app.constants.enums import FlatStatus, FlatType

    flat = Flat(
        id=uuid.uuid4(),
        building_id=test_building.id,
        flat_number="A101",
        floor=1,
        wing="A",
        flat_type=FlatType.TWO_BHK,
        area_sqft=950.0,
        bedrooms=2,
        bathrooms=2,
        status=FlatStatus.VACANT,
        maintenance_charge=3500.0,
    )
    db_session.add(flat)
    await db_session.flush()
    return flat


# ---------------------------------------------------------------------------
# Auth headers fixture
# ---------------------------------------------------------------------------
@pytest_asyncio.fixture
async def auth_headers(test_user) -> Dict[str, str]:
    """Return Authorization header dict for test_user (superadmin)."""
    from app.core.security import create_access_token

    token = create_access_token(
        data={
            "sub": str(test_user.id),
            "email": test_user.email,
            "role": "SUPER_ADMIN",
            "building_id": None,
        }
    )
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def admin_auth_headers(test_admin_user, test_building) -> Dict[str, str]:
    """Return Authorization header dict for building admin user."""
    from app.core.security import create_access_token

    token = create_access_token(
        data={
            "sub": str(test_admin_user.id),
            "email": test_admin_user.email,
            "role": "ADMIN",
            "building_id": str(test_building.id),
        }
    )
    return {"Authorization": f"Bearer {token}"}
