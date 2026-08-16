from fastapi import APIRouter, Depends

from app.auth.dependencies import get_current_user
from app.student.schema import StudentCreate
from app.student.service import StudentService


router = APIRouter(
    prefix="/students",
    tags=["Students"]
)


@router.post("/")
def create_student(
    data: StudentCreate,
    current_user: dict = Depends(
        get_current_user
    )
):

    return StudentService.create_student(data)


@router.get("/me")
def get_my_profile(
    current_user: dict = Depends(
        get_current_user
    )
):

    if current_user["role"] != "student":

        return {
            "message": "Only students can access this endpoint"
        }

    return StudentService.get_student(
        current_user["user_id"]
    )