"""Report generation API routes with JSON/PDF/Excel export support."""

import io
from datetime import date, datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import extract, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import UserRole
from app.core.dependencies import get_current_active_user, get_db_session
from app.models.complaint import Complaint
from app.models.expense import Expense
from app.models.flat import Flat
from app.models.income import Income
from app.models.maintenance import MaintenanceRecord

router = APIRouter(prefix="/reports", tags=["Reports"])


def _stream_pdf(buffer: io.BytesIO, filename: str) -> StreamingResponse:
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


def _stream_excel(buffer: io.BytesIO, filename: str) -> StreamingResponse:
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


def _make_excel(rows: list, headers: list) -> io.BytesIO:
    """Create a simple Excel workbook using openpyxl if available, else CSV fallback."""
    try:
        import openpyxl
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.append(headers)
        for row in rows:
            ws.append(row)
        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)
        return buf
    except ImportError:
        import csv
        buf = io.BytesIO()
        import codecs
        wrapper = io.TextIOWrapper(buf, encoding="utf-8", newline="")
        writer = csv.writer(wrapper)
        writer.writerow(headers)
        writer.writerows(rows)
        wrapper.flush()
        buf.seek(0)
        return buf


@router.get("/financial")
async def financial_report(
    building_id: Optional[UUID] = Query(default=None),
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    format: str = Query(default="json", pattern="^(json|pdf|excel)$"),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Income vs expense financial report with optional date range and export."""
    income_query = select(Income).where(Income.deleted_at.is_(None))
    expense_query = select(Expense).where(Expense.deleted_at.is_(None))

    if building_id:
        income_query = income_query.where(Income.building_id == building_id)
        expense_query = expense_query.where(Expense.building_id == building_id)
    if date_from:
        income_query = income_query.where(Income.income_date >= date_from)
        expense_query = expense_query.where(Expense.expense_date >= date_from)
    if date_to:
        income_query = income_query.where(Income.income_date <= date_to)
        expense_query = expense_query.where(Expense.expense_date <= date_to)

    inc_result = await db.execute(income_query.order_by(Income.income_date))
    exp_result = await db.execute(expense_query.order_by(Expense.expense_date))

    incomes = list(inc_result.scalars().all())
    expenses = list(exp_result.scalars().all())

    total_income = sum(i.amount for i in incomes)
    total_expense = sum(e.amount for e in expenses)

    if format == "json":
        return {
            "total_income": total_income,
            "total_expense": total_expense,
            "net_balance": total_income - total_expense,
            "income_records": [
                {
                    "date": str(i.income_date),
                    "source": i.source,
                    "title": i.title,
                    "amount": i.amount,
                }
                for i in incomes
            ],
            "expense_records": [
                {
                    "date": str(e.expense_date),
                    "category": e.category,
                    "title": e.title,
                    "amount": e.amount,
                    "status": e.status,
                }
                for e in expenses
            ],
        }

    if format == "pdf":
        from app.utils.pdf_generator import generate_expense_report
        building_name = "All Buildings"
        if building_id:
            from app.models.building import Building
            b_result = await db.execute(select(Building).where(Building.id == building_id))
            b = b_result.scalar_one_or_none()
            if b:
                building_name = b.name

        date_range = None
        if date_from or date_to:
            date_range = f"{date_from or ''} – {date_to or ''}"

        exp_data = [
            {
                "date": str(e.expense_date),
                "category": e.category,
                "title": e.title,
                "vendor_name": e.vendor_name or "",
                "payment_mode": e.payment_mode or "",
                "status": e.status,
                "amount": e.amount,
            }
            for e in expenses
        ]
        buf = generate_expense_report(exp_data, building_name, date_range)
        return _stream_pdf(buf, "financial_report.pdf")

    # Excel
    headers = ["Date", "Type", "Source/Category", "Title", "Amount"]
    rows = [
        [str(i.income_date), "Income", i.source, i.title, i.amount]
        for i in incomes
    ] + [
        [str(e.expense_date), "Expense", e.category, e.title, -e.amount]
        for e in expenses
    ]
    buf = _make_excel(rows, headers)
    return _stream_excel(buf, "financial_report.xlsx")


@router.get("/maintenance")
async def maintenance_report(
    building_id: Optional[UUID] = Query(default=None),
    month: Optional[int] = Query(default=None, ge=1, le=12),
    year: Optional[int] = Query(default=None),
    format: str = Query(default="json", pattern="^(json|pdf|excel)$"),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Maintenance collection report with optional month/year filter."""
    today = datetime.now()
    m = month or today.month
    y = year or today.year

    query = select(MaintenanceRecord).where(
        MaintenanceRecord.deleted_at.is_(None),
        MaintenanceRecord.month == m,
        MaintenanceRecord.year == y,
    )
    if building_id:
        query = query.where(MaintenanceRecord.building_id == building_id)

    result = await db.execute(query.order_by(MaintenanceRecord.flat_id))
    records = list(result.scalars().all())

    data = [
        {
            "flat_number": r.flat.flat_number if r.flat else "",
            "member_name": r.member.full_name if r.member else "",
            "amount": r.amount,
            "total_amount": r.total_amount,
            "status": r.status,
            "due_date": str(r.due_date),
            "paid_date": str(r.paid_date) if r.paid_date else "",
            "payment_mode": r.payment_mode or "",
            "receipt_no": r.receipt_no or "",
        }
        for r in records
    ]

    if format == "json":
        total = sum(r.total_amount for r in records)
        paid = sum(r.total_amount for r in records if r.status == "PAID")
        return {
            "month": m,
            "year": y,
            "total_records": len(records),
            "total_amount": total,
            "paid_amount": paid,
            "pending_amount": total - paid,
            "records": data,
        }

    if format == "pdf":
        from app.utils.pdf_generator import generate_maintenance_collection_report
        building_name = "All Buildings"
        if building_id:
            from app.models.building import Building
            b_result = await db.execute(select(Building).where(Building.id == building_id))
            b = b_result.scalar_one_or_none()
            if b:
                building_name = b.name
        buf = generate_maintenance_collection_report(data, building_name, m, y)
        return _stream_pdf(buf, f"maintenance_{m}_{y}.pdf")

    headers = ["Flat", "Member", "Amount", "Status", "Due Date", "Paid Date", "Receipt"]
    rows = [
        [d["flat_number"], d["member_name"], d["total_amount"], d["status"],
         d["due_date"], d["paid_date"], d["receipt_no"]]
        for d in data
    ]
    buf = _make_excel(rows, headers)
    return _stream_excel(buf, f"maintenance_{m}_{y}.xlsx")


@router.get("/occupancy")
async def occupancy_report(
    building_id: Optional[UUID] = Query(default=None),
    format: str = Query(default="json", pattern="^(json|pdf|excel)$"),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Occupancy trend report."""
    query = select(Flat.status, func.count(Flat.id)).where(
        Flat.deleted_at.is_(None)
    )
    if building_id:
        query = query.where(Flat.building_id == building_id)
    query = query.group_by(Flat.status)

    result = await db.execute(query)
    counts = {row[0]: row[1] for row in result.all()}

    data = {
        "occupied": counts.get("OCCUPIED", 0),
        "vacant": counts.get("VACANT", 0),
        "under_maintenance": counts.get("UNDER_MAINTENANCE", 0),
        "total": sum(counts.values()),
    }

    if format == "json":
        return data

    if format == "excel":
        headers = ["Status", "Count"]
        rows = [[k, v] for k, v in data.items()]
        buf = _make_excel(rows, headers)
        return _stream_excel(buf, "occupancy_report.xlsx")

    # PDF fallback to JSON
    return data


@router.get("/complaints")
async def complaints_report(
    building_id: Optional[UUID] = Query(default=None),
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    format: str = Query(default="json", pattern="^(json|pdf|excel)$"),
    current_user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Complaint analysis report."""
    query = select(Complaint).where(Complaint.deleted_at.is_(None))
    if building_id:
        query = query.where(Complaint.building_id == building_id)
    if date_from:
        query = query.where(Complaint.created_at >= datetime.combine(date_from, datetime.min.time()))
    if date_to:
        query = query.where(Complaint.created_at <= datetime.combine(date_to, datetime.max.time()))

    result = await db.execute(query.order_by(Complaint.created_at.desc()))
    complaints = list(result.scalars().all())

    by_status: dict = {}
    by_category: dict = {}
    for c in complaints:
        by_status[c.status] = by_status.get(c.status, 0) + 1
        by_category[c.category] = by_category.get(c.category, 0) + 1

    records = [
        {
            "complaint_no": c.complaint_no,
            "category": c.category,
            "priority": c.priority,
            "status": c.status,
            "title": c.title,
            "created_at": str(c.created_at),
        }
        for c in complaints
    ]

    if format == "json":
        return {
            "total": len(complaints),
            "by_status": by_status,
            "by_category": by_category,
            "records": records,
        }

    if format == "excel":
        headers = ["Complaint No", "Category", "Priority", "Status", "Title", "Created"]
        rows = [
            [r["complaint_no"], r["category"], r["priority"],
             r["status"], r["title"], r["created_at"]]
            for r in records
        ]
        buf = _make_excel(rows, headers)
        return _stream_excel(buf, "complaints_report.xlsx")

    return {"total": len(complaints), "by_status": by_status, "by_category": by_category}
