from app.schemas.base import SchemaBase


class DepartmentCreate(SchemaBase):
    name: str
    code: str


class DepartmentOut(SchemaBase):
    id: int
    name: str
    code: str