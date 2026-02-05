from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_roles
from app.db.session import get_session
from app.models.course import Course
from app.models.department import Department
from app.models.document import DocumentStatus, StudentDocument
from app.models.enrollment import Enrollment
from app.models.student import Student
from app.models.user import RoleEnum, User
from app.schemas.student import (
    DocumentVerifyRequest,
    EnrollmentCreate,
    StudentCreate,
    StudentDocumentOut,
    StudentOut,
    StudentUpdate,
)
from app.services.audit import log_event
from app.utils.encryption import encrypt_text
from app.utils.roll_number import generate_roll_number

router = APIRouter()

UPLOAD_DIR = Path(__file__).resolve().parents[4] / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.get("", response_model=list[StudentOut])
async def list_students(
    session: AsyncSession = Depends(get_session),
    _: User = Depends(require_roles(RoleEnum.admin, RoleEnum.faculty)),
) -> list[StudentOut]:
    result = await session.execute(select(Student))
    return list(result.scalars().all())


@router.get("/{student_id}", response_model=StudentOut)
async def get_student(
    student_id: int,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(require_roles(RoleEnum.admin, RoleEnum.faculty)),
) -> StudentOut:
    result = await session.execute(select(Student).where(Student.id == student_id))
    student = result.scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@router.post("", response_model=StudentOut, status_code=status.HTTP_201_CREATED)
async def create_student(
    payload: StudentCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles(RoleEnum.admin)),
) -> StudentOut:
    dept = await session.execute(select(Department).where(Department.id == payload.department_id))
    department = dept.scalar_one_or_none()
    if not department:
        raise HTTPException(status_code=404, detail="Department not found")

    roll_number = payload.roll_number
    if not roll_number:
        count_stmt = select(func.count()).where(Student.department_id == payload.department_id)
        existing = (await session.execute(count_stmt)).scalar_one()
        roll_number = generate_roll_number(department.code, existing + 1, payload.enrollment_date)

    student = Student(
        user_id=payload.user_id,
        department_id=payload.department_id,
        roll_number=roll_number,
        admission_no=payload.admission_no,
        program=payload.program,
        status=payload.status,
        enrollment_date=payload.enrollment_date,
        graduation_date=payload.graduation_date,
        document_number_enc=encrypt_text(payload.document_number),
        guardian_name=payload.guardian_name,
        guardian_phone_enc=encrypt_text(payload.guardian_phone),
    )
    session.add(student)
    await session.commit()
    await session.refresh(student)

    await log_event(
        session=session,
        action="create",
        entity_type="student",
        entity_id=student.id,
        user_id=current_user.id,
        request=request,
    )

    return student


@router.patch("/{student_id}", response_model=StudentOut)
async def update_student(
    student_id: int,
    payload: StudentUpdate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles(RoleEnum.admin)),
) -> StudentOut:
    result = await session.execute(select(Student).where(Student.id == student_id))
    student = result.scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    data = payload.model_dump(exclude_unset=True)
    if "document_number" in data:
        student.document_number_enc = encrypt_text(data.pop("document_number"))
    if "guardian_phone" in data:
        student.guardian_phone_enc = encrypt_text(data.pop("guardian_phone"))

    for field, value in data.items():
        setattr(student, field, value)

    await session.commit()
    await session.refresh(student)

    await log_event(
        session=session,
        action="update",
        entity_type="student",
        entity_id=student.id,
        user_id=current_user.id,
        request=request,
    )

    return student


@router.post("/{student_id}/enroll", status_code=status.HTTP_201_CREATED)
async def enroll_student(
    student_id: int,
    payload: EnrollmentCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles(RoleEnum.admin, RoleEnum.faculty)),
) -> dict:
    student = await session.execute(select(Student).where(Student.id == student_id))
    if not student.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Student not found")
    course = await session.execute(select(Course).where(Course.id == payload.course_id))
    if not course.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Course not found")

    enrollment = Enrollment(
        student_id=student_id,
        course_id=payload.course_id,
        academic_year=payload.academic_year,
        semester=payload.semester,
    )
    session.add(enrollment)
    await session.commit()
    await log_event(
        session=session,
        action="enroll",
        entity_type="student",
        entity_id=student_id,
        user_id=current_user.id,
        request=request,
        detail=payload.model_dump(),
    )
    return {"status": "ok"}


@router.post("/{student_id}/documents", response_model=StudentDocumentOut)
async def upload_document(
    student_id: int,
    doc_type: str,
    request: Request,
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles(RoleEnum.admin, RoleEnum.faculty)),
) -> StudentDocumentOut:
    original_name = Path(file.filename).name
    safe_name = f"student-{student_id}-{date.today().isoformat()}-{original_name}"
    path = UPLOAD_DIR / safe_name
    with path.open("wb") as f:
        f.write(await file.read())

    doc = StudentDocument(
        student_id=student_id,
        doc_type=doc_type,
        file_path=str(path),
        status=DocumentStatus.pending,
    )
    session.add(doc)
    await session.commit()
    await session.refresh(doc)
    await log_event(
        session=session,
        action="upload",
        entity_type="student_document",
        entity_id=doc.id,
        user_id=current_user.id,
        request=request,
        detail={"doc_type": doc_type, "file_path": doc.file_path},
    )
    return doc


@router.patch("/{student_id}/documents/{doc_id}", response_model=StudentDocumentOut)
async def verify_document(
    student_id: int,
    doc_id: int,
    payload: DocumentVerifyRequest,
    request: Request,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles(RoleEnum.admin, RoleEnum.faculty)),
) -> StudentDocumentOut:
    result = await session.execute(
        select(StudentDocument).where(StudentDocument.id == doc_id, StudentDocument.student_id == student_id)
    )
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    doc.status = DocumentStatus(payload.status)
    doc.verified_by = current_user.id
    doc.verified_at = datetime.now(timezone.utc)

    await session.commit()
    await session.refresh(doc)
    await log_event(
        session=session,
        action="verify",
        entity_type="student_document",
        entity_id=doc.id,
        user_id=current_user.id,
        request=request,
        detail=payload.model_dump(),
    )
    return doc
