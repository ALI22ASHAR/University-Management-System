from fastapi import HTTPException
from uuid import uuid4
from datetime import datetime
from app.assessment.marks_repository import MarksRepository
from app.database.connection import db

from app.assessment.repository import (
    AssessmentRepository
)


class AssessmentService:

    @staticmethod
    def create_assessment(
        data,
        teacher_id
    ):

        offering = db.course_offerings.find_one({
            "offering_id": data.offering_id
        })


        if not offering:

            raise HTTPException(
                status_code=404,
                detail="Course offering not found"
            )


        if offering["teacher_id"] != teacher_id:

            raise HTTPException(
                status_code=403,
                detail="You do not teach this course"
            )


        assessment_id = (
            f"{data.offering_id}-"
            f"{data.assessment_type}-"
            f"{data.title.replace(' ', '_')}"
        )


        existing = (
            AssessmentRepository
            .get_by_id(assessment_id)
        )


        if existing:

            raise HTTPException(
                status_code=409,
                detail="Assessment already exists"
            )


        assessment = {
            "assessment_id": f"ASM-{uuid4().hex[:8].upper()}",
            "offering_id": data.offering_id,
            "assessment_type": data.assessment_type,
            "title": data.title,
            "total_marks": data.total_marks,
            "assessment_date": str(data.assessment_date),
            "status": "draft",
            "created_at": datetime.utcnow()
}


        AssessmentRepository.create_assessment(
            assessment
        )


        return assessment

    @staticmethod
    def save_mark(
        assessment_id,
        data,
        teacher_id
    ):

        assessment = (
            AssessmentRepository
            .get_by_id(assessment_id)
        )


        if not assessment:

            raise HTTPException(
                status_code=404,
                detail="Assessment not found"
            )


        if assessment["status"] != "draft":

            raise HTTPException(
                status_code=409,
                detail="Assessment is locked"
            )


        offering = db.course_offerings.find_one({
            "offering_id":
                assessment["offering_id"]
        })


        if offering["teacher_id"] != teacher_id:

            raise HTTPException(
                status_code=403,
                detail="You do not teach this course"
            )


        if data.obtained_marks > assessment[
            "total_marks"
        ]:

            raise HTTPException(
                status_code=400,
                detail=(
                    "Obtained marks cannot exceed "
                    "total marks"
                )
            )


        AssessmentRepository.save_mark({

            "assessment_id":
                assessment_id,

            "student_id":
                data.student_id,

            "obtained_marks":
                data.obtained_marks
        })


        return {
            "message": "Mark saved successfully"
        }

    @staticmethod
    def submit_assessment(
        assessment_id,
        teacher_id
    ):

        assessment = (
            AssessmentRepository
            .get_by_id(assessment_id)
        )


        if not assessment:

            raise HTTPException(
                status_code=404,
                detail="Assessment not found"
            )


        if assessment["status"] != "draft":

            raise HTTPException(
                status_code=409,
                detail=(
                    "Only draft assessments "
                    "can be submitted"
                )
            )


        offering = db.course_offerings.find_one({

            "offering_id":
                assessment["offering_id"]

        })


        if not offering:

            raise HTTPException(
                status_code=404,
                detail="Course offering not found"
            )


        if offering["teacher_id"] != teacher_id:

            raise HTTPException(
                status_code=403,
                detail="You do not teach this course"
            )


        AssessmentRepository.update_status(
            assessment_id,
            "pending_approval"
        )


        return {
            "message":
                "Assessment submitted successfully"
        }
    @staticmethod
    def get_by_offering(offering_id: str):

        return AssessmentRepository.get_by_offering(
            offering_id
        )

    @staticmethod
    def save_mark(
        assessment_id: str,
        student_id: str,
        obtained_marks
    ):

        assessment = AssessmentRepository.get_by_id(
            assessment_id
        )

        if not assessment:

            raise HTTPException(
                status_code=404,
                detail="Assessment not found"
            )

        total_marks = assessment.get(
            "total_marks"
        )

        if obtained_marks < 0:

            raise HTTPException(
                status_code=400,
                detail="Marks cannot be negative"
            )

        if obtained_marks > total_marks:

            raise HTTPException(
                status_code=400,
                detail=(
                    "Obtained marks cannot exceed "
                    "total marks"
                )
            )

        data = {
            "assessment_id": assessment_id,
            "offering_id": assessment.get(
                "offering_id"
            ),
            "student_id": student_id,
            "obtained_marks": obtained_marks
        }

        MarksRepository.save_mark(
            data
        )

        return data

    @staticmethod
    def get_marks_by_assessment(
        assessment_id: str
    ):

        return MarksRepository.get_marks_by_assessment(
            assessment_id
        )