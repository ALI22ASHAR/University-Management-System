from app.database.connection import db


class CourseRepository:

    collection = db["courses"]


    @classmethod
    def create(cls, course):

        return cls.collection.insert_one(
            course.to_dict()
        )


    @classmethod
    def get_by_id(cls, course_id):

        return cls.collection.find_one({
            "course_id": course_id
        })


    @classmethod
    def get_all(cls):

        return list(
            cls.collection.find(
                {},
                {
                    "_id": 0
                }
            )
        )