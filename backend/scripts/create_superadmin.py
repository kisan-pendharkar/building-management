#!/usr/bin/env python
"""Interactive script to create a superadmin user.

Usage:
    python scripts/create_superadmin.py
    # or from Docker:
    docker-compose exec backend python scripts/create_superadmin.py
"""

import asyncio
import getpass
import re
import sys
import os
import uuid

# ---------------------------------------------------------------------------
# Ensure the /app directory is on sys.path when run inside the container
# ---------------------------------------------------------------------------
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlalchemy import select

from app.database import AsyncSessionLocal, init_db
from app.models import User, Role  # noqa: F401 – registers all models
from app.core.security import hash_password


# ---------------------------------------------------------------------------
# Validators
# ---------------------------------------------------------------------------

EMAIL_RE = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")
PASSWORD_RE = re.compile(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$")


def _validate_email(email: str) -> str:
    email = email.strip().lower()
    if not EMAIL_RE.match(email):
        raise ValueError("Invalid email format.")
    return email


def _validate_name(name: str, field: str) -> str:
    name = name.strip()
    if not name:
        raise ValueError(f"{field} cannot be empty.")
    if len(name) > 100:
        raise ValueError(f"{field} must be 100 characters or fewer.")
    return name


def _validate_password(password: str) -> str:
    if not PASSWORD_RE.match(password):
        raise ValueError(
            "Password must be at least 8 characters and contain:\n"
            "  - at least one uppercase letter (A-Z)\n"
            "  - at least one lowercase letter (a-z)\n"
            "  - at least one digit (0-9)"
        )
    return password


def _prompt(label: str, secret: bool = False) -> str:
    """Prompt the user for input, optionally masking it."""
    if secret:
        return getpass.getpass(f"{label}: ")
    return input(f"{label}: ")


# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------

async def _get_superadmin_role(session) -> Role:
    """Return the SUPER_ADMIN role, creating it if it does not exist."""
    result = await session.execute(select(Role).where(Role.name == "SUPER_ADMIN"))
    role = result.scalar_one_or_none()
    if role is None:
        role = Role(
            id=uuid.uuid4(),
            name="SUPER_ADMIN",
            description="Full system access – platform level",
            permissions={},
        )
        session.add(role)
        await session.flush()
        print("  [+] SUPER_ADMIN role created automatically.")
    return role


async def _check_email_taken(session, email: str) -> bool:
    result = await session.execute(
        select(User).where(User.email == email, User.deleted_at.is_(None))
    )
    return result.scalar_one_or_none() is not None


async def _create_user(
    session,
    email: str,
    password: str,
    first_name: str,
    last_name: str,
    role: Role,
) -> User:
    user = User(
        id=uuid.uuid4(),
        email=email,
        first_name=first_name,
        last_name=last_name,
        password_hash=hash_password(password),
        role_id=role.id,
        is_active=True,
        is_verified=True,
    )
    session.add(user)
    await session.flush()
    return user


# ---------------------------------------------------------------------------
# Interactive prompts
# ---------------------------------------------------------------------------

def _collect_inputs() -> dict:
    """Interactively collect and validate user inputs."""
    print("\n" + "=" * 60)
    print("  Create Superadmin – Building Management System")
    print("=" * 60 + "\n")

    # Email
    while True:
        try:
            email = _validate_email(_prompt("Email address"))
            break
        except ValueError as exc:
            print(f"  Error: {exc}")

    # First name
    while True:
        try:
            first_name = _validate_name(_prompt("First name"), "First name")
            break
        except ValueError as exc:
            print(f"  Error: {exc}")

    # Last name
    while True:
        try:
            last_name = _validate_name(_prompt("Last name"), "Last name")
            break
        except ValueError as exc:
            print(f"  Error: {exc}")

    # Password
    while True:
        try:
            password = _validate_password(_prompt("Password (min 8 chars, upper+lower+digit)", secret=True))
        except ValueError as exc:
            print(f"  Error: {exc}")
            continue

        confirm = _prompt("Confirm password", secret=True)
        if password != confirm:
            print("  Error: Passwords do not match.")
            continue
        break

    return {
        "email": email,
        "first_name": first_name,
        "last_name": last_name,
        "password": password,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

async def main() -> None:
    inputs = _collect_inputs()

    # Ensure tables exist
    await init_db()

    async with AsyncSessionLocal() as session:
        # Check duplicate
        if await _check_email_taken(session, inputs["email"]):
            print(f"\n  Error: A user with email '{inputs['email']}' already exists.")
            sys.exit(1)

        role = await _get_superadmin_role(session)
        user = await _create_user(
            session,
            email=inputs["email"],
            password=inputs["password"],
            first_name=inputs["first_name"],
            last_name=inputs["last_name"],
            role=role,
        )
        await session.commit()

    print("\n" + "=" * 60)
    print("  Superadmin created successfully!")
    print("=" * 60)
    print(f"  Name:  {user.first_name} {user.last_name}")
    print(f"  Email: {user.email}")
    print(f"  ID:    {user.id}")
    print("\n  You can now log in at:")
    print("    http://localhost:3000")
    print("    http://localhost:8000/docs")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
