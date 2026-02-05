from datetime import datetime

from app.schemas.base import SchemaBase


class AdminOverviewOut(SchemaBase):
    student_count: int
    faculty_count: int
    fee_collected: float
    fee_pending: float
    attendance_average: float


class AuditLogOut(SchemaBase):
    id: int
    user_id: int | None = None
    action: str
    entity_type: str
    entity_id: int | None = None
    ip_address: str | None = None
    user_agent: str | None = None
    detail: dict | None = None
    created_at: datetime