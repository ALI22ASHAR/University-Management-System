from datetime import datetime
from fastapi import HTTPException

from app.database.connection import db
from app.marks.repository import MarksRepository


class MarksService:

    @staticmethod
    def save_marks(
        student_id: str,
        assessment_id: str,
        obtained_marks: float
    ):
        student = db.students.find_one({
            "student_id": student_id
        })

        if not student:
            raise HTTPException(
                status_code=404,
                detail="Student not found"
            )

        assessment = db.assessments.find_one({
            "assessment_id": assessment_id
        })

        if not assessment:
            raise HTTPException(
                status_code=404,
                detail="Assessment not found"
            )

        # ---------------------------------
        # LOCKING
        # ---------------------------------
        if assessment.get("status", "draft") != "draft":
            raise HTTPException(
                status_code=400,
                detail=(
                    "Assessment is submitted and "
                    "marks cannot be modified"
                )
            )

        # ---------------------------------
        # Check offering
        # ---------------------------------
        offering_id = assessment.get(
            "offering_id"
        )

        if not offering_id:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Assessment is not linked "
                    "to a course offering"
                )
            )

        # ---------------------------------
        # Enrollment validation
        # ---------------------------------
        enrollment = db.enrollments.find_one({
            "student_id": student_id,
            "offering_id": offering_id
        })

        if not enrollment:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Student is not enrolled "
                    "in this course offering"
                )
            )

        # ---------------------------------
        # Validate marks
        # ---------------------------------
        total_marks = assessment.get(
            "total_marks"
        )

        if total_marks is None:
            raise HTTPException(
                status_code=400,
                detail="Assessment total marks are missing"
            )

        if obtained_marks < 0:
            raise HTTPException(
                status_code=400,
                detail="Obtained marks cannot be negative"
            )

        if obtained_marks > total_marks:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Obtained marks cannot exceed "
                    f"total marks ({total_marks})"
                )
            )

        # ---------------------------------
        # Create / Update
        # ---------------------------------
        existing = (
            MarksRepository
            .get_by_student_and_assessment(
                student_id,
                assessment_id
            )
        )

        if existing:
            MarksRepository.update(
                student_id,
                assessment_id,
                obtained_marks
            )

            return {
                "message": "Marks updated successfully",
                "student_id": student_id,
                "assessment_id": assessment_id,
                "obtained_marks": obtained_marks
            }

        mark = {
            "student_id": student_id,
            "assessment_id": assessment_id,
            "offering_id": offering_id,
            "obtained_marks": obtained_marks
        }

        MarksRepository.create(mark)

        return {
            "message": "Marks saved successfully",
            "student_id": student_id,
            "assessment_id": assessment_id,
            "obtained_marks": obtained_marks
        }

    @staticmethod
    def get_marks_by_assessment(
        assessment_id: str
    ):
        assessment = db.assessments.find_one(
            {
                "assessment_id": assessment_id
            }
        )

        if not assessment:
            raise HTTPException(
                status_code=404,
                detail="Assessment not found"
            )

        return MarksRepository.get_by_assessment(
            assessment_id
        )

    @staticmethod
    def get_mark_sheet(assessment_id: str):
        # ---------------------------------
        # Get assessment
        # ---------------------------------
        assessment = db.assessments.find_one(
            {
                "assessment_id": assessment_id
            },
            {
                "_id": 0
            }
        )

        if not assessment:
            raise HTTPException(
                status_code=404,
                detail="Assessment not found"
            )

        # ---------------------------------
        # Get offering
        # ---------------------------------
        offering = db.course_offerings.find_one(
            {
                "offering_id": assessment["offering_id"]
            },
            {
                "_id": 0
            }
        )

        if not offering:
            raise HTTPException(
                status_code=404,
                detail="Course offering not found"
            )

        # ---------------------------------
        # Get enrolled students
        # ---------------------------------
        enrollments = list(
            db.enrollments.find(
                {
                    "offering_id": assessment["offering_id"]
                },
                {
                    "_id": 0
                }
            )
        )

        # ---------------------------------
        # Build mark sheet
        # ---------------------------------
        mark_sheet = []

        for enrollment in enrollments:
            student_id = enrollment["student_id"]

            student = db.students.find_one(
                {
                    "student_id": student_id
                },
                {
                    "_id": 0
                }
            )

            existing_mark = (
                MarksRepository
                .get_by_student_and_assessment(
                    student_id,
                    assessment_id
                )
            )

            mark_sheet.append(
                {
                    "student_id": student_id,
                    "student_name": (
                        student.get("name", "")
                        if student
                        else ""
                    ),
                    "obtained_marks": (
                        existing_mark.get(
                            "obtained_marks"
                        )
                        if existing_mark
                        else None
                    ),
                    "total_marks": assessment[
                        "total_marks"
                    ]
                }
            )

        return {
            "assessment": assessment,
            "offering": offering,
            "students": mark_sheet
        }

    @staticmethod
    def submit_assessment(
        assessment_id: str,
        teacher_id: str
    ):
        # ---------------------------------
        # Get assessment
        # ---------------------------------
        assessment = db.assessments.find_one({
            "assessment_id": assessment_id
        })

        if not assessment:
            raise HTTPException(
                status_code=404,
                detail="Assessment not found"
            )

        # ---------------------------------
        # Check status
        # ---------------------------------
        if assessment.get("status", "draft") != "draft":
            raise HTTPException(
                status_code=400,
                detail=(
                    "Assessment has already "
                    "been submitted"
                )
            )

        # ---------------------------------
        # Get offering
        # ---------------------------------
        offering = db.course_offerings.find_one({
            "offering_id": assessment.get(
                "offering_id"
            )
        })

        if not offering:
            raise HTTPException(
                status_code=404,
                detail="Course offering not found"
            )

        # ---------------------------------
        # Teacher authorization
        # ---------------------------------
        if offering.get("teacher_id") != teacher_id:
            raise HTTPException(
                status_code=403,
                detail=(
                    "You are not authorized "
                    "to submit this assessment"
                )
            )

        # ---------------------------------
        # Get enrolled students
        # ---------------------------------
        enrollments = list(
            db.enrollments.find({
                "offering_id": offering["offering_id"]
            })
        )

        # ---------------------------------
        # Make sure every student has marks
        # ---------------------------------
        for enrollment in enrollments:
            student_id = enrollment["student_id"]

            mark = (
                MarksRepository
                .get_by_student_and_assessment(
                    student_id,
                    assessment_id
                )
            )

            if not mark:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Marks are missing "
                        f"for student {student_id}"
                    )
                )

        # ---------------------------------
        # Submit / LOCK
        # ---------------------------------
        db.assessments.update_one(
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

        return {
            "message": "Assessment submitted successfully",
            "assessment_id": assessment_id,
            "status": "submitted"
        }