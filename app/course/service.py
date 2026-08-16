from fastapi import HTTPException

from app.course.model import Course
from app.course.repository import CourseRepository


class CourseService:

    @staticmethod
    def create_course(data):

        existing = CourseRepository.get_by_id(
            data.course_id
        )

        if existing:

            raise HTTPException(
                status_code=409,
                detail="Course already exists"
            )


        course = Course(
            course_id=data.course_id,
            course_name=data.course_name,
            credit_hours=data.credit_hours,
            department=data.department
        )


        CourseRepository.create(course)


        return {
            "message": "Course created successfully",
            "course_id": course.course_id
        }


    @staticmethod
    def get_courses():

        return CourseRepository.get_all()


    @staticmethod
    def get_course(course_id):

        course = CourseRepository.get_by_id(
            course_id
        )

        if not course:

            raise HTTPException(
                status_code=404,
                detail="Course not found"
            )

        course.pop("_id", None)

        return course