from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.exam import Mark, Exam
from app.models.course import Course


async def compute_gpa(session: AsyncSession, student_id: int) -> dict[str, float]:
    stmt = (
        select(Mark.marks_obtained, Exam.max_marks, Course.credits)
        .join(Exam, Mark.exam_id == Exam.id)
        .join(Course, Exam.course_id == Course.id)
        .where(Mark.student_id == student_id)
    )
    rows = (await session.execute(stmt)).all()
    if not rows:
        return {"gpa": 0.0, "cgpa": 0.0}

    total_points = 0.0
    total_credits = 0.0
    for marks_obtained, max_marks, credits in rows:
        if max_marks <= 0:
            continue
        grade_point = (float(marks_obtained) / float(max_marks)) * 10
        total_points += grade_point * float(credits)
        total_credits += float(credits)

    gpa = total_points / total_credits if total_credits else 0.0
    return {"gpa": round(gpa, 2), "cgpa": round(gpa, 2)}