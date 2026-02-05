from fastapi import APIRouter

from app.api.api_v1.endpoints import (
    auth,
    users,
    departments,
    courses,
    students,
    faculty,
    fees,
    attendance,
    exams,
    admin,
)

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(departments.router, prefix="/departments", tags=["departments"])
api_router.include_router(courses.router, prefix="/courses", tags=["courses"])
api_router.include_router(students.router, prefix="/students", tags=["students"])
api_router.include_router(faculty.router, prefix="/faculty", tags=["faculty"])
api_router.include_router(fees.router, prefix="/fees", tags=["fees"])
api_router.include_router(attendance.router, prefix="/attendance", tags=["attendance"])
api_router.include_router(exams.router, prefix="/exams", tags=["exams"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])