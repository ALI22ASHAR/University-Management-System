from fastapi import HTTPException

from app.database.connection import db

from app.offering.repository import (
    CourseOfferingRepository
)


class CourseOfferingService:

    # -----------------------------------
    # Create Course Offering
    # -----------------------------------

    @staticmethod
    def create_offering(data):

        existing = (
            CourseOfferingRepository
            .get_by_id(data.offering_id)
        )

        if existing:

            raise HTTPException(
                status_code=409,
                detail="Course offering already exists"
            )

        teacher = db.teachers.find_one({
            "teacher_id": data.teacher_id
        })

        if not teacher:

            raise HTTPException(
                status_code=404,
                detail="Teacher not found"
            )

        course = db.courses.find_one({
            "course_id": data.course_id
        })

        if not course:

            raise HTTPException(
                status_code=404,
                detail="Course not found"
            )

        offering = {
            "offering_id": data.offering_id,
            "course_id": data.course_id,
            "teacher_id": data.teacher_id,
            "academic_year": data.academic_year,
            "semester": data.semester,
            "section": data.section,
            "status": "active"
        }

        CourseOfferingRepository.create(
            offering
        )

        return offering

    # -----------------------------------
    # Get Teacher's Course Offerings
    # -----------------------------------

    @staticmethod
    def get_teacher_offerings(
        teacher_id
    ):

        offerings = (
            CourseOfferingRepository
            .get_by_teacher(teacher_id)
        )

        for offering in offerings:

            course = db.courses.find_one({
                "course_id": offering["course_id"]
            })

            if course:

                offering["course_name"] = course.get(
                    "course_name",
                    ""
                )

        return offerings

    # -----------------------------------
    # Get Single Course Offering
    # -----------------------------------

    @staticmethod
    def get_offering(
        offering_id: str
    ):

        offering = db.course_offerings.find_one(
            {
                "offering_id": offering_id
            },
            {
                "_id": 0
            }
        )

        if not offering:
            return None

        # -----------------------------------
        # Add Course Information
        # -----------------------------------

        course = db.courses.find_one(
            {
                "course_id": offering.get(
                    "course_id"
                )
            },
            {
                "_id": 0
            }
        )

        if course:

            offering["course_name"] = course.get(
                "course_name",
                ""
            )

        return offering