"""Income service handling CRUD for society income records."""

from datetime import date
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.pagination import PaginationParams, paginate
from app.models.income import Income
from app.repositories.income_repository import IncomeRepository
from app.schemas.common import PaginatedResponse
from app.schemas.income import (
    IncomeCreate,
    IncomeResponse,
    IncomeSummary,
    IncomeUpdate,
)


class IncomeService:
    async def create(
        self,
        data: IncomeCreate,
        received_by: UUID,
        db: AsyncSession,
    ) -> IncomeResponse:
        """Create a new income record."""
        repo = IncomeRepository(db)
        obj = data.model_dump()
        obj["received_by"] = received_by
        income = await repo.create(obj)
        return IncomeResponse.model_validate(income)

    async def get_list(
        self,
        params: PaginationParams,
        building_id: Optional[UUID] = None,
        source: Optional[str] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        db: AsyncSession = None,
    ) -> PaginatedResponse[IncomeResponse]:
        """Paginated list of income records with optional filters."""
        query = select(Income).where(Income.deleted_at.is_(None)).order_by(
            Income.income_date.desc()
        )
        if building_id:
            query = query.where(Income.building_id == building_id)
        if source:
            query = query.where(Income.source == source)
        if date_from:
            query = query.where(Income.income_date >= date_from)
        if date_to:
            query = query.where(Income.income_date <= date_to)

        page = await paginate(db, query, params)
        return PaginatedResponse.create(
            items=[IncomeResponse.model_validate(i) for i in page.items],
            total=page.total,
            page=page.page,
            page_size=page.page_size,
        )

    async def get_by_id(self, income_id: UUID, db: AsyncSession) -> IncomeResponse:
        """Get single income record."""
        repo = IncomeRepository(db)
        income = await repo.get_or_404(income_id)
        return IncomeResponse.model_validate(income)

    async def update(
        self, income_id: UUID, data: IncomeUpdate, db: AsyncSession
    ) -> IncomeResponse:
        """Update an income record."""
        repo = IncomeRepository(db)
        income = await repo.update(income_id, data.model_dump(exclude_none=True))
        return IncomeResponse.model_validate(income)

    async def delete(self, income_id: UUID, db: AsyncSession) -> None:
        """Soft-delete an income record."""
        repo = IncomeRepository(db)
        await repo.soft_delete(income_id)

    async def get_summary(
        self, building_id: UUID, year: int, db: AsyncSession
    ) -> IncomeSummary:
        """Return summary with source breakdown and monthly trend."""
        from sqlalchemy import extract, func
        from app.models.income import Income

        # By source
        result = await db.execute(
            select(Income.source, func.sum(Income.amount)).where(
                Income.building_id == building_id,
                Income.deleted_at.is_(None),
                extract("year", Income.income_date) == year,
            ).group_by(Income.source)
        )
        by_source = {row[0]: float(row[1]) for row in result.all()}

        repo = IncomeRepository(db)
        monthly_trend = await repo.get_monthly_trend(building_id, months=12)
        total_amount = sum(by_source.values())

        return IncomeSummary(
            total_amount=total_amount,
            by_source=by_source,
            monthly_trend=monthly_trend,
        )
