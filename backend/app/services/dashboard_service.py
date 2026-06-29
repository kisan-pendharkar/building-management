"""Dashboard service providing aggregated KPIs and chart data."""

from datetime import date, datetime
from typing import List, Optional
from uuid import UUID

from sqlalchemy import extract, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums import ComplaintStatus, FlatStatus, MaintenanceStatus
from app.models.audit_log import AuditLog
from app.models.building import Building
from app.models.complaint import Complaint
from app.models.flat import Flat
from app.models.maintenance import MaintenanceRecord
from app.models.member import Member
from app.models.user import User
from app.repositories.expense_repository import ExpenseRepository
from app.repositories.income_repository import IncomeRepository
from app.schemas.dashboard import (
    DashboardSummary,
    FinancialOverview,
    MaintenanceDues,
    OccupancyData,
    RecentActivity,
)


class DashboardService:
    async def get_summary(
        self, building_id: Optional[UUID] = None, db: AsyncSession = None
    ) -> DashboardSummary:
        """Return high-level KPI counters for the dashboard."""
        today = date.today()

        # Buildings
        b_query = select(func.count(Building.id)).where(
            Building.deleted_at.is_(None), Building.is_active == True
        )
        if building_id:
            b_query = b_query.where(Building.id == building_id)
        total_buildings = (await db.execute(b_query)).scalar_one()

        # Flats
        f_query = select(func.count(Flat.id)).where(Flat.deleted_at.is_(None))
        if building_id:
            f_query = f_query.where(Flat.building_id == building_id)
        total_flats = (await db.execute(f_query)).scalar_one()

        occ_query = select(func.count(Flat.id)).where(
            Flat.deleted_at.is_(None), Flat.status == FlatStatus.OCCUPIED
        )
        if building_id:
            occ_query = occ_query.where(Flat.building_id == building_id)
        occupied_flats = (await db.execute(occ_query)).scalar_one()

        # Members
        m_query = select(func.count(Member.id)).where(
            Member.deleted_at.is_(None), Member.is_active == True
        )
        if building_id:
            m_query = m_query.where(Member.building_id == building_id)
        total_members = (await db.execute(m_query)).scalar_one()

        # Pending maintenance
        pm_query = select(
            func.count(MaintenanceRecord.id),
            func.sum(MaintenanceRecord.total_amount),
        ).where(
            MaintenanceRecord.deleted_at.is_(None),
            MaintenanceRecord.status.in_([
                MaintenanceStatus.PENDING, MaintenanceStatus.OVERDUE
            ]),
        )
        if building_id:
            pm_query = pm_query.where(MaintenanceRecord.building_id == building_id)
        pm_result = (await db.execute(pm_query)).one()
        pending_count = pm_result[0] or 0
        pending_amount = float(pm_result[1] or 0)

        paid_query = select(func.sum(MaintenanceRecord.total_amount)).where(
            MaintenanceRecord.deleted_at.is_(None),
            MaintenanceRecord.status == MaintenanceStatus.PAID,
            extract("month", MaintenanceRecord.paid_date) == today.month,
            extract("year", MaintenanceRecord.paid_date) == today.year,
        )
        if building_id:
            paid_query = paid_query.where(MaintenanceRecord.building_id == building_id)
        paid_amount = float((await db.execute(paid_query)).scalar_one() or 0)

        # Income / Expenses this month
        income_repo = IncomeRepository(db)
        expense_repo = ExpenseRepository(db)

        if building_id:
            monthly_income = float(
                await income_repo.get_monthly_total(building_id, today.month, today.year)
            )
            monthly_expenses = float(
                await expense_repo.get_monthly_total(building_id, today.month, today.year)
            )
        else:
            # Sum across all buildings
            from app.models.income import Income
            from app.models.expense import Expense
            inc_q = select(func.sum(Income.amount)).where(
                Income.deleted_at.is_(None),
                extract("month", Income.income_date) == today.month,
                extract("year", Income.income_date) == today.year,
            )
            exp_q = select(func.sum(Expense.amount)).where(
                Expense.deleted_at.is_(None),
                extract("month", Expense.expense_date) == today.month,
                extract("year", Expense.expense_date) == today.year,
            )
            monthly_income = float((await db.execute(inc_q)).scalar_one() or 0)
            monthly_expenses = float((await db.execute(exp_q)).scalar_one() or 0)

        # Open complaints
        comp_query = select(func.count(Complaint.id)).where(
            Complaint.deleted_at.is_(None),
            Complaint.status == ComplaintStatus.OPEN,
        )
        if building_id:
            comp_query = comp_query.where(Complaint.building_id == building_id)
        open_complaints = (await db.execute(comp_query)).scalar_one()

        return DashboardSummary(
            total_buildings=total_buildings,
            total_flats=total_flats,
            total_members=total_members,
            occupied_flats=occupied_flats,
            vacant_flats=total_flats - occupied_flats,
            pending_maintenance_count=pending_count,
            pending_maintenance_amount=pending_amount,
            paid_maintenance_amount=paid_amount,
            monthly_income=monthly_income,
            monthly_expenses=monthly_expenses,
            current_balance=monthly_income - monthly_expenses,
            open_complaints=open_complaints,
        )

    async def get_financial_overview(
        self,
        building_id: Optional[UUID] = None,
        months: int = 12,
        db: AsyncSession = None,
    ) -> FinancialOverview:
        """Return month-by-month income vs expense data for charts."""
        from app.models.expense import Expense
        from app.models.income import Income

        def _build_query(model, date_col):
            q = select(
                extract("year", date_col).label("year"),
                extract("month", date_col).label("month"),
                func.sum(model.amount).label("total"),
            ).where(model.deleted_at.is_(None))
            if building_id:
                q = q.where(model.building_id == building_id)
            return q.group_by(
                extract("year", date_col),
                extract("month", date_col),
            ).order_by(
                extract("year", date_col).desc(),
                extract("month", date_col).desc(),
            ).limit(months)

        inc_result = await db.execute(_build_query(Income, Income.income_date))
        exp_result = await db.execute(_build_query(Expense, Expense.expense_date))

        inc_map = {(int(r.year), int(r.month)): float(r.total) for r in inc_result.all()}
        exp_map = {(int(r.year), int(r.month)): float(r.total) for r in exp_result.all()}

        # Build last N months list
        from datetime import date as dt
        today = dt.today()
        month_labels: List[str] = []
        income_vals: List[float] = []
        expense_vals: List[float] = []

        for i in range(months - 1, -1, -1):
            m = today.month - i
            y = today.year
            while m <= 0:
                m += 12
                y -= 1
            label = dt(y, m, 1).strftime("%b %Y")
            month_labels.append(label)
            income_vals.append(inc_map.get((y, m), 0.0))
            expense_vals.append(exp_map.get((y, m), 0.0))

        return FinancialOverview(
            months=month_labels,
            income=income_vals,
            expenses=expense_vals,
        )

    async def get_occupancy_overview(
        self, db: AsyncSession
    ) -> List[OccupancyData]:
        """Return per-building occupancy counts."""
        result = await db.execute(
            select(Building).where(
                Building.deleted_at.is_(None),
                Building.is_active == True,
            )
        )
        buildings = list(result.scalars().all())

        output = []
        for b in buildings:
            flat_result = await db.execute(
                select(Flat.status, func.count(Flat.id)).where(
                    Flat.building_id == b.id,
                    Flat.deleted_at.is_(None),
                ).group_by(Flat.status)
            )
            counts = {row[0]: row[1] for row in flat_result.all()}
            occupied = counts.get(FlatStatus.OCCUPIED, 0)
            total = sum(counts.values())
            output.append(OccupancyData(
                building_name=b.name,
                occupied=occupied,
                vacant=total - occupied,
                total=total,
            ))
        return output

    async def get_complaint_overview(
        self, building_id: Optional[UUID] = None, db: AsyncSession = None
    ) -> dict:
        """Return complaint counts by status."""
        query = select(Complaint.status, func.count(Complaint.id)).where(
            Complaint.deleted_at.is_(None)
        )
        if building_id:
            query = query.where(Complaint.building_id == building_id)
        query = query.group_by(Complaint.status)
        result = await db.execute(query)
        return {row[0]: row[1] for row in result.all()}

    async def get_recent_activities(
        self,
        building_id: Optional[UUID] = None,
        limit: int = 20,
        db: AsyncSession = None,
    ) -> List[RecentActivity]:
        """Return recent audit log entries as activity feed."""
        query = select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)
        result = await db.execute(query)
        logs = list(result.scalars().all())

        activities = []
        for log in logs:
            # Get user name
            user_name = "System"
            if log.user_id:
                u_result = await db.execute(
                    select(User).where(User.id == log.user_id)
                )
                user = u_result.scalar_one_or_none()
                if user:
                    user_name = user.full_name

            activities.append(RecentActivity(
                action=log.action,
                resource_type=log.resource_type,
                resource_name=str(log.resource_id or ""),
                user_name=user_name,
                timestamp=log.created_at,
            ))
        return activities

    async def get_maintenance_dues(
        self,
        building_id: Optional[UUID] = None,
        db: AsyncSession = None,
    ) -> MaintenanceDues:
        """Return overdue and upcoming maintenance due summaries."""
        today = date.today()

        overdue_q = select(MaintenanceRecord).where(
            MaintenanceRecord.deleted_at.is_(None),
            MaintenanceRecord.status.in_([
                MaintenanceStatus.PENDING, MaintenanceStatus.OVERDUE
            ]),
            MaintenanceRecord.due_date < today,
        )
        upcoming_q = select(MaintenanceRecord).where(
            MaintenanceRecord.deleted_at.is_(None),
            MaintenanceRecord.status == MaintenanceStatus.PENDING,
            MaintenanceRecord.due_date >= today,
        )
        if building_id:
            overdue_q = overdue_q.where(MaintenanceRecord.building_id == building_id)
            upcoming_q = upcoming_q.where(MaintenanceRecord.building_id == building_id)

        overdue_result = await db.execute(overdue_q)
        overdue_records = list(overdue_result.scalars().all())

        upcoming_result = await db.execute(upcoming_q.limit(10))
        upcoming_records = list(upcoming_result.scalars().all())

        overdue_amount = sum(r.total_amount for r in overdue_records)
        upcoming_amount = sum(r.total_amount for r in upcoming_records)

        records_data = [
            {
                "id": str(r.id),
                "flat_id": str(r.flat_id),
                "month": r.month,
                "year": r.year,
                "total_amount": r.total_amount,
                "due_date": str(r.due_date),
                "status": r.status,
            }
            for r in (overdue_records + upcoming_records)[:20]
        ]

        return MaintenanceDues(
            overdue_count=len(overdue_records),
            overdue_amount=overdue_amount,
            upcoming_count=len(upcoming_records),
            upcoming_amount=upcoming_amount,
            records=records_data,
        )
