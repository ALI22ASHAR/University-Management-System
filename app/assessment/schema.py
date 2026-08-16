from datetime import date

from pydantic import BaseModel, Field



class AssessmentCreate(BaseModel):

    offering_id: str

    assessment_type: str = Field(
        examples=["quiz"]
    )

    title: str

    total_marks: int = Field(
        gt=0
    )

    assessment_date: date
    
class MarkUpdate(BaseModel):

    student_id: str

    obtained_marks: float = Field(
        ge=0
    )



class MarkUpdate(BaseModel):

    student_id: str

    obtained_marks: float = Field(
        ge=0
    )