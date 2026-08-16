from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.database.connection import db
from app.grading.service import GradingService
from app.marks.repository import MarksRepository


@ui.page("/student/result/{offering_id}")
def student_result_detail(offering_id: str):

    # ---------------------------------
    # Authentication
    # ---------------------------------

    if not session.is_authenticated:
        ui.navigate.to("/login")
        return

    if session.role != "student":
        ui.navigate.to("/")
        return

    # ---------------------------------
    # Layout
    # ---------------------------------

    create_layout()

    # ---------------------------------
    # Main Content
    # ---------------------------------

    with ui.column().classes("w-full p-8 gap-6"):

        # Page Header
        with ui.row().classes("w-full items-center justify-between"):
            with ui.column().classes("gap-1"):
                ui.label("Result Details").classes("text-3xl font-bold")
                ui.label("Detailed breakdown of your assessment marks and grade.").classes("text-gray-500")
            ui.button(
                "Back to Results",
                icon="arrow_back",
                on_click=lambda: ui.navigate.to("/student/results")
            ).props("outline")

        # Load Offering and Course Info
        try:
            student_id = session.user_id
            
            # Check enrollment
            enrollment = db.enrollments.find_one({
                "student_id": student_id,
                "offering_id": offering_id
            })

            if not enrollment:
                with ui.card().classes("w-full p-6 items-center justify-center"):
                    ui.icon("error", color="negative", size="lg")
                    ui.label("You are not enrolled in this course or this offering does not exist.").classes("text-lg font-semibold text-gray-500 mt-2")
                return

            offering = db.course_offerings.find_one({"offering_id": offering_id})
            if not offering:
                ui.notify("Course offering not found", type="negative")
                return

            course = db.courses.find_one({"course_id": offering.get("course_id")})
            if not course:
                ui.notify("Course not found", type="negative")
                return

            # Display Course Information Card
            with ui.card().classes("w-full p-6"):
                with ui.row().classes("w-full justify-between items-start"):
                    with ui.column().classes("gap-1"):
                        ui.label(course.get("course_name", "Unknown Course")).classes("text-2xl font-bold")
                        ui.label(f"Course ID: {offering.get('course_id')}  •  Section: {offering.get('section')}").classes("text-gray-500")
                    with ui.column().classes("items-end gap-1"):
                        ui.label(f"Semester: {offering.get('semester')} {offering.get('academic_year')}").classes("font-semibold text-gray-700")
                        ui.label(f"Credit Hours: {course.get('credit_hours', 0)}").classes("text-sm text-gray-500")

            # Load Assessments
            assessments = list(db.assessments.find({"offering_id": offering_id}))
            
            with ui.card().classes("w-full p-6 mt-4"):
                ui.label("Assessment Results").classes("text-xl font-bold mb-4")

                if not assessments:
                    ui.label("No assessments have been created for this course.").classes("text-gray-500")
                else:
                    columns = [
                        {"name": "title", "label": "Assessment", "field": "title", "align": "left"},
                        {"name": "status", "label": "Status", "field": "status", "align": "center"},
                        {"name": "marks", "label": "Obtained Marks", "field": "marks", "align": "center"},
                        {"name": "total", "label": "Total Marks", "field": "total", "align": "center"}
                    ]

                    rows = []
                    total_obtained = 0.0
                    total_possible = 0.0
                    all_submitted = True

                    for assessment in assessments:
                        a_id = assessment["assessment_id"]
                        title = assessment.get("title", "Assessment")
                        tot = float(assessment.get("total_marks", 0.0))
                        status = assessment.get("status", "draft")

                        if status == "submitted":
                            mark_record = MarksRepository.get_by_student_and_assessment(student_id, a_id)
                            obtained_val = float(mark_record["obtained_marks"]) if mark_record else 0.0
                            obtained_str = f"{obtained_val:.1f}" if mark_record else "0.0"
                            status_str = "Released"
                            
                            total_obtained += obtained_val
                            total_possible += tot
                            
                            rows.append({
                                "title": title,
                                "status": status_str,
                                "marks": obtained_str,
                                "total": f"{tot:.1f}",
                                "is_submitted": True
                            })
                        else:
                            all_submitted = False
                            total_possible += tot
                            rows.append({
                                "title": title,
                                "status": "Pending Release",
                                "marks": "-",
                                "total": f"{tot:.1f}",
                                "is_submitted": False
                            })

                    ui.table(columns=columns, rows=rows, row_key="title").classes("w-full")

                    ui.separator().classes("my-6")

                    # Final Grade / GPA Summary
                    if all_submitted and len(assessments) > 0:
                        try:
                            # Use GradingService for finalized data
                            res = GradingService.calculate_course_result(student_id, offering_id)
                            
                            with ui.row().classes("w-full justify-between items-center px-4"):
                                with ui.column().classes("gap-1"):
                                    ui.label("Final Grade").classes("text-sm text-gray-500")
                                    ui.label(f"{res['grade']} ({res['grade_point']:.2f} GP)").classes("text-3xl font-bold text-primary")
                                
                                with ui.column().classes("gap-1 items-center"):
                                    ui.label("Total Score").classes("text-sm text-gray-500")
                                    ui.label(f"{res['total_obtained']:.1f} / {res['total_possible']:.1f}").classes("text-2xl font-bold")
                                
                                with ui.column().classes("gap-1 items-end"):
                                    ui.label("Percentage").classes("text-sm text-gray-500")
                                    ui.label(f"{res['percentage']:.2f}%").classes("text-2xl font-bold text-secondary")
                        except Exception as e:
                            ui.label("Unable to calculate final results.").classes("text-red-500")
                    else:
                        with ui.row().classes("w-full justify-between items-center px-4 bg-orange-50 p-4 rounded"):
                            with ui.row().classes("items-center gap-2"):
                                ui.icon("warning", color="orange")
                                ui.label("Course results are pending until all assessments are submitted and released by the teacher.").classes("text-orange-700 font-medium")

        except Exception as e:
            ui.notify(f"Unable to load result details: {e}", type="negative")
