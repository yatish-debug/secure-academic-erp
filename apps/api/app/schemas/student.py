from datetime import date

from app.models.student import StudentStatus
from app.schemas.base import SchemaBase


class StudentCreate(SchemaBase):
    department_id: int
    roll_number: str | None = None
    admission_no: str | None = None
    program: str | None = None
    status: StudentStatus = StudentStatus.applied
    enrollment_date: date | None = None
    graduation_date: date | None = None
    document_number: str | None = None
    guardian_name: str | None = None
    guardian_phone: str | None = None
    user_id: int | None = None


class StudentUpdate(SchemaBase):
    department_id: int | None = None
    program: str | None = None
    status: StudentStatus | None = None
    enrollment_date: date | None = None
    graduation_date: date | None = None
    document_number: str | None = None
    guardian_name: str | None = None
    guardian_phone: str | None = None
    user_id: int | None = None


class StudentOut(SchemaBase):
    id: int
    department_id: int
    roll_number: str
    admission_no: str | None = None
    program: str | None = None
    status: StudentStatus
    enrollment_date: date | None = None
    graduation_date: date | None = None
    guardian_name: str | None = None


class EnrollmentCreate(SchemaBase):
    course_id: int
    academic_year: str
    semester: int


class StudentDocumentOut(SchemaBase):
    id: int
    student_id: int
    doc_type: str
    file_path: str
    status: str


class DocumentVerifyRequest(SchemaBase):
    status: str