from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_roles
from app.db.session import get_session
from app.models.course import Course, FacultyCourse
from app.models.faculty import Faculty
from app.models.user import RoleEnum, User
from app.schemas.course import CourseCreate, CourseOut, FacultyAssignmentCreate
from app.services.audit import log_event

router = APIRouter()


@router.get("", response_model=list[CourseOut])
async def list_courses(session: AsyncSession = Depends(get_session)) -> list[CourseOut]:
    result = await session.execute(select(Course))
    return list(result.scalars().all())


@router.post("", response_model=CourseOut, status_code=status.HTTP_201_CREATED)
async def create_course(
    payload: CourseCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles(RoleEnum.admin)),
) -> CourseOut:
    course = Course(
        code=payload.code,
        title=payload.title,
        department_id=payload.department_id,
        credits=payload.credits,
        semester=payload.semester,
    )
    session.add(course)
    await session.commit()
    await session.refresh(course)
    await log_event(
        session=session,
        action="create",
        entity_type="course",
        entity_id=course.id,
        user_id=current_user.id,
        request=request,
        detail=payload.model_dump(),
    )
    return course


@router.post("/assign", status_code=status.HTTP_201_CREATED)
async def assign_faculty(
    payload: FacultyAssignmentCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles(RoleEnum.admin)),
) -> dict:
    faculty = await session.execute(select(Faculty).where(Faculty.id == payload.faculty_id))
    if not faculty.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Faculty not found")

    assignment = FacultyCourse(
        faculty_id=payload.faculty_id,
        course_id=payload.course_id,
        assigned_hours=payload.assigned_hours,
    )
    session.add(assignment)
    await session.commit()
    await log_event(
        session=session,
        action="assign",
        entity_type="faculty_course",
        entity_id=assignment.id,
        user_id=current_user.id,
        request=request,
        detail=payload.model_dump(),
    )
    return {"status": "ok"}
