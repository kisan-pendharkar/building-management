"""Building service handling CRUD and business logic for buildings."""

import os
import uuid
from typing import Optional
from uuid import UUID

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.pagination import PaginationParams, paginate
from app.models.building import Building
from app.repositories.building_repository import BuildingRepository
from app.repositories.expense_repository import ExpenseRepository
from app.repositories.income_repository import IncomeRepository
from app.schemas.building import (
    BuildingCreate,
    BuildingResponse,
    BuildingUpdate,
    BuildingWithStats,
)
from app.schemas.common import PaginatedResponse
from sqlalchemy import select


class BuildingService:
    async def create(
        self, data: BuildingCreate, created_by: UUID, db: AsyncSession
    ) -> BuildingResponse:
        """Create a new building, checking for duplicate name/registration."""
        repo = BuildingRepository(db)

        if await repo.get_by_name(data.name):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"A building with name '{data.name}' already exists.",
            )

        obj_in = data.model_dump()
        obj_in["created_by"] = created_by

        building = await repo.create(obj_in)
        return BuildingResponse.model_validate(building)

    async def get_list(
        self, params: PaginationParams, db: AsyncSession
    ) -> PaginatedResponse[BuildingResponse]:
        """Return a paginated list of active buildings."""
        query = (
            select(Building)
            .where(Building.deleted_at.is_(None))
            .order_by(Building.name)
        )
        page = await paginate(db, query, params)
        return PaginatedResponse.create(
            items=[BuildingResponse.model_validate(b) for b in page.items],
            total=page.total,
            page=page.page,
            page_size=page.page_size,
        )

    async def get_by_id(
        self, building_id: UUID, db: AsyncSession
    ) -> BuildingWithStats:
        """Return building with occupancy and financial stats."""
        repo = BuildingRepository(db)
        stats = await repo.get_with_stats(building_id)
        building = stats["building"]

        from datetime import date
        today = date.today()
        income_repo = IncomeRepository(db)
        expense_repo = ExpenseRepository(db)

        monthly_income = float(
            await income_repo.get_monthly_total(building_id, today.month, today.year)
        )
        monthly_expenses = float(
            await expense_repo.get_monthly_total(building_id, today.month, today.year)
        )

        response = BuildingWithStats.model_validate(building)
        response.total_members = stats["total_members"]
        response.occupied_flats = stats["occupied_flats"]
        response.vacant_flats = stats["vacant_flats"]
        response.monthly_income = monthly_income
        response.monthly_expenses = monthly_expenses
        return response

    async def update(
        self, building_id: UUID, data: BuildingUpdate, db: AsyncSession
    ) -> BuildingResponse:
        """Update building fields."""
        repo = BuildingRepository(db)
        building = await repo.update(
            building_id,
            data.model_dump(exclude_none=True),
        )
        return BuildingResponse.model_validate(building)

    async def delete(self, building_id: UUID, db: AsyncSession) -> None:
        """Soft-delete a building."""
        repo = BuildingRepository(db)
        await repo.soft_delete(building_id)

    async def upload_logo(
        self, building_id: UUID, file: UploadFile, db: AsyncSession
    ) -> str:
        """Save a building logo and return the file path."""
        if file.content_type not in settings.allowed_image_types:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"File type '{file.content_type}' is not allowed.",
            )

        upload_dir = os.path.join(settings.upload_dir, "logos")
        os.makedirs(upload_dir, exist_ok=True)

        ext = file.filename.rsplit(".", 1)[-1] if "." in file.filename else "jpg"
        filename = f"{building_id}.{ext}"
        file_path = os.path.join(upload_dir, filename)

        contents = await file.read()
        with open(file_path, "wb") as f:
            f.write(contents)

        repo = BuildingRepository(db)
        await repo.update(building_id, {"logo": file_path})
        return file_path
