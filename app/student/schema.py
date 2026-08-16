from pydantic import BaseModel, Field


class StudentCreate(BaseModel):

    student_id: str = Field(min_length=3)

    name: str = Field(min_length=2)

    email: str

    department: str

    batch: str

    semester: int = Field(
        ge=1,
        le=12
    )

    password: str = Field(
        min_length=8
    )