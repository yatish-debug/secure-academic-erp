from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_roles
from app.db.session import get_session
from app.models.attendance import AttendanceRecord
from app.models.course import Course
from app.models.student import Student
from app.models.user import RoleEnum, User
from app.schemas.attendance import AttendanceCreate, AttendanceOut, AttendanceSummaryOut
from app.services.attendance import attendance_percentage
from app.services.audit import log_event

router = APIRouter()


@router.post("", response_model=AttendanceOut, status_code=status.HTTP_201_CREATED)
async def mark_attendance(
    payload: AttendanceCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles(RoleEnum.admin, RoleEnum.faculty)),
) -> AttendanceOut:
    student = await session.execute(select(Student).where(Student.id == payload.student_id))
    if not student.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Student not found")
    course = await session.execute(select(Course).where(Course.id == payload.course_id))
    if not course.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Course not found")

    record = AttendanceRecord(
        student_id=payload.student_id,
        course_id=payload.course_id,
        date=payload.date,
        status=payload.status,
        marked_by=current_user.id,
    )
    session.add(record)
    await session.commit()
    await session.refresh(record)
    await log_event(
        session=session,
        action="mark",
        entity_type="attendance",
        entity_id=record.id,
        user_id=current_user.id,
        request=request,
        detail=payload.model_dump(),
    )
    return record


@router.get("/{student_id}/{course_id}/summary", response_model=AttendanceSummaryOut)
async def attendance_summary(
    student_id: int,
    course_id: int,
    session: AsyncSession = Depends(get_session),
) -> AttendanceSummaryOut:
    percentage = await attendance_percentage(session, student_id, course_id)
    return AttendanceSummaryOut(
        student_id=student_id,
        course_id=course_id,
        attendance_percentage=percentage,
    )
