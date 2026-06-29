"""Repository for Income model operations."""

from datetime import date
from decimal import Decimal
from typing import Any, Dict, List, Optional
from uuid import UUID

from sqlalchemy import extract, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.income import Income
from app.repositories.base_repository import BaseRepository


class IncomeRepository(BaseRepository[Income]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Income, db)

    async def get_by_building(
        self,
        building_id: UUID,
        source: Optional[str] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
    ) -> List[Income]:
        """Get income records for a building with optional filters."""
        query = select(Income).where(
            Income.building_id == building_id,
            Income.deleted_at.is_(None),
        )
        if source:
            query = query.where(Income.source == source)
        if date_from:
            query = query.where(Income.income_date >= date_from)
        if date_to:
            query = query.where(Income.income_date <= date_to)
        result = await self.db.execute(
            query.order_by(Income.income_date.desc())
        )
        return list(result.scalars().all())

    async def get_monthly_total(
        self, building_id: UUID, month: int, year: int
    ) -> Decimal:
        """Return the total income for a building in a specific month/year."""
        result = await self.db.execute(
            select(func.sum(Income.amount)).where(
                Income.building_id == building_id,
                Income.deleted_at.is_(None),
                extract("month", Income.income_date) == month,
                extract("year", Income.income_date) == year,
            )
        )
        total = result.scalar_one()
        return Decimal(str(total)) if total else Decimal("0")

    async def get_monthly_trend(
        self, building_id: UUID, months: int = 12
    ) -> List[Dict[str, Any]]:
        """Return monthly income totals for the last N months."""
        result = await self.db.execute(
            select(
                extract("year", Income.income_date).label("year"),
                extract("month", Income.income_date).label("month"),
                func.sum(Income.amount).label("total"),
            ).where(
                Income.building_id == building_id,
                Income.deleted_at.is_(None),
            ).group_by(
                extract("year", Income.income_date),
                extract("month", Income.income_date),
            ).order_by(
                extract("year", Income.income_date).desc(),
                extract("month", Income.income_date).desc(),
            ).limit(months)
        )
        rows = result.all()
        return [
            {"year": int(r.year), "month": int(r.month), "total": float(r.total)}
            for r in reversed(rows)
        ]
