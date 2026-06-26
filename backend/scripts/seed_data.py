#!/usr/bin/env python
"""Seed initial data for the Building Management System.

Creates:
  - Roles: SUPER_ADMIN, ADMIN, MANAGER, MEMBER, STAFF
  - Superadmin user: admin@buildingms.com / Admin@123
  - Sample building: "Sunshine Apartments"
  - 10 flats: A101 – A110
  - 5 sample members

Usage:
    python scripts/seed_data.py
    # or from Docker:
    docker-compose exec backend python scripts/seed_data.py
"""

import asyncio
import sys
import os
import uuid
from datetime import date

# ---------------------------------------------------------------------------
# Ensure the /app directory is on sys.path when run inside the container
# ---------------------------------------------------------------------------
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlalchemy import select

from app.database import AsyncSessionLocal, init_db
from app.models import (  # noqa: F401 – registers all models
    User,
    Role,
    Building,
    Flat,
    Member,
)
from app.constants.enums import FlatStatus, FlatType, MemberType
from app.core.security import hash_password


# ---------------------------------------------------------------------------
# Seed data definitions
# ---------------------------------------------------------------------------

ROLES = [
    {"name": "SUPER_ADMIN", "description": "Full system access – platform level"},
    {"name": "ADMIN", "description": "Full access within an assigned building"},
    {"name": "MANAGER", "description": "Day-to-day operations within a building"},
    {"name": "MEMBER", "description": "Resident / flat owner or tenant"},
    {"name": "STAFF", "description": "Building staff (security, cleaner, etc.)"},
]

SAMPLE_MEMBERS = [
    {
        "first_name": "Ramesh",
        "last_name": "Sharma",
        "email": "ramesh.sharma@example.com",
        "phone": "9123456701",
        "member_type": MemberType.OWNER,
        "flat_number": "A101",
    },
    {
        "first_name": "Priya",
        "last_name": "Patel",
        "email": "priya.patel@example.com",
        "phone": "9123456702",
        "member_type": MemberType.OWNER,
        "flat_number": "A102",
    },
    {
        "first_name": "Arjun",
        "last_name": "Mehta",
        "email": "arjun.mehta@example.com",
        "phone": "9123456703",
        "member_type": MemberType.TENANT,
        "flat_number": "A103",
    },
    {
        "first_name": "Sunita",
        "last_name": "Gupta",
        "email": "sunita.gupta@example.com",
        "phone": "9123456704",
        "member_type": MemberType.OWNER,
        "flat_number": "A104",
    },
    {
        "first_name": "Vikram",
        "last_name": "Singh",
        "email": "vikram.singh@example.com",
        "phone": "9123456705",
        "member_type": MemberType.CO_OWNER,
        "flat_number": "A105",
    },
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

async def _get_or_create_role(session, name: str, description: str) -> Role:
    result = await session.execute(select(Role).where(Role.name == name))
    role = result.scalar_one_or_none()
    if role is None:
        role = Role(id=uuid.uuid4(), name=name, description=description, permissions={})
        session.add(role)
        await session.flush()
        print(f"  [+] Role created: {name}")
    else:
        print(f"  [=] Role exists:  {name}")
    return role


async def _get_or_create_superadmin(
    session, role: Role, email: str, password: str
) -> User:
    result = await session.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if user is None:
        user = User(
            id=uuid.uuid4(),
            email=email,
            first_name="System",
            last_name="Admin",
            password_hash=hash_password(password),
            role_id=role.id,
            is_active=True,
            is_verified=True,
        )
        session.add(user)
        await session.flush()
        print(f"  [+] Superadmin created: {email}")
    else:
        print(f"  [=] Superadmin exists:  {email}")
    return user


async def _get_or_create_building(session, name: str, created_by: uuid.UUID) -> Building:
    result = await session.execute(select(Building).where(Building.name == name))
    building = result.scalar_one_or_none()
    if building is None:
        building = Building(
            id=uuid.uuid4(),
            name=name,
            address="42, Park View Road, Andheri West",
            city="Mumbai",
            state="Maharashtra",
            pincode="400053",
            total_floors=10,
            total_flats=10,
            registration_no="MH-2024-SUNSHINE-001",
            year_built=2018,
            contact_email="admin@sunshineapts.com",
            contact_phone="9000000001",
            amenities={
                "gym": True,
                "swimming_pool": True,
                "clubhouse": True,
                "parking": True,
                "cctv": True,
                "power_backup": True,
            },
            is_active=True,
            created_by=created_by,
        )
        session.add(building)
        await session.flush()
        print(f"  [+] Building created: {name}")
    else:
        print(f"  [=] Building exists:  {name}")
    return building


async def _create_flats(session, building: Building) -> dict:
    """Create flats A101–A110. Returns a map of flat_number -> Flat."""
    flat_map: dict = {}
    flat_types = [
        FlatType.ONE_BHK,
        FlatType.TWO_BHK,
        FlatType.TWO_BHK,
        FlatType.THREE_BHK,
        FlatType.THREE_BHK,
        FlatType.TWO_BHK,
        FlatType.TWO_BHK,
        FlatType.STUDIO,
        FlatType.TWO_BHK,
        FlatType.PENTHOUSE,
    ]
    areas = [650, 950, 950, 1200, 1200, 950, 980, 450, 900, 2500]

    for i in range(1, 11):
        flat_number = f"A10{i}" if i < 10 else "A110"
        result = await session.execute(
            select(Flat).where(
                Flat.building_id == building.id, Flat.flat_number == flat_number
            )
        )
        flat = result.scalar_one_or_none()
        if flat is None:
            flat = Flat(
                id=uuid.uuid4(),
                building_id=building.id,
                flat_number=flat_number,
                floor=1,
                wing="A",
                flat_type=flat_types[i - 1],
                area_sqft=float(areas[i - 1]),
                bedrooms=2 if flat_types[i - 1] == FlatType.TWO_BHK else (
                    1 if flat_types[i - 1] == FlatType.ONE_BHK else (
                        3 if flat_types[i - 1] == FlatType.THREE_BHK else (
                            4 if flat_types[i - 1] == FlatType.PENTHOUSE else 0
                        )
                    )
                ),
                bathrooms=2,
                status=FlatStatus.VACANT,
                maintenance_charge=3500.0 + (i * 100),
                is_for_rent=False,
                is_for_sale=False,
            )
            session.add(flat)
            await session.flush()
            print(f"  [+] Flat created: {flat_number}")
        else:
            print(f"  [=] Flat exists:  {flat_number}")
        flat_map[flat_number] = flat

    return flat_map


async def _create_members(session, building: Building, flat_map: dict) -> None:
    """Create sample members linked to their flats."""
    for member_data in SAMPLE_MEMBERS:
        flat_number = member_data["flat_number"]
        flat = flat_map.get(flat_number)
        if flat is None:
            print(f"  [!] Flat {flat_number} not found – skipping member {member_data['first_name']}")
            continue

        result = await session.execute(
            select(Member).where(
                Member.email == member_data["email"],
                Member.deleted_at.is_(None),
            )
        )
        member = result.scalar_one_or_none()
        if member is None:
            member = Member(
                id=uuid.uuid4(),
                flat_id=flat.id,
                building_id=building.id,
                first_name=member_data["first_name"],
                last_name=member_data["last_name"],
                email=member_data["email"],
                phone=member_data["phone"],
                member_type=member_data["member_type"],
                move_in_date=date(2023, 1, 1),
                is_active=True,
            )
            session.add(member)

            # Mark flat as occupied
            flat.status = FlatStatus.OCCUPIED
            session.add(flat)
            await session.flush()
            print(f"  [+] Member created: {member_data['first_name']} {member_data['last_name']} -> {flat_number}")
        else:
            print(f"  [=] Member exists:  {member_data['first_name']} {member_data['last_name']}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

async def main() -> None:
    print("\n" + "=" * 60)
    print("  Building Management System – Seeding Initial Data")
    print("=" * 60)

    # Ensure tables exist (no-op if Alembic migrations already ran)
    await init_db()

    async with AsyncSessionLocal() as session:
        print("\n[1] Creating roles...")
        roles = {}
        for role_def in ROLES:
            role = await _get_or_create_role(session, role_def["name"], role_def["description"])
            roles[role_def["name"]] = role

        print("\n[2] Creating superadmin user...")
        superadmin_email = "admin@buildingms.com"
        superadmin_password = "Admin@123"
        superadmin = await _get_or_create_superadmin(
            session,
            roles["SUPER_ADMIN"],
            superadmin_email,
            superadmin_password,
        )

        print("\n[3] Creating sample building...")
        building = await _get_or_create_building(
            session, "Sunshine Apartments", superadmin.id
        )

        print("\n[4] Creating flats (A101–A110)...")
        flat_map = await _create_flats(session, building)

        print("\n[5] Creating sample members...")
        await _create_members(session, building, flat_map)

        await session.commit()

    print("\n" + "=" * 60)
    print("  Seed data loaded successfully!")
    print("=" * 60)
    print("\n  Default login credentials:")
    print(f"    Email:    {superadmin_email}")
    print(f"    Password: {superadmin_password}")
    print("\n  Access:")
    print("    API Docs:  http://localhost:8000/docs")
    print("    Frontend:  http://localhost:3000")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
