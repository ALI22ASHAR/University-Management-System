from app.database.connection import db


class MarksRepository:

    @staticmethod
    def get_mark(
        assessment_id: str,
        student_id: str
    ):

        return db.marks.find_one(
            {
                "assessment_id": assessment_id,
                "student_id": student_id
            },
            {
                "_id": 0
            }
        )

    @staticmethod
    def get_marks_by_assessment(
        assessment_id: str
    ):

        return list(
            db.marks.find(
                {
                    "assessment_id": assessment_id
                },
                {
                    "_id": 0
                }
            )
        )

    @staticmethod
    def save_mark(data):

        return db.marks.update_one(
            {
                "assessment_id": data["assessment_id"],
                "student_id": data["student_id"]
            },
            {
                "$set": data
            },
            upsert=True
        )