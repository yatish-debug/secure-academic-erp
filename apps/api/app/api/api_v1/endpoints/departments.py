from __future__ import annotations

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_roles
from app.db.session import get_session
from app.models.department import Department
from app.models.user import RoleEnum, User
from app.schemas.department import DepartmentCreate, DepartmentOut
from app.services.audit import log_event

router = APIRouter()


@router.get("", response_model=list[DepartmentOut])
async def list_departments(session: AsyncSession = Depends(get_session)) -> list[DepartmentOut]:
    result = await session.execute(select(Department))
    return list(result.scalars().all())


@router.post("", response_model=DepartmentOut, status_code=status.HTTP_201_CREATED)
async def create_department(
    payload: DepartmentCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles(RoleEnum.admin)),
) -> DepartmentOut:
    department = Department(name=payload.name, code=payload.code)
    session.add(department)
    await session.commit()
    await session.refresh(department)
    await log_event(
        session=session,
        action="create",
        entity_type="department",
        entity_id=department.id,
        user_id=current_user.id,
        request=request,
        detail=payload.model_dump(),
    )
    return department
