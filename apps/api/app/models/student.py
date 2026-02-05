from __future__ import annotations

import enum
from datetime import date

from sqlalchemy import Date, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base
from app.models.base import TimestampMixin


class StudentStatus(str, enum.Enum):
    applied = "applied"
    admitted = "admitted"
    enrolled = "enrolled"
    graduated = "graduated"
    inactive = "inactive"


class Student(Base, TimestampMixin):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, unique=True)
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id"))

    roll_number: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    admission_no: Mapped[str | None] = mapped_column(String(50), nullable=True)
    program: Mapped[str | None] = mapped_column(String(100), nullable=True)

    status: Mapped[StudentStatus] = mapped_column(Enum(StudentStatus), default=StudentStatus.applied)
    enrollment_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    graduation_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    document_number_enc: Mapped[str | None] = mapped_column(String(255), nullable=True)
    guardian_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    guardian_phone_enc: Mapped[str | None] = mapped_column(String(255), nullable=True)

    user = relationship("User", back_populates="student")
    department = relationship("Department", back_populates="students")
    enrollments = relationship("Enrollment", back_populates="student")
    documents = relationship("StudentDocument", back_populates="student")
    attendance_records = relationship("AttendanceRecord", back_populates="student")
    marks = relationship("Mark", back_populates="student")
    fees = relationship("FeePayment", back_populates="student")
    ledger_entries = relationship("LedgerEntry", back_populates="student")
    scholarships = relationship("Scholarship", back_populates="student")