from __future__ import annotations

from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base
from app.models.base import TimestampMixin


class Course(Base, TimestampMixin):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(255))
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id"))
    credits: Mapped[int] = mapped_column(Integer, default=3)
    semester: Mapped[int] = mapped_column(Integer, default=1)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    department = relationship("Department", back_populates="courses")
    faculty_assignments = relationship("FacultyCourse", back_populates="course")
    enrollments = relationship("Enrollment", back_populates="course")
    attendance_records = relationship("AttendanceRecord", back_populates="course")
    exams = relationship("Exam", back_populates="course")


class FacultyCourse(Base, TimestampMixin):
    __tablename__ = "faculty_courses"

    id: Mapped[int] = mapped_column(primary_key=True)
    faculty_id: Mapped[int] = mapped_column(ForeignKey("faculty.id"))
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"))
    assigned_hours: Mapped[int] = mapped_column(Integer, default=0)

    faculty = relationship("Faculty", back_populates="course_assignments")
    course = relationship("Course", back_populates="faculty_assignments")