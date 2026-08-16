from fastapi import APIRouter, Depends

from app.auth.roles import require_role

from app.teacher.schema import TeacherCreate
from app.teacher.service import TeacherService


router = APIRouter(
    prefix="/teachers",
    tags=["Teachers"]
)


@router.post("/")
def create_teacher(
    data: TeacherCreate,
    current_user: dict = Depends(
        require_role("teacher")
    )
):

    teacher = TeacherService.create_teacher(data)

    return {
        "message": "Teacher Created",
        "teacher_id": teacher.teacher_id
    }