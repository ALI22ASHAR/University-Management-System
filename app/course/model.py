from datetime import datetime, timezone


class Course:

    def __init__(
        self,
        course_id: str,
        course_name: str,
        credit_hours: int,
        department: str
    ):

        self.course_id = course_id
        self.course_name = course_name
        self.credit_hours = credit_hours
        self.department = department

        self.created_at = datetime.now(timezone.utc)
        self.updated_at = self.created_at


    def to_dict(self):

        return {
            "course_id": self.course_id,
            "course_name": self.course_name,
            "credit_hours": self.credit_hours,
            "department": self.department,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
