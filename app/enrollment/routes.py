from fastapi import APIRouter, Depends

from app.auth.dependencies import get_current_user

from app.enrollment.schema import EnrollmentCreate
from app.enrollment.service import EnrollmentService


router = APIRouter(
    prefix="/enrollments",
    tags=["Enrollments"]
)


@router.post("/")
def enroll_student(
    data: EnrollmentCreate,
    current_user: dict = Depends(
        get_current_user
    )
):

    return EnrollmentService.enroll_student(data)


@router.get("/course/{course_id}")
def get_course_students(
    course_id: str,
    current_user: dict = Depends(
        get_current_user
    )
):

    from app.enrollment.repository import (
        EnrollmentRepository
    )

    return EnrollmentRepository.find_by_course(
        course_id
    )