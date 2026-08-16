from fastapi import HTTPException

from app.auth.security import hash_password

from app.student.model import Student
from app.student.repository import StudentRepository


class StudentService:

    @staticmethod
    def create_student(data):

        existing = StudentRepository.get_by_id(
            data.student_id
        )

        if existing:

            raise HTTPException(
                status_code=409,
                detail="Student already exists"
            )

        password_hash = hash_password(
            data.password
        )

        student = Student(
            student_id=data.student_id,
            name=data.name,
            email=data.email,
            department=data.department,
            batch=data.batch,
            semester=data.semester,
            password_hash=password_hash
        )

        StudentRepository.create(student)

        return student


    @staticmethod
    def get_student(student_id):

        student = StudentRepository.get_by_id(
            student_id
        )

        if not student:

            raise HTTPException(
                status_code=404,
                detail="Student not found"
            )

        student.pop(
            "password_hash",
            None
        )

        student.pop(
            "_id",
            None
        )

        return student