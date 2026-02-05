from app.schemas.base import SchemaBase


class FacultyCreate(SchemaBase):
    user_id: int
    department_id: int
    designation: str
    workload_hours: int = 0


class FacultyOut(SchemaBase):
    id: int
    user_id: int
    department_id: int
    designation: str
    workload_hours: int