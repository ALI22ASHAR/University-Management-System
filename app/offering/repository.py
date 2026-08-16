from app.database.connection import db


class CourseOfferingRepository:

    collection = db["course_offerings"]


    @classmethod
    def create(cls, offering):

        return cls.collection.insert_one(
            offering
        )


    @classmethod
    def get_by_id(cls, offering_id):

        return cls.collection.find_one({
            "offering_id": offering_id
        })


    @classmethod
    def get_by_teacher(cls, teacher_id):

        return list(
            cls.collection.find(
                {
                    "teacher_id": teacher_id
                },
                {
                    "_id": 0
                }
            )
        )

