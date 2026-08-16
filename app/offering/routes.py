from fastapi import APIRouter, Depends

from app.auth.roles import require_role

from app.offering.schema import (
    CourseOfferingCreate
)

from app.offering.service import (
    CourseOfferingService
)


router = APIRouter(
    prefix="/offerings",
    tags=["Course Offerings"]
)


@router.post("/")
def create_offering(
    data: CourseOfferingCreate,
    current_user: dict = Depends(
        require_role("teacher")
    )
):

    return CourseOfferingService.create_offering(
        data
    )


@router.get("/my-courses")
def get_my_courses(
    current_user: dict = Depends(
        require_role("teacher")
    )
):

    return CourseOfferingService.get_teacher_offerings(
        current_user["user_id"]
    )
