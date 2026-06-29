"""Repository for Expense model operations."""

from datetime import date
from decimal import Decimal
from typing import Any, Dict, List, Optional
from uuid import UUID

from sqlalchemy import extract, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.expense import Expense
from app.repositories.base_repository import BaseRepository


class ExpenseRepository(BaseRepository[Expense]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Expense, db)

    async def get_by_building(
        self,
        building_id: UUID,
        category: Optional[str] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
    ) -> List[Expense]:
        """Get expenses for a building with optional filters."""
        query = select(Expense).where(
            Expense.building_id == building_id,
            Expense.deleted_at.is_(None),
        )
        if category:
            query = query.where(Expense.category == category)
        if date_from:
            query = query.where(Expense.expense_date >= date_from)
        if date_to:
            query = query.where(Expense.expense_date <= date_to)
        result = await self.db.execute(
            query.order_by(Expense.expense_date.desc())
        )
        return list(result.scalars().all())

    async def get_monthly_total(
        self, building_id: UUID, month: int, year: int
    ) -> Decimal:
        """Return the total expenses for a building in a specific month/year."""
        result = await self.db.execute(
            select(func.sum(Expense.amount)).where(
                Expense.building_id == building_id,
                Expense.deleted_at.is_(None),
                extract("month", Expense.expense_date) == month,
                extract("year", Expense.expense_date) == year,
            )
        )
        total = result.scalar_one()
        return Decimal(str(total)) if total else Decimal("0")

    async def get_by_category_summary(
        self, building_id: UUID, year: int
    ) -> Dict[str, Any]:
        """Return total expenses grouped by category for a given year."""
        result = await self.db.execute(
            select(Expense.category, func.sum(Expense.amount)).where(
                Expense.building_id == building_id,
                Expense.deleted_at.is_(None),
                extract("year", Expense.expense_date) == year,
            ).group_by(Expense.category)
        )
        return {row[0]: float(row[1]) for row in result.all()}

    async def get_monthly_trend(
        self, building_id: UUID, months: int = 12
    ) -> List[Dict[str, Any]]:
        """Return monthly expense totals for the last N months."""
        result = await self.db.execute(
            select(
                extract("year", Expense.expense_date).label("year"),
                extract("month", Expense.expense_date).label("month"),
                func.sum(Expense.amount).label("total"),
            ).where(
                Expense.building_id == building_id,
                Expense.deleted_at.is_(None),
            ).group_by(
                extract("year", Expense.expense_date),
                extract("month", Expense.expense_date),
            ).order_by(
                extract("year", Expense.expense_date).desc(),
                extract("month", Expense.expense_date).desc(),
            ).limit(months)
        )
        rows = result.all()
        return [
            {"year": int(r.year), "month": int(r.month), "total": float(r.total)}
            for r in reversed(rows)
        ]
