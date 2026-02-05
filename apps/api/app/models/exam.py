from __future__ import annotations

import enum
from datetime import date

from sqlalchemy import Date, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base
from app.models.base import TimestampMixin


class ExamType(str, enum.Enum):
    internal = "internal"
    external = "external"


class Exam(Base, TimestampMixin):
    __tablename__ = "exams"

    id: Mapped[int] = mapped_column(primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"))
    name: Mapped[str] = mapped_column(String(255))
    exam_type: Mapped[ExamType] = mapped_column(Enum(ExamType))
    max_marks: Mapped[int] = mapped_column(Integer, default=100)
    date: Mapped[date] = mapped_column(Date)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"))

    course = relationship("Course", back_populates="exams")
    marks = relationship("Mark", back_populates="exam")


class Mark(Base, TimestampMixin):
    __tablename__ = "marks"

    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"))
    exam_id: Mapped[int] = mapped_column(ForeignKey("exams.id"))
    marks_obtained: Mapped[int] = mapped_column(Integer)

    student = relationship("Student", back_populates="marks")
    exam = relationship("Exam", back_populates="marks")