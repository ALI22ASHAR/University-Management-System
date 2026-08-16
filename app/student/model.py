from datetime import datetime, timezone


class Student:

    def __init__(
        self,
        student_id: str,
        name: str,
        email: str,
        department: str,
        batch: str,
        semester: int,
        password_hash: str
    ):

        self.student_id = student_id
        self.name = name
        self.email = email
        self.department = department
        self.batch = batch
        self.semester = semester
        self.password_hash = password_hash

        self.created_at = datetime.now(timezone.utc)
        self.updated_at = self.created_at

    def to_dict(self):

        return {
            "student_id": self.student_id,
            "name": self.name,
            "email": self.email,
            "department": self.department,
            "batch": self.batch,
            "semester": self.semester,
            "password_hash": self.password_hash,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }