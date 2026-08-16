from app.database.connection import db


class MarksRepository:

    @staticmethod
    def create(mark):
        result = db.marks.insert_one(mark)

        return result.inserted_id


    @staticmethod
    def get_by_student_and_assessment(
        student_id: str,
        assessment_id: str
    ):

        return db.marks.find_one(
            {
                "student_id": student_id,
                "assessment_id": assessment_id
            },
            {
                "_id": 0
            }
        )


    @staticmethod
    def update(
        student_id: str,
        assessment_id: str,
        obtained_marks: float
    ):

        return db.marks.update_one(
            {
                "student_id": student_id,
                "assessment_id": assessment_id
            },
            {
                "$set": {
                    "obtained_marks": obtained_marks
                }
            }
        )


    @staticmethod
    def get_by_assessment(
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



class MarksRepository:

    @staticmethod
    def create_indexes():

        db.marks.create_index(
            [
                ("student_id", 1),
                ("assessment_id", 1)
            ],
            unique=True
        )

    @staticmethod
    def create(mark):

        result = db.marks.insert_one(mark)

        return result.inserted_id

    @staticmethod
    def get_by_student_and_assessment(
        student_id: str,
        assessment_id: str
    ):

        return db.marks.find_one(
            {
                "student_id": student_id,
                "assessment_id": assessment_id
            },
            {
                "_id": 0
            }
        )

    @staticmethod
    def update(
        student_id: str,
        assessment_id: str,
        obtained_marks: float
    ):

        return db.marks.update_one(
            {
                "student_id": student_id,
                "assessment_id": assessment_id
            },
            {
                "$set": {
                    "obtained_marks": obtained_marks
                }
            }
        )

    @staticmethod
    def get_by_assessment(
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
def submit(
    assessment_id: str,
    teacher_id: str
):

    from datetime import datetime

    return db.assessments.update_one(
        {
            "assessment_id": assessment_id
        },
        {
            "$set": {
                "status": "submitted",
                "submitted_by": teacher_id,
                "submitted_at": datetime.utcnow()
            }
        }
    )