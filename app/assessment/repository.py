from app.database.connection import db


class AssessmentRepository:

    assessments = db["assessments"]
    marks = db["marks"]

    @classmethod
    def get_by_id(cls, assessment_id):

        return cls.assessments.find_one({
            "assessment_id": assessment_id
        })

    @classmethod
    def create_assessment(cls, assessment):

        return cls.assessments.insert_one(assessment)

    @classmethod
    def update_status(
        cls,
        assessment_id,
        status
    ):

        return cls.assessments.update_one(
            {
                "assessment_id":
                    assessment_id
            },

            {
                "$set": {
                    "status": status
                }
            }
        )

    @classmethod
    def save_mark(cls, mark):

        return cls.marks.update_one(
            {
                "assessment_id": mark["assessment_id"],
                "student_id": mark["student_id"]
            },
            {
                "$set": mark
            },
            upsert=True
        )

    @classmethod
    def get_by_offering(cls, offering_id):
        return list(
            cls.assessments.find(
                {
                    "offering_id": offering_id
                },
                {
                    "_id": 0
                }
            )
        )