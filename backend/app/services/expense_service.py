"""Expense service handling CRUD and approval for society expenses."""

import os
from datetime import date
from typing import Optional
from uuid import UUID

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.constants.enums import ExpenseStatus
from app.core.pagination import PaginationParams, paginate
from app.models.expense import Expense
from app.repositories.expense_repository import ExpenseRepository
from app.schemas.common import PaginatedResponse
from app.schemas.expense import (
    ExpenseCreate,
    ExpenseResponse,
    ExpenseSummary,
    ExpenseUpdate,
)


class ExpenseService:
    async def create(
        self,
        data: ExpenseCreate,
        created_by: UUID,
        db: AsyncSession,
    ) -> ExpenseResponse:
        """Create a new expense record."""
        repo = ExpenseRepository(db)
        obj = data.model_dump()
        obj["created_by"] = created_by
        expense = await repo.create(obj)
        return ExpenseResponse.model_validate(expense)

    async def get_list(
        self,
        params: PaginationParams,
        building_id: Optional[UUID] = None,
        category: Optional[str] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        db: AsyncSession = None,
    ) -> PaginatedResponse[ExpenseResponse]:
        """Paginated list of expenses with optional filters."""
        query = select(Expense).where(Expense.deleted_at.is_(None)).order_by(
            Expense.expense_date.desc()
        )
        if building_id:
            query = query.where(Expense.building_id == building_id)
        if category:
            query = query.where(Expense.category == category)
        if date_from:
            query = query.where(Expense.expense_date >= date_from)
        if date_to:
            query = query.where(Expense.expense_date <= date_to)

        page = await paginate(db, query, params)
        return PaginatedResponse.create(
            items=[ExpenseResponse.model_validate(e) for e in page.items],
            total=page.total,
            page=page.page,
            page_size=page.page_size,
        )

    async def get_by_id(self, expense_id: UUID, db: AsyncSession) -> ExpenseResponse:
        """Get single expense by id."""
        repo = ExpenseRepository(db)
        expense = await repo.get_or_404(expense_id)
        return ExpenseResponse.model_validate(expense)

    async def update(
        self, expense_id: UUID, data: ExpenseUpdate, db: AsyncSession
    ) -> ExpenseResponse:
        """Update an expense record."""
        repo = ExpenseRepository(db)
        expense = await repo.update(expense_id, data.model_dump(exclude_none=True))
        return ExpenseResponse.model_validate(expense)

    async def delete(self, expense_id: UUID, db: AsyncSession) -> None:
        """Soft-delete an expense."""
        repo = ExpenseRepository(db)
        await repo.soft_delete(expense_id)

    async def approve(
        self, expense_id: UUID, approved_by: UUID, db: AsyncSession
    ) -> ExpenseResponse:
        """Approve a pending expense."""
        repo = ExpenseRepository(db)
        expense = await repo.get_or_404(expense_id)
        if expense.status == ExpenseStatus.APPROVED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Expense is already approved.",
            )
        updated = await repo.update(
            expense_id,
            {"status": ExpenseStatus.APPROVED, "approved_by": approved_by},
        )
        return ExpenseResponse.model_validate(updated)

    async def get_summary(
        self, building_id: UUID, year: int, db: AsyncSession
    ) -> ExpenseSummary:
        """Return summary with category breakdown and monthly trend."""
        repo = ExpenseRepository(db)
        by_category = await repo.get_by_category_summary(building_id, year)
        monthly_trend = await repo.get_monthly_trend(building_id, months=12)
        total_amount = sum(by_category.values())
        return ExpenseSummary(
            total_amount=total_amount,
            by_category=by_category,
            monthly_trend=monthly_trend,
        )
