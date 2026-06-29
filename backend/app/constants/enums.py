"""All system-wide enumerations for the Building Management System."""

from enum import Enum


class UserRole(str, Enum):
    """Roles that a platform user can hold."""

    SUPER_ADMIN = "SUPER_ADMIN"
    ADMIN = "ADMIN"
    MANAGER = "MANAGER"
    MEMBER = "MEMBER"
    STAFF = "STAFF"


class FlatStatus(str, Enum):
    """Occupancy / operational status of a flat."""

    VACANT = "VACANT"
    OCCUPIED = "OCCUPIED"
    UNDER_MAINTENANCE = "UNDER_MAINTENANCE"


class FlatType(str, Enum):
    """Configuration / layout type of a flat."""

    ONE_BHK = "ONE_BHK"
    TWO_BHK = "TWO_BHK"
    THREE_BHK = "THREE_BHK"
    FOUR_BHK = "FOUR_BHK"
    STUDIO = "STUDIO"
    PENTHOUSE = "PENTHOUSE"


class MemberType(str, Enum):
    """Nature of a member's association with a flat."""

    OWNER = "OWNER"
    TENANT = "TENANT"
    CO_OWNER = "CO_OWNER"


class MaintenanceStatus(str, Enum):
    """Payment status of a maintenance record."""

    PENDING = "PENDING"
    PAID = "PAID"
    OVERDUE = "OVERDUE"
    PARTIAL = "PARTIAL"
    WAIVED = "WAIVED"


class PaymentMode(str, Enum):
    """Accepted modes of payment."""

    CASH = "CASH"
    UPI = "UPI"
    BANK_TRANSFER = "BANK_TRANSFER"
    CHEQUE = "CHEQUE"
    ONLINE = "ONLINE"


class ExpenseCategory(str, Enum):
    """Category of a society expense."""

    ELECTRICITY = "ELECTRICITY"
    WATER = "WATER"
    LIFT = "LIFT"
    SECURITY = "SECURITY"
    HOUSEKEEPING = "HOUSEKEEPING"
    GARDEN = "GARDEN"
    REPAIRS = "REPAIRS"
    SALARY = "SALARY"
    INTERNET = "INTERNET"
    STATIONERY = "STATIONERY"
    OTHER = "OTHER"


class ExpenseStatus(str, Enum):
    """Approval state of an expense entry."""

    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class IncomeSource(str, Enum):
    """Source / category of income for the society."""

    MAINTENANCE = "MAINTENANCE"
    PARKING = "PARKING"
    RENTAL = "RENTAL"
    DONATION = "DONATION"
    PENALTY = "PENALTY"
    OTHER = "OTHER"


class ComplaintCategory(str, Enum):
    """Domain / department for a resident complaint."""

    PLUMBING = "PLUMBING"
    ELECTRICAL = "ELECTRICAL"
    CIVIL = "CIVIL"
    NOISE = "NOISE"
    SECURITY = "SECURITY"
    HOUSEKEEPING = "HOUSEKEEPING"
    OTHER = "OTHER"


class ComplaintPriority(str, Enum):
    """Urgency level of a complaint."""

    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"


class ComplaintStatus(str, Enum):
    """Lifecycle state of a complaint ticket."""

    OPEN = "OPEN"
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"
    REJECTED = "REJECTED"


class NoticeCategory(str, Enum):
    """Type / purpose of a notice board entry."""

    GENERAL = "GENERAL"
    MAINTENANCE = "MAINTENANCE"
    EVENT = "EVENT"
    EMERGENCY = "EMERGENCY"
    FINANCIAL = "FINANCIAL"


class NoticeAudience(str, Enum):
    """Target audience for a notice."""

    ALL = "ALL"
    OWNERS = "OWNERS"
    TENANTS = "TENANTS"
    STAFF = "STAFF"


class StaffRole(str, Enum):
    """Job designation of a building staff member."""

    SECURITY_GUARD = "SECURITY_GUARD"
    CLEANER = "CLEANER"
    ELECTRICIAN = "ELECTRICIAN"
    PLUMBER = "PLUMBER"
    GARDENER = "GARDENER"
    RECEPTIONIST = "RECEPTIONIST"
    MANAGER = "MANAGER"


class SlotType(str, Enum):
    """Type of a parking slot."""

    TWO_WHEELER = "TWO_WHEELER"
    FOUR_WHEELER = "FOUR_WHEELER"
    RESERVED = "RESERVED"
    VISITOR = "VISITOR"


class NotificationType(str, Enum):
    """Kind of in-app / push notification."""

    MAINTENANCE_DUE = "MAINTENANCE_DUE"
    PAYMENT_RECEIVED = "PAYMENT_RECEIVED"
    NOTICE_PUBLISHED = "NOTICE_PUBLISHED"
    COMPLAINT_UPDATE = "COMPLAINT_UPDATE"
    BIRTHDAY = "BIRTHDAY"
    EMERGENCY = "EMERGENCY"


class NotificationChannel(str, Enum):
    """Delivery channel for a notification."""

    IN_APP = "IN_APP"
    EMAIL = "EMAIL"
    SMS = "SMS"


class AuditAction(str, Enum):
    """Action recorded in the audit log."""

    CREATE = "CREATE"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    LOGIN = "LOGIN"
    LOGOUT = "LOGOUT"
    EXPORT = "EXPORT"
    PAYMENT = "PAYMENT"
