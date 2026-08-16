from fastapi import APIRouter, Depends
from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)
from app.auth.roles import require_role
from app.auth.dependencies import get_current_user
from fastapi import Depends

from app.marks.service import MarksService

from app.assessment.schema import (
    AssessmentCreate,
    MarkUpdate
)

from app.assessment.service import (
    AssessmentService
)


router = APIRouter(
    prefix="/assessments",
    tags=["Assessments"]
)


@router.post("/")
def create_assessment(
    data: AssessmentCreate,
    current_user: dict = Depends(
        require_role("teacher")
    )
):

    return AssessmentService.create_assessment(
        data,
        current_user["user_id"]
    )


@router.put("/{assessment_id}/marks")
def save_mark(
    assessment_id: str,
    data: MarkUpdate,
    current_user: dict = Depends(
        require_role("teacher")
    )
):

    return AssessmentService.save_mark(
        assessment_id,
        data,
        current_user["user_id"]
    )
    

@router.post("/{assessment_id}/submit")
def submit_assessment(
    assessment_id: str,
    current_user: dict = Depends(
        require_role("teacher")
    )
):

    return AssessmentService.submit_assessment(
        assessment_id,
        current_user["user_id"]
    )
@router.get(
    "/offering/{offering_id}"
)
def get_offering_assessments(
    offering_id: str,
    current_user=Depends(get_current_user)
):

    return AssessmentService.get_by_offering(
        offering_id
    )
@router.get(
    "/{assessment_id}/marks"
)
def get_assessment_marks(
    assessment_id: str,
    current_user=Depends(get_current_user)
):

    return AssessmentService.get_marks_by_assessment(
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
            detail="Only teachers can submit assessments"
        )

    return MarksService.submit_assessment(
        assessment_id=assessment_id,
        teacher_id=current_user["user_id"]
    )