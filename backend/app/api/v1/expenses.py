"""Expense management API routes."""

import os
from datetime import date
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.constants.enums import UserRole
from app.core.dependencies import get_current_active_user, get_db_session, require_role
from app.core.pagination import PaginationParams
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.expense import (
    ExpenseCreate,
    ExpenseResponse,
    ExpenseSummary,
    ExpenseUpdate,
)
from app.services.expense_service import ExpenseService

router = APIRouter(prefix="/expenses", tags=["Expenses"])
_service = ExpenseService()


@router.get("", response_model=PaginatedResponse[ExpenseResponse])
async def list_expenses(
    params: PaginationParams = Depends(),
    building_id: Optional[UUID] = Query(default=None),
    category: Optional[str] = Query(default=None),
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """List expenses with optional filters."""
    return await _service.get_list(params, building_id, category, date_from, date_to, db)


@router.post("", response_model=ExpenseResponse, status_code=201)
async def create_expense(
    data: ExpenseCreate,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.MANAGER)),
    db: AsyncSession = Depends(get_db_session),
):
    """Create a new expense record."""
    return await _service.create(data, current_user.id, db)


@router.get("/summary", response_model=ExpenseSummary)
async def get_summary(
    building_id: UUID = Query(...),
    year: Optional[int] = Query(default=None),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get expense summary by category and monthly trend."""
    from datetime import datetime
    y = year or datetime.now().year
    return await _service.get_summary(building_id, y, db)


@router.get("/{expense_id}", response_model=ExpenseResponse)
async def get_expense(
    expense_id: UUID,
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get expense detail."""
    return await _service.get_by_id(expense_id, db)


@router.put("/{expense_id}", response_model=ExpenseResponse)
async def update_expense(
    expense_id: UUID,
    data: ExpenseUpdate,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.MANAGER)),
    db: AsyncSession = Depends(get_db_session),
):
    """Update an expense record."""
    return await _service.update(expense_id, data, db)


@router.delete("/{expense_id}", response_model=MessageResponse)
async def delete_expense(
    expense_id: UUID,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Soft-delete an expense."""
    await _service.delete(expense_id, db)
    return MessageResponse(message="Expense deleted successfully.")


@router.patch("/{expense_id}/approve", response_model=ExpenseResponse)
async def approve_expense(
    expense_id: UUID,
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db_session),
):
    """Approve a pending expense."""
    return await _service.approve(expense_id, current_user.id, db)


@router.post("/{expense_id}/receipt")
async def upload_receipt(
    expense_id: UUID,
    file: UploadFile = File(...),
    current_user=Depends(require_role(UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.MANAGER)),
    db: AsyncSession = Depends(get_db_session),
):
    """Upload a receipt document for an expense."""
    from app.repositories.expense_repository import ExpenseRepository
    repo = ExpenseRepository(db)
    await repo.get_or_404(expense_id)

    upload_dir = os.path.join(settings.upload_dir, "receipts")
    os.makedirs(upload_dir, exist_ok=True)
    ext = file.filename.rsplit(".", 1)[-1] if "." in file.filename else "pdf"
    filename = f"expense_{expense_id}.{ext}"
    path = os.path.join(upload_dir, filename)
    contents = await file.read()
    with open(path, "wb") as f:
        f.write(contents)
    await repo.update(expense_id, {"receipt_doc": path})
    return {"receipt_path": path}
