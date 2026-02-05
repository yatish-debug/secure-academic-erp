from __future__ import annotations

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base
from app.models.base import TimestampMixin


class Faculty(Base, TimestampMixin):
    __tablename__ = "faculty"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id"))
    designation: Mapped[str] = mapped_column(String(100))
    workload_hours: Mapped[int] = mapped_column(Integer, default=0)

    user = relationship("User", back_populates="faculty")
    department = relationship("Department", back_populates="faculty")
    course_assignments = relationship("FacultyCourse", back_populates="faculty")