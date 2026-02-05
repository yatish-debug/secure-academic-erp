from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_roles
from app.db.session import get_session
from app.models.attendance import AttendanceRecord, AttendanceStatus
from app.models.audit import AuditLog
from app.models.fee import LedgerEntry, LedgerEntryType
from app.models.faculty import Faculty
from app.models.student import Student
from app.models.user import RoleEnum, User
from app.schemas.admin import AdminOverviewOut, AuditLogOut

router = APIRouter()


@router.get("/overview", response_model=AdminOverviewOut)
async def overview(
    session: AsyncSession = Depends(get_session),
    _: User = Depends(require_roles(RoleEnum.admin)),
) -> AdminOverviewOut:
    student_count = (await session.execute(select(func.count()).select_from(Student))).scalar_one()
    faculty_count = (await session.execute(select(func.count()).select_from(Faculty))).scalar_one()

    credits = (
        await session.execute(
            select(func.coalesce(func.sum(LedgerEntry.amount), 0)).where(
                LedgerEntry.entry_type == LedgerEntryType.credit
            )
        )
    ).scalar_one()
    debits = (
        await session.execute(
            select(func.coalesce(func.sum(LedgerEntry.amount), 0)).where(
                LedgerEntry.entry_type == LedgerEntryType.debit
            )
        )
    ).scalar_one()

    total_attendance = (
        await session.execute(select(func.count()).select_from(AttendanceRecord))
    ).scalar_one()
    present_attendance = (
        await session.execute(
            select(func.count()).where(AttendanceRecord.status == AttendanceStatus.present)
        )
    ).scalar_one()

    attendance_average = 0.0
    if total_attendance:
        attendance_average = round((present_attendance / total_attendance) * 100, 2)

    return AdminOverviewOut(
        student_count=int(student_count),
        faculty_count=int(faculty_count),
        fee_collected=float(credits),
        fee_pending=float(float(debits) - float(credits)),
        attendance_average=attendance_average,
    )


@router.get("/audit-logs", response_model=list[AuditLogOut])
async def list_audit_logs(
    session: AsyncSession = Depends(get_session),
    _: User = Depends(require_roles(RoleEnum.admin)),
    limit: int = 100,
    offset: int = 0,
) -> list[AuditLogOut]:
    result = await session.execute(
        select(AuditLog).order_by(AuditLog.id.desc()).limit(limit).offset(offset)
    )
    return list(result.scalars().all())
