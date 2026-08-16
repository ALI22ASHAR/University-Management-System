from fastapi import FastAPI
from nicegui import ui

from app.config.settings import settings
from app.database.connection import client

from app.auth.routes import router as auth_router
from app.teacher.routes import router as teacher_router
from app.student.routes import router as student_router
from app.course.routes import router as course_router
from app.enrollment.routes import router as enrollment_router
from app.offering.routes import router as offering_router
from app.assessment.routes import (
    router as assessment_router
)
import app.pages.home
import app.pages.login
import app.pages.teacher_dashboard
import app.pages.student_dashboard
import app.pages.teacher_course
from app.grading.routes import router as grading_router
from app.marks.routes import router as marks_router
from app.assessment.routes import (
    router as assessment_router
)
import app.pages.teacher_mark_sheet
import app.pages.student_results
import app.pages.student_result_detail
import app.pages.academic_history
import app.pages.teacher_students
import app.pages.teacher_assessments
import app.pages.teacher_results
import app.pages.teacher_courses
import app.pages.profile
import app.pages.admin_dashboard
import app.pages.admin_users
import app.pages.admin_courses
import app.pages.admin_offerings
import app.pages.admin_approvals
import app.pages.student_course_registration
import app.pages.teacher_advisees
import app.pages.teacher_attendance
import app.pages.admin_compliance
import app.pages.student_fees
import app.pages.admin_datesheet
import app.pages.student_datesheet
import app.pages.admin_attendance

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version
)


app.include_router(auth_router)
app.include_router(teacher_router)
app.include_router(student_router)
app.include_router(course_router)
app.include_router(grading_router)
app.include_router(enrollment_router)
app.include_router(offering_router)
app.include_router(assessment_router)
app.include_router(marks_router)



try:

    client.admin.command("ping")

    print("MongoDB Connected Successfully")

except Exception as e:

    print("MongoDB Connection Failed")
    print(e)


ui.run_with(
    app,
    title=settings.app_name
)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)