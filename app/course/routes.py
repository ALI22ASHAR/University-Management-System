from fastapi import APIRouter, Depends

from app.auth.dependencies import get_current_user

from app.course.schema import CourseCreate
from app.course.service import CourseService


router = APIRouter(
    prefix="/courses",
    tags=["Courses"]
)


@router.post("/")
def create_course(
    data: CourseCreate,
    current_user: dict = Depends(
        get_current_user
    )
):

    return CourseService.create_course(data)


@router.get("/")
def get_courses(
    current_user: dict = Depends(
        get_current_user
    )
):

    return CourseService.get_courses()


@router.get("/{course_id}")
def get_course(
    course_id: str,
    current_user: dict = Depends(
        get_current_user
    )
):

    return CourseService.get_course(
        course_id
    )