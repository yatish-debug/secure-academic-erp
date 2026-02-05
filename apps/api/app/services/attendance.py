from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.attendance import AttendanceRecord, AttendanceStatus


async def attendance_percentage(session: AsyncSession, student_id: int, course_id: int) -> float:
    total_q = select(func.count()).where(
        AttendanceRecord.student_id == student_id,
        AttendanceRecord.course_id == course_id,
    )
    present_q = select(func.count()).where(
        AttendanceRecord.student_id == student_id,
        AttendanceRecord.course_id == course_id,
        AttendanceRecord.status == AttendanceStatus.present,
    )
    total = (await session.execute(total_q)).scalar_one()
    present = (await session.execute(present_q)).scalar_one()
    if total == 0:
        return 0.0
    return round((present / total) * 100, 2)