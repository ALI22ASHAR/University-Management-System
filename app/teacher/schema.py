from pydantic import BaseModel

class TeacherCreate(BaseModel):

    teacher_id: str

    name: str

    email: str

    department: str

    password: str