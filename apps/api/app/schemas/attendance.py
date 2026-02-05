from datetime import date

from app.models.attendance import AttendanceStatus
from app.schemas.base import SchemaBase


class AttendanceCreate(SchemaBase):
    student_id: int
    course_id: int
    date: date
    status: AttendanceStatus


class AttendanceOut(SchemaBase):
    id: int
    student_id: int
    course_id: int
    date: date
    status: AttendanceStatus


class AttendanceSummaryOut(SchemaBase):
    student_id: int
    course_id: int
    attendance_percentage: float