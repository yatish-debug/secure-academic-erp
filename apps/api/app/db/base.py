from app.db.base_class import Base
from app.models.user import User  # noqa: F401
from app.models.department import Department  # noqa: F401
from app.models.course import Course, FacultyCourse  # noqa: F401
from app.models.student import Student  # noqa: F401
from app.models.faculty import Faculty  # noqa: F401
from app.models.enrollment import Enrollment  # noqa: F401
from app.models.fee import FeeStructure, FeePayment, LedgerEntry, Scholarship  # noqa: F401
from app.models.attendance import AttendanceRecord  # noqa: F401
from app.models.exam import Exam, Mark  # noqa: F401
from app.models.audit import AuditLog  # noqa: F401
from app.models.document import StudentDocument  # noqa: F401
from app.models.token import RefreshToken  # noqa: F401