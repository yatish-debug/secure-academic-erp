from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_roles
from app.db.session import get_session
from app.models.course import Course
from app.models.exam import Exam, Mark
from app.models.student import Student
from app.models.user import RoleEnum, User
from app.schemas.exam import ExamCreate, ExamOut, GpaOut, MarkCreate, MarkOut
from app.services.gpa import compute_gpa
from app.services.audit import log_event

router = APIRouter()


@router.post("", response_model=ExamOut, status_code=status.HTTP_201_CREATED)
async def create_exam(
    payload: ExamCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles(RoleEnum.admin, RoleEnum.faculty)),
) -> ExamOut:
    course = await session.execute(select(Course).where(Course.id == payload.course_id))
    if not course.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Course not found")

    exam = Exam(
        course_id=payload.course_id,
        name=payload.name,
        exam_type=payload.exam_type,
        max_marks=payload.max_marks,
        date=payload.date,
        created_by=current_user.id,
    )
    session.add(exam)
    await session.commit()
    await session.refresh(exam)
    await log_event(
        session=session,
        action="create",
        entity_type="exam",
        entity_id=exam.id,
        user_id=current_user.id,
        request=request,
        detail=payload.model_dump(),
    )
    return exam


@router.post("/marks", response_model=MarkOut, status_code=status.HTTP_201_CREATED)
async def add_mark(
    payload: MarkCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles(RoleEnum.admin, RoleEnum.faculty)),
) -> MarkOut:
    student = await session.execute(select(Student).where(Student.id == payload.student_id))
    if not student.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Student not found")
    exam = await session.execute(select(Exam).where(Exam.id == payload.exam_id))
    if not exam.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Exam not found")

    mark = Mark(
        student_id=payload.student_id,
        exam_id=payload.exam_id,
        marks_obtained=payload.marks_obtained,
    )
    session.add(mark)
    await session.commit()
    await session.refresh(mark)
    await log_event(
        session=session,
        action="mark",
        entity_type="exam",
        entity_id=mark.id,
        user_id=current_user.id,
        request=request,
        detail=payload.model_dump(),
    )
    return mark


@router.get("/students/{student_id}/marks", response_model=list[MarkOut])
async def list_marks(
    student_id: int,
    session: AsyncSession = Depends(get_session),
) -> list[MarkOut]:
    result = await session.execute(select(Mark).where(Mark.student_id == student_id))
    return list(result.scalars().all())


@router.get("/students/{student_id}/gpa", response_model=GpaOut)
async def student_gpa(
    student_id: int,
    session: AsyncSession = Depends(get_session),
) -> GpaOut:
    gpa = await compute_gpa(session, student_id)
    return GpaOut(student_id=student_id, **gpa)


@router.get("/students/{student_id}/marksheet")
async def download_marksheet(
    student_id: int,
    session: AsyncSession = Depends(get_session),
) -> Response:
    stmt = (
        select(
            Course.code,
            Course.title,
            Exam.name,
            Exam.exam_type,
            Exam.max_marks,
            Mark.marks_obtained,
        )
        .join(Exam, Mark.exam_id == Exam.id)
        .join(Course, Exam.course_id == Course.id)
        .where(Mark.student_id == student_id)
        .order_by(Course.code, Exam.name)
    )
    rows = (await session.execute(stmt)).all()
    if not rows:
        raise HTTPException(status_code=404, detail="No marks found")

    lines = ["course_code,course_title,exam_name,exam_type,max_marks,marks_obtained"]
    for code, title, exam_name, exam_type, max_marks, marks_obtained in rows:
        lines.append(
            f"{code},{title},{exam_name},{exam_type},{max_marks},{marks_obtained}"
        )
    content = "\n".join(lines)
    headers = {"Content-Disposition": f"attachment; filename=marksheet-{student_id}.csv"}
    return Response(content=content, media_type="text/csv", headers=headers)
