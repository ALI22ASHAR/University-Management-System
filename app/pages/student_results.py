from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.database.connection import db
from app.grading.service import GradingService


@ui.page("/student/results")
def student_results():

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
                ui.label("My Results").classes("text-3xl font-bold")
                ui.label("View your course grades and semester GPAs.").classes("text-gray-500")

        # Load Results
        try:
            student_id = session.user_id
            
            # Find all approved enrollments
            enrollments = list(db.enrollments.find({
                "student_id": student_id,
                "status": {"$ne": "pending_advisor"}
            }))

            if not enrollments:
                with ui.card().classes("w-full p-8 items-center justify-center"):
                    ui.icon("info", size="lg").classes("text-gray-400")
                    ui.label("No enrollments found.").classes("text-lg font-semibold text-gray-500 mt-2")
                return

            # Group enrollments by (semester, academic_year)
            # Find offerings to get correct semester/academic_year grouping
            grouped_offerings = {}
            for enrollment in enrollments:
                offering_id = enrollment.get("offering_id")
                if not offering_id:
                    continue

                offering = db.course_offerings.find_one({"offering_id": offering_id})
                if not offering:
                    continue

                sem = offering.get("semester", "Unknown")
                year = offering.get("academic_year", "Unknown")
                key = (sem, year)

                if key not in grouped_offerings:
                    grouped_offerings[key] = []
                grouped_offerings[key].append(offering_id)

            if not grouped_offerings:
                with ui.card().classes("w-full p-8 items-center justify-center"):
                    ui.icon("info", size="lg").classes("text-gray-400")
                    ui.label("No active course offerings found.").classes("text-lg font-semibold text-gray-500 mt-2")
                return

            # Sort semesters chronologically
            SEM_ORDER = {"Spring": 1, "Summer": 2, "Fall": 3}
            sorted_semesters = sorted(
                grouped_offerings.keys(),
                key=lambda x: (int(x[1]) if str(x[1]).isdigit() else 0, SEM_ORDER.get(x[0], 0)),
                reverse=True # show latest semester first
            )

            for sem, year in sorted_semesters:
                offering_ids = grouped_offerings[(sem, year)]
                
                with ui.card().classes("w-full p-6 mb-4"):
                    ui.label(f"{sem} {year}").classes("text-2xl font-bold mb-4 text-primary")

                    # Course Results Table
                    columns = [
                        {"name": "course_name", "label": "Course", "field": "course_name", "align": "left"},
                        {"name": "credits", "label": "Credits", "field": "credits", "align": "center"},
                        {"name": "percentage", "label": "%", "field": "percentage", "align": "center"},
                        {"name": "grade", "label": "Grade", "field": "grade", "align": "center"},
                        {"name": "gp", "label": "GP", "field": "gp", "align": "center"},
                        {"name": "action", "label": "Details", "field": "action", "align": "center"}
                    ]

                    rows = []
                    for offering_id in offering_ids:
                        offering = db.course_offerings.find_one({"offering_id": offering_id})
                        course = db.courses.find_one({"course_id": offering.get("course_id")}) if offering else None
                        course_name = course.get("course_name", offering.get("course_id", "")) if course else offering.get("course_id", "")
                        credit_hours = course.get("credit_hours", "-") if course else "-"

                        try:
                            # Try to calculate finalized result
                            result = GradingService.calculate_course_result(student_id, offering_id)
                            rows.append({
                                "course_name": course_name,
                                "credits": result["credit_hours"],
                                "percentage": f"{result['percentage']}%",
                                "grade": result["grade"],
                                "gp": f"{result['grade_point']:.2f}",
                                "offering_id": offering_id,
                                "status": "final"
                            })
                        except Exception:
                            # Still in progress
                            rows.append({
                                "course_name": f"{course_name} (Pending Grading)",
                                "credits": credit_hours,
                                "percentage": "-",
                                "grade": "-",
                                "gp": "-",
                                "offering_id": offering_id,
                                "status": "pending"
                            })

                    # Table view
                    with ui.table(columns=columns, rows=rows, row_key="course_name").classes("w-full") as table:
                        table.add_slot("body-cell-action", """
                            <q-td :props="props">
                                <q-btn flat round color="primary" icon="visibility" @click="() => $parent.$emit('view_detail', props.row.offering_id)" />
                            </q-td>
                        """)
                    
                    # Setup event listener for detailed view click
                    table.on("view_detail", lambda e: ui.navigate.to(f"/student/result/{e.args}"))

                    # Calculate and display Semester GPA
                    try:
                        gpa_info = GradingService.calculate_semester_gpa(student_id, sem, year)
                        semester_gpa = f"{gpa_info['semester_gpa']:.2f}"
                        completed_credits = gpa_info["total_credit_hours"]
                    except Exception:
                        semester_gpa = "N/A"
                        completed_credits = 0

                    ui.separator().classes("my-4")
                    with ui.row().classes("w-full justify-between items-center px-2"):
                        ui.label(f"Completed Credits: {completed_credits}").classes("text-gray-500 font-medium")
                        ui.label(f"Semester GPA: {semester_gpa}").classes("text-lg font-bold text-secondary")

        except Exception as e:
            ui.notify(f"Unable to load results: {e}", type="negative")
