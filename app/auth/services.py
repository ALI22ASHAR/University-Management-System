from fastapi import HTTPException, status

from app.database.connection import db
from app.auth.security import (
    verify_password,
    create_access_token
)


class AuthService:

    @staticmethod
    def login(user_id: str, password: str):

        admin = db.admins.find_one({
            "admin_id": user_id
        })

        if admin:

            if verify_password(
                password,
                admin["password_hash"]
            ):

                token = create_access_token(
                    user_id=user_id,
                    role="admin"
                )

                return token

        teacher = db.teachers.find_one({
            "teacher_id": user_id
        })

        if teacher:

            if verify_password(
                password,
                teacher["password_hash"]
            ):

                token = create_access_token(
                    user_id=user_id,
                    role="teacher"
                )

                return token

        student = db.students.find_one({
            "student_id": user_id
        })

        if student:

            if verify_password(
                password,
                student["password_hash"]
            ):

                token = create_access_token(
                    user_id=user_id,
                    role="student"
                )

                return token

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    @staticmethod
    def change_password(user_id: str, role: str, current_password: str, new_password: str):
        from app.auth.security import hash_password, verify_password

        if not new_password or len(new_password) < 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="New password must be at least 6 characters long."
            )

        if role == "teacher":
            user = db.teachers.find_one({"teacher_id": user_id})
            if not user or not verify_password(current_password, user["password_hash"]):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid current password."
                )

            db.teachers.update_one(
                {"teacher_id": user_id},
                {"$set": {"password_hash": hash_password(new_password)}}
            )
            return {"message": "Password updated successfully"}

        elif role == "student":
            user = db.students.find_one({"student_id": user_id})
            if not user or not verify_password(current_password, user["password_hash"]):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid current password."
                )

            db.students.update_one(
                {"student_id": user_id},
                {"$set": {"password_hash": hash_password(new_password)}}
            )
            return {"message": "Password updated successfully"}

        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid role."
            )