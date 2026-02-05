from app.schemas.base import SchemaBase
from app.schemas.user import UserCreate, UserUpdate, UserOut
from app.schemas.auth import LoginRequest, TokenResponse, RefreshRequest, LogoutRequest
from app.schemas.department import DepartmentCreate, DepartmentOut
from app.schemas.course import CourseCreate, CourseOut, FacultyAssignmentCreate
from app.schemas.student import (
    StudentCreate,
    StudentUpdate,
    StudentOut,
    EnrollmentCreate,
    StudentDocumentOut,
    DocumentVerifyRequest,
)
from app.schemas.faculty import FacultyCreate, FacultyOut
from app.schemas.fee import (
    FeeStructureCreate,
    FeeStructureOut,
    FeePaymentCreate,
    FeePaymentOut,
    FeePaymentUpdate,
    FeeChargeCreate,
    LedgerEntryOut,
    ScholarshipCreate,
    ScholarshipOut,
    FeeSummaryOut,
)
from app.schemas.attendance import AttendanceCreate, AttendanceOut, AttendanceSummaryOut
from app.schemas.exam import ExamCreate, ExamOut, MarkCreate, MarkOut, GpaOut
from app.schemas.admin import AdminOverviewOut, AuditLogOut
