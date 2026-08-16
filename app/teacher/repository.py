from app.database.connection import db

class TeacherRepository:

    collection = db["teachers"]

    @classmethod
    def create(cls, teacher):

        return cls.collection.insert_one(
            teacher.to_dict()
        )