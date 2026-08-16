from typing import Optional, Union
from pydantic import BaseModel, model_validator


class EnrollmentCreate(BaseModel):

    student_id: str

    course_id: Optional[str] = None

    semester: Optional[Union[int, str]] = None

    section: Optional[str] = None

    offering_id: Optional[str] = None

    @model_validator(mode="after")
    def check_offering_or_direct_fields(self) -> "EnrollmentCreate":
        if not self.offering_id:
            if not self.course_id or self.semester is None or not self.section:
                raise ValueError(
                    "Either offering_id must be provided, or course_id, semester, and section must all be provided"
                )
        return self