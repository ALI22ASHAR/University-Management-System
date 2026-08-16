from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from app.auth.dependencies import get_current_user
from app.grading.service import GradingService


router = APIRouter(
    prefix="/grading",
    tags=["Grading"]
)


# ---------------------------------------------
# Course Result
# ---------------------------------------------

@router.get(
    "/course/{student_id}/{offering_id}"
)
def get_course_result(
    student_id: str,
    offering_id: str,
    current_user: dict = Depends(
        get_current_user
    )
):

    # Student can view own result
    # Teacher can view results for now

    if (
        current_user["role"] == "student"
        and current_user["user_id"]
        != student_id
    ):

        raise HTTPException(
            status_code=403,
            detail="Not authorized"
        )

    return (
        GradingService
        .calculate_course_result(
            student_id,
            offering_id
        )
    )


# ---------------------------------------------
# Semester GPA
# ---------------------------------------------

@router.get(
    "/semester/{student_id}/{semester}/{academic_year}"
)
def get_semester_gpa(
    student_id: str,
    semester: str,
    academic_year: str,
    current_user: dict = Depends(
        get_current_user
    )
):

    if (
        current_user["role"] == "student"
        and current_user["user_id"]
        != student_id
    ):

        raise HTTPException(
            status_code=403,
            detail="Not authorized"
        )

    return (
        GradingService
        .calculate_semester_gpa(
            student_id,
            semester,
            academic_year
        )
    )


# ---------------------------------------------
# CGPA
# ---------------------------------------------

@router.get(
    "/cgpa/{student_id}"
)
def get_cgpa(
    student_id: str,
    current_user: dict = Depends(
        get_current_user
    )
):
    if (
        current_user["role"] == "student"
        and current_user["user_id"] != student_id
    ):
        raise HTTPException(
            status_code=403,
            detail="Not authorized"
        )

    return GradingService.calculate_cgpa(student_id)


# ---------------------------------------------
# Academic History
# ---------------------------------------------

@router.get(
    "/academic-history/{student_id}"
)
def get_academic_history(
    student_id: str,
    current_user: dict = Depends(
        get_current_user
    )
):
    if (
        current_user["role"] == "student"
        and current_user["user_id"] != student_id
    ):
        raise HTTPException(
            status_code=403,
            detail="Not authorized"
        )

    return GradingService.get_academic_history(student_id)