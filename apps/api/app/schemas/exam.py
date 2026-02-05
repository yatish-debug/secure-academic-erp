from datetime import date

from app.models.exam import ExamType
from app.schemas.base import SchemaBase


class ExamCreate(SchemaBase):
    course_id: int
    name: str
    exam_type: ExamType
    max_marks: int = 100
    date: date


class ExamOut(SchemaBase):
    id: int
    course_id: int
    name: str
    exam_type: ExamType
    max_marks: int
    date: date


class MarkCreate(SchemaBase):
    student_id: int
    exam_id: int
    marks_obtained: int


class MarkOut(SchemaBase):
    id: int
    student_id: int
    exam_id: int
    marks_obtained: int


class GpaOut(SchemaBase):
    student_id: int
    gpa: float
    cgpa: float