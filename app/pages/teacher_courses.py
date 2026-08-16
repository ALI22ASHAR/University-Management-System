from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.offering.service import CourseOfferingService


@ui.page("/teacher/courses")
def teacher_courses():

    # -----------------------------
    # Authentication check
    # -----------------------------

    if not session.is_authenticated:
        ui.navigate.to("/login")
        return

    if session.role != "teacher":
        ui.navigate.to("/")
        return

    # -----------------------------
    # Application Layout
    # -----------------------------

    create_layout()

    # -----------------------------
    # Main Content
    # -----------------------------

    with ui.column().classes("w-full p-8 gap-6"):

        # Page Heading
        with ui.column().classes("gap-1"):
            ui.label("My Courses").classes("text-3xl font-bold")
            ui.label("Manage and open details for your assigned course offerings.").classes("text-gray-500")

        # Courses Container
        courses_container = ui.column().classes("w-full gap-4 mt-2")

        # Load Courses
        try:
            courses = CourseOfferingService.get_teacher_offerings(session.user_id)

            if not courses:
                with courses_container:
                    with ui.card().classes("w-full p-8 items-center justify-center"):
                        ui.icon("school", size="lg").classes("text-gray-300")
                        ui.label("No course offerings found.").classes("text-lg font-semibold text-gray-500 mt-2")
            else:
                for course in courses:
                    with courses_container:
                        with ui.card().classes("w-full p-6 hover:shadow-md transition-shadow"):
                            with ui.row().classes("w-full items-center justify-between"):
                                
                                # Course Information
                                with ui.row().classes("items-center gap-4"):
                                    ui.icon("school", size="lg").classes("text-primary")
                                    with ui.column().classes("gap-1"):
                                        ui.label(
                                            course.get("course_id", "Unknown Course")
                                        ).classes("text-xl font-bold")
                                        
                                        ui.label(
                                            course.get("course_name", "Course")
                                        ).classes("text-md text-gray-500")
                                        
                                        ui.label(
                                            f"{course.get('semester', '')} {course.get('academic_year', '')}  •  Section {course.get('section', '')}"
                                        ).classes("text-sm text-gray-400")

                                # Open Course Button
                                ui.button(
                                    "Open Course",
                                    icon="arrow_forward",
                                    on_click=lambda c=course: ui.navigate.to(
                                        f"/teacher/course/{c.get('offering_id')}"
                                    )
                                ).props("color=primary")

        except Exception as e:
            ui.notify(f"Error loading courses: {e}", type="negative")
