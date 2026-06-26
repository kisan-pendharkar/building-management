"""Pagination utilities – params, response model, and helper."""

import math
from typing import Generic, List, TypeVar

from fastapi import Query
from pydantic import BaseModel, Field
from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings

T = TypeVar("T")


# ---------------------------------------------------------------------------
# Pagination parameters (FastAPI dependency)
# ---------------------------------------------------------------------------

class PaginationParams:
    """Common query-string pagination parameters injected as a dependency."""

    def __init__(
        self,
        page: int = Query(default=1, ge=1, description="Page number (1-indexed)"),
        page_size: int = Query(
            default=settings.default_page_size,
            ge=1,
            le=settings.max_page_size,
            description="Number of records per page",
        ),
    ) -> None:
        self.page = page
        self.page_size = page_size

    @property
    def offset(self) -> int:
        """SQL OFFSET derived from page and page_size."""
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        """SQL LIMIT – same as page_size."""
        return self.page_size


# ---------------------------------------------------------------------------
# Generic paginated response schema
# ---------------------------------------------------------------------------

class PaginatedResponse(BaseModel, Generic[T]):
    """Envelope returned by all list endpoints."""

    items: List[T] = Field(description="Page of result items")
    total: int = Field(description="Total number of matching records")
    page: int = Field(description="Current page number")
    page_size: int = Field(description="Number of items per page")
    total_pages: int = Field(description="Total number of pages")
    has_next: bool = Field(description="True if there is a next page")
    has_prev: bool = Field(description="True if there is a previous page")

    model_config = {"arbitrary_types_allowed": True}


# ---------------------------------------------------------------------------
# Helper function
# ---------------------------------------------------------------------------

async def paginate(
    session: AsyncSession,
    query: Select,
    params: PaginationParams,
) -> PaginatedResponse:
    """Execute *query* with pagination and return a :class:`PaginatedResponse`.

    Args:
        session: Active async DB session.
        query:   SQLAlchemy select statement (without LIMIT / OFFSET).
        params:  Pagination parameters from the request.

    Returns:
        A :class:`PaginatedResponse` with items and metadata.
    """
    # Count total matching rows (strip any existing ORDER BY for performance)
    count_query = select(func.count()).select_from(query.order_by(None).subquery())
    total_result = await session.execute(count_query)
    total: int = total_result.scalar_one()

    # Fetch the actual page
    paged_query = query.offset(params.offset).limit(params.limit)
    result = await session.execute(paged_query)
    items = result.scalars().all()

    total_pages = math.ceil(total / params.page_size) if total > 0 else 1

    return PaginatedResponse(
        items=list(items),
        total=total,
        page=params.page,
        page_size=params.page_size,
        total_pages=total_pages,
        has_next=params.page < total_pages,
        has_prev=params.page > 1,
    )
