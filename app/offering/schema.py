from pydantic import BaseModel, Field


class CourseOfferingCreate(BaseModel):

    offering_id: str = Field(
        min_length=3
    )

    course_id: str

    teacher_id: str

    academic_year: str

    semester: str

    section: str