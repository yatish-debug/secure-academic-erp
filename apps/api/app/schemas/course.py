from app.schemas.base import SchemaBase


class CourseCreate(SchemaBase):
    code: str
    title: str
    department_id: int
    credits: int = 3
    semester: int = 1


class CourseOut(SchemaBase):
    id: int
    code: str
    title: str
    department_id: int
    credits: int
    semester: int
    is_active: bool


class FacultyAssignmentCreate(SchemaBase):
    faculty_id: int
    course_id: int
    assigned_hours: int = 0