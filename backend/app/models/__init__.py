"""Import all models so that SQLAlchemy registers them on Base.metadata."""

from app.models.base import BaseModel, TimestampMixin, SoftDeleteMixin, AuditMixin  # noqa: F401
from app.models.role import Role  # noqa: F401
from app.models.user import User  # noqa: F401
from app.models.building import Building  # noqa: F401
from app.models.flat import Flat  # noqa: F401
from app.models.member import Member  # noqa: F401
from app.models.maintenance import MaintenanceRecord  # noqa: F401
from app.models.expense import Expense  # noqa: F401
from app.models.income import Income  # noqa: F401
from app.models.complaint import Complaint  # noqa: F401
from app.models.notice import Notice  # noqa: F401
from app.models.staff import Staff  # noqa: F401
from app.models.visitor import Visitor  # noqa: F401
from app.models.parking import ParkingSlot, ParkingAllocation  # noqa: F401
from app.models.notification import Notification  # noqa: F401
from app.models.audit_log import AuditLog  # noqa: F401
