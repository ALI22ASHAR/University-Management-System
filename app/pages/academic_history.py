from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.grading.service import GradingService


@ui.page("/student/academic-history")
def academic_history():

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
                ui.label("Academic History").classes("text-3xl font-bold")
                ui.label("Review your semester-wise academic performance and cumulative progress.").classes("text-gray-500")

        try:
            student_id = session.user_id

            # Get CGPA Info
            cgpa_info = GradingService.calculate_cgpa(student_id)
            cgpa_val = cgpa_info["cgpa"]
            total_credits = cgpa_info["total_credit_hours"]
            semesters_completed = cgpa_info["semesters_completed"]

            # Display CGPA Summary Card
            with ui.card().classes("w-full p-6 bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-100"):
                with ui.row().classes("w-full justify-between items-center"):
                    with ui.row().classes("items-center gap-4"):
                        ui.icon("school", size="lg").classes("text-primary")
                        with ui.column().classes("gap-1"):
                            ui.label("Cumulative GPA (CGPA)").classes("text-sm text-gray-500 font-medium")
                            ui.label(f"{cgpa_val:.2f}").classes("text-4xl font-extrabold text-primary")
                    
                    with ui.row().classes("gap-8"):
                        with ui.column().classes("items-center"):
                            ui.label("Total Credit Hours").classes("text-xs text-gray-400")
                            ui.label(str(int(total_credits))).classes("text-2xl font-bold text-gray-700")
                        with ui.column().classes("items-center"):
                            ui.label("Completed Semesters").classes("text-xs text-gray-400")
                            ui.label(str(semesters_completed)).classes("text-2xl font-bold text-gray-700")

            # Get Semester-wise History
            history = GradingService.get_academic_history(student_id)

            # Display History Card
            with ui.card().classes("w-full p-6 mt-4"):
                ui.label("Semester Performance").classes("text-xl font-bold mb-4")

                if not history:
                    with ui.column().classes("w-full items-center justify-center p-6 gap-2"):
                        ui.icon("history_edu", size="lg").classes("text-gray-300")
                        ui.label("No completed semesters found in your history.").classes("text-gray-500")
                        ui.label("Your academic history will populate here after course grades are finalized.").classes("text-sm text-gray-400 text-center")
                else:
                    columns = [
                        {"name": "semester", "label": "Semester", "field": "semester", "align": "left"},
                        {"name": "academic_year", "label": "Academic Year", "field": "academic_year", "align": "center"},
                        {"name": "credits", "label": "Credits Completed", "field": "credits", "align": "center"},
                        {"name": "gpa", "label": "Semester GPA", "field": "gpa", "align": "center"}
                    ]

                    rows = []
                    for item in history:
                        rows.append({
                            "semester": item["semester"],
                            "academic_year": item["academic_year"],
                            "credits": f"{item['credits']:.1f}",
                            "gpa": f"{item['gpa']:.2f}"
                        })

                    ui.table(columns=columns, rows=rows, row_key="semester").classes("w-full")

        except Exception as e:
            ui.notify(f"Unable to load academic history: {e}", type="negative")
