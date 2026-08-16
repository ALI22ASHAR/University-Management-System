from fastapi import APIRouter, Depends, HTTPException

from app.auth.dependencies import get_current_user
from app.marks.schema import MarkCreate
from app.marks.service import MarksService


router = APIRouter(
    prefix="/marks",
    tags=["Marks"]
)


@router.post("/")
def save_marks(
    data: MarkCreate,
    current_user=Depends(get_current_user)
):

    # -----------------------------
    # Teacher-only access
    # -----------------------------

    if current_user["role"] != "teacher":

        from fastapi import HTTPException

        raise HTTPException(
            status_code=403,
            detail="Only teachers can enter marks"
        )


    return MarksService.save_marks(
        student_id=data.student_id,
        assessment_id=data.assessment_id,
        obtained_marks=data.obtained_marks
    )


@router.get("/{assessment_id}")
def get_marks(
    assessment_id: str,
    current_user=Depends(get_current_user)
):

    # -----------------------------
    # Teacher-only access
    # -----------------------------

    if current_user["role"] != "teacher":

        from fastapi import HTTPException

        raise HTTPException(
            status_code=403,
            detail="Only teachers can view assessment marks"
        )


    return MarksService.get_marks_by_assessment(
        assessment_id
    )
    
@router.get("/mark-sheet/{assessment_id}")
def get_mark_sheet(
    assessment_id: str,
    current_user=Depends(get_current_user)
):

    if current_user["role"] != "teacher":

        from fastapi import HTTPException

        raise HTTPException(
            status_code=403,
            detail="Only teachers can view mark sheets"
        )

    return MarksService.get_mark_sheet(
        assessment_id
    )


@router.post(
    "/{assessment_id}/submit"
)
def submit_assessment(
    assessment_id: str,
    current_user: dict = Depends(
        get_current_user
    )
):

    if current_user["role"] != "teacher":

        raise HTTPException(
            status_code=403,
            detail="Only teachers can submit marks"
        )

    return MarksService.submit_assessment(
        assessment_id=assessment_id,
        teacher_id=current_user["user_id"]
    )
