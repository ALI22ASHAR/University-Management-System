from app.teacher.model import Teacher

from app.teacher.repository import TeacherRepository

import bcrypt

class TeacherService:

    @staticmethod
    def create_teacher(data):

        password = bcrypt.hashpw(
            data.password.encode(),
            bcrypt.gensalt()
        ).decode()

        teacher = Teacher(

            teacher_id=data.teacher_id,

            name=data.name,

            email=data.email,

            department=data.department,

            password_hash=password
        )

        TeacherRepository.create(
            teacher
        )

        return teacher