from fastapi import HTTPException

from app.database.connection import db

from app.enrollment.repository import EnrollmentRepository


class EnrollmentService:

    @staticmethod
    def enroll_student(data):

        student = db.students.find_one({
            "student_id": data.student_id
        })

        if not student:

            raise HTTPException(
                status_code=404,
                detail="Student not found"
            )

        course_id = data.course_id
        semester = data.semester
        section = data.section

        if data.offering_id:
            offering = db.course_offerings.find_one({
                "offering_id": data.offering_id
            })
            if not offering:
                raise HTTPException(
                    status_code=404,
                    detail="Course offering not found"
                )
            course_id = offering.get("course_id")
            semester = offering.get("semester")
            section = offering.get("section")
        else:
            if not course_id or semester is None or not section:
                raise HTTPException(
                    status_code=400,
                    detail="Either offering_id must be provided, or course_id, semester, and section must all be provided"
                )

        course = db.courses.find_one({
            "course_id": course_id
        })

        if not course:

            raise HTTPException(
                status_code=404,
                detail="Course not found"
            )


        existing = db.enrollments.find_one({
            "student_id": data.student_id,
            "course_id": course_id,
            "semester": semester
        })

        if existing:

            raise HTTPException(
                status_code=409,
                detail="Student already enrolled"
            )


        enrollment = {
            "student_id": data.student_id,
            "course_id": course_id,
            "semester": semester,
            "section": section
        }

        if data.offering_id:
            enrollment["offering_id"] = data.offering_id

        EnrollmentRepository.create(
            enrollment
        )


        return {
            "message": "Student enrolled successfully"
        }

    @staticmethod
    def get_students_by_offering(offering_id: str):
        return list(
            db.enrollments.find(
                {
                    "offering_id": offering_id
                },
                {
                    "_id": 0
                }
            )
        )