from app.database.connection import db


class StudentRepository:

    collection = db["students"]


    @classmethod
    def create(cls, student):

        return cls.collection.insert_one(
            student.to_dict()
        )


    @classmethod
    def get_by_id(cls, student_id):

        return cls.collection.find_one({
            "student_id": student_id
        })


    @classmethod
    def get_all(cls):

        return list(
            cls.collection.find(
                {},
                {
                    "_id": 0,
                    "password_hash": 0
                }
            )
        )