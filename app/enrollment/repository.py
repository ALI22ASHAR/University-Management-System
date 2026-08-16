from app.database.connection import db


class EnrollmentRepository:

    collection = db["enrollments"]


    @classmethod
    def create(cls, enrollment):

        return cls.collection.insert_one(
            enrollment
        )


    @classmethod
    def find_by_course(cls, course_id):

        return list(
            cls.collection.find(
                {
                    "course_id": course_id
                },
                {
                    "_id": 0
                }
            )
        )


    @classmethod
    def find_by_student(cls, student_id):

        return list(
            cls.collection.find(
                {
                    "student_id": student_id
                },
                {
                    "_id": 0
                }
            )
        )