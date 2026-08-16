from pydantic import BaseModel, Field


class MarkCreate(BaseModel):

    student_id: str

    assessment_id: str

    obtained_marks: float = Field(
        ge=0
    )