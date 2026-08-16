from pydantic import BaseModel, Field


class CourseCreate(BaseModel):

    course_id: str = Field(
        min_length=2
    )

    course_name: str = Field(
        min_length=2
    )

    credit_hours: int = Field(
        ge=1,
        le=6
    )

    department: str