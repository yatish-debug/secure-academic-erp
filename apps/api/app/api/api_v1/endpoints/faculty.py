from __future__ import annotations

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_roles
from app.db.session import get_session
from app.models.faculty import Faculty
from app.models.user import RoleEnum, User
from app.schemas.faculty import FacultyCreate, FacultyOut
from app.services.audit import log_event

router = APIRouter()


@router.get("", response_model=list[FacultyOut])
async def list_faculty(
    session: AsyncSession = Depends(get_session),
    _: User = Depends(require_roles(RoleEnum.admin)),
) -> list[FacultyOut]:
    result = await session.execute(select(Faculty))
    return list(result.scalars().all())


@router.post("", response_model=FacultyOut, status_code=status.HTTP_201_CREATED)
async def create_faculty(
    payload: FacultyCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles(RoleEnum.admin)),
) -> FacultyOut:
    faculty = Faculty(
        user_id=payload.user_id,
        department_id=payload.department_id,
        designation=payload.designation,
        workload_hours=payload.workload_hours,
    )
    session.add(faculty)
    await session.commit()
    await session.refresh(faculty)
    await log_event(
        session=session,
        action="create",
        entity_type="faculty",
        entity_id=faculty.id,
        user_id=current_user.id,
        request=request,
        detail=payload.model_dump(),
    )
    return faculty
