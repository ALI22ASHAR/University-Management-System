from datetime import datetime

class Teacher:

    def __init__(
        self,
        teacher_id,
        name,
        email,
        department,
        password_hash
    ):

        self.teacher_id = teacher_id
        self.name = name
        self.email = email
        self.department = department
        self.password_hash = password_hash

        self.created_at = datetime.utcnow()

    def to_dict(self):

        return {

            "teacher_id": self.teacher_id,

            "name": self.name,

            "email": self.email,

            "department": self.department,

            "password_hash": self.password_hash,

            "created_at": self.created_at
        }