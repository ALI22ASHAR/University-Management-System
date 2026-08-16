from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.offering.service import CourseOfferingService


@ui.page("/teacher/dashboard")
def teacher_dashboard():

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

    with ui.column().classes(
        "w-full p-8 gap-8 bg-slate-50 min-h-screen"
    ):

        # -----------------------------
        # Page Heading
        # -----------------------------

        with ui.column().classes("gap-1 mb-2"):
            # Greeting card layout
            with ui.row().classes("items-center gap-3"):
                ui.icon("waving_hand", size="sm").classes("text-3xl text-amber-500 animate-bounce")
                ui.label(
                    f"Welcome back, {session.display_name}"
                ).classes(
                    "text-3xl font-extrabold text-slate-800 tracking-tight"
                )

            ui.label(
                "Here's an overview of your academic courses, active students, and pending grading submissions."
            ).classes(
                "text-slate-500 text-sm font-medium"
            )

        # Render active announcements
        try:
            announcements = list(db.announcements.find({
                "role_target": {"$in": ["all", "teacher"]}
            }).sort("created_at", -1).limit(3))

            if announcements:
                with ui.card().classes("w-full p-5 bg-gradient-to-tr from-amber-50 to-orange-50 border border-orange-100 rounded-2xl mb-2 shadow-sm"):
                    with ui.row().classes("items-center gap-2 mb-2"):
                        ui.icon("campaign", size="sm").classes("text-orange-500 text-xl animate-bounce")
                        ui.label("Campus Broadcast Announcements").classes("text-lg font-bold text-orange-850 tracking-tight")
                    
                    with ui.column().classes("w-full gap-3 mt-1"):
                        for a in announcements:
                            with ui.column().classes("gap-0.5 border-b border-orange-200/50 pb-2 last:border-0 last:pb-0"):
                                ui.label(a.get("title", "")).classes("font-extrabold text-orange-950 text-sm")
                                ui.label(a.get("content", "")).classes("text-xs text-orange-900 leading-relaxed")
                                date_str = a.get("created_at").strftime("%Y-%m-%d %H:%M") if a.get("created_at") else ""
                                ui.label(f"Posted: {date_str}").classes("text-[10px] text-orange-700/80 font-bold")
        except Exception:
            pass

        # -----------------------------
        # Statistics Cards
        # -----------------------------

        with ui.row().classes(
            "w-full gap-5 wrap"
        ):

            def stat_card(label: str, value_ref, icon: str, accent_color: str):
                # Build helper for stat card with left highlight
                with ui.card().classes(
                    f"flex-1 min-w-[200px] p-6 border-l-4 border-{accent_color}-500 bg-white shadow-md hover:shadow-lg hover:-translate-y-1 transition-all duration-300 rounded-r-2xl relative overflow-hidden"
                ):
                    with ui.row().classes("w-full items-center justify-between"):
                        with ui.column().classes("gap-1"):
                            ui.label(label).classes("text-xs font-bold text-slate-400 tracking-wider uppercase")
                            val_lbl = ui.label("0").classes("text-3xl font-black text-slate-800")
                        ui.icon(icon, size="md").classes(f"text-3xl text-{accent_color}-500/80 bg-{accent_color}-50 p-2.5 rounded-2xl")
                return val_lbl

            courses_count = stat_card("My Courses", None, "school", "orange")
            students_count = stat_card("Active Students", None, "groups", "orange")
            assessments_count = stat_card("Assessments", None, "assignment", "orange")
            pending_count = stat_card("Pending Drafts", None, "pending_actions", "orange")

        # -----------------------------
        # Columns Layout
        # -----------------------------

        with ui.row().classes("w-full gap-8 items-start mt-2 wrap lg:flex-nowrap"):

            # Column 1: Assigned Courses (Compact List)
            with ui.card().classes("w-full lg:w-2/3 p-6 bg-white shadow-md border border-slate-100 rounded-2xl"):
                with ui.row().classes("items-center gap-2 mb-2"):
                    ui.icon("class", size="sm").classes("text-orange-500 text-xl")
                    ui.label("Assigned Courses").classes("text-xl font-extrabold text-slate-800 tracking-tight")
                ui.label("Quick access to your active course offerings and student performance lists").classes("text-xs text-slate-400 font-medium mb-4")
                ui.separator().classes("mb-6 bg-slate-100")
                courses_container = ui.column().classes("w-full gap-4")

            # Column 2: Quick Links
            with ui.card().classes("w-full lg:w-1/3 p-6 bg-white shadow-md border border-slate-100 rounded-2xl"):
                with ui.row().classes("items-center gap-2 mb-2"):
                    ui.icon("bolt", size="sm").classes("text-orange-500 text-xl")
                    ui.label("Quick Actions").classes("text-xl font-extrabold text-slate-800 tracking-tight")
                ui.label("Portal shortcuts to management modules").classes("text-xs text-slate-400 font-medium mb-4")
                ui.separator().classes("mb-6 bg-slate-100")

                with ui.column().classes("w-full gap-3.5"):
                    
                    def action_button(label: str, icon: str, target: str):
                        ui.button(
                            label,
                            icon=icon,
                            on_click=lambda: ui.navigate.to(target)
                        ).props("flat").classes(
                            "w-full justify-start text-left text-sm py-3 px-4 rounded-xl border border-slate-100 text-slate-600 hover:text-orange-600 hover:bg-orange-50/50 hover:border-orange-200/60 transition-all duration-200 font-semibold"
                        )

                    action_button("Manage Students", "groups", "/teacher/students")
                    action_button("Manage Assessments", "assignment", "/teacher/assessments")
                    action_button("View Grading Results", "assessment", "/teacher/results")
                    action_button("My Security & Profile", "manage_accounts", "/profile")

    # -----------------------------
    # Load Courses Directly
    # From Service Layer
    # -----------------------------

    try:

        courses = CourseOfferingService.get_teacher_offerings(
            session.user_id
        )

        # -----------------------------
        # Update Dashboard Statistics
        # -----------------------------
        from app.enrollment.service import EnrollmentService
        from app.assessment.service import AssessmentService

        unique_students = set()
        total_assessments = 0
        total_pending = 0

        for course in courses:
            offering_id = course.get("offering_id")
            if offering_id:
                # Students
                enrollments = EnrollmentService.get_students_by_offering(offering_id)
                for e in enrollments:
                    unique_students.add(e.get("student_id"))
                # Assessments
                assessments = AssessmentService.get_by_offering(offering_id)
                total_assessments += len(assessments)
                total_pending += sum(1 for a in assessments if a.get("status", "draft") == "draft")

        courses_count.set_text(str(len(courses)))
        students_count.set_text(str(len(unique_students)))
        assessments_count.set_text(str(total_assessments))
        pending_count.set_text(str(total_pending))

        # -----------------------------
        # No Courses
        # -----------------------------

        if not courses:

            with courses_container:
                with ui.column().classes("w-full items-center justify-center p-8 border-2 border-dashed border-slate-200 rounded-xl gap-2"):
                    ui.icon("layers_clear", size="md").classes("text-slate-350")
                    ui.label("No course offerings found.").classes("text-slate-400 font-bold")

        # -----------------------------
        # Courses Found
        # -----------------------------

        else:

            for course in courses:

                with courses_container:

                    with ui.card().classes(
                        "w-full p-5 border border-slate-100 hover:shadow-md hover:border-orange-200/50 rounded-xl transition-all duration-200"
                    ):
                        with ui.row().classes("w-full items-center justify-between wrap gap-4"):
                            with ui.column().classes("gap-1"):
                                ui.label(
                                    f'{course.get("course_id", "")} - {course.get("course_name", "")}'
                                ).classes("font-extrabold text-slate-800 text-md tracking-tight")
                                
                                with ui.row().classes("items-center gap-2"):
                                    ui.label(
                                        f'{course.get("semester", "")} {course.get("academic_year", "")}'
                                    ).classes("text-xs font-semibold text-slate-400")
                                    ui.label("•").classes("text-slate-300 text-xs")
                                    ui.label(
                                        f'Section {course.get("section", "")}'
                                    ).classes("text-xs font-extrabold text-orange-500 bg-orange-50 px-2.5 py-0.5 rounded-full")

                            ui.button(
                                "Open Details",
                                icon="arrow_forward",
                                on_click=lambda c=course: open_course(c)
                            ).classes(
                                "py-1.5 px-4 font-bold text-xs text-orange-600 bg-orange-50 hover:bg-orange-100 rounded-lg transition-colors border border-orange-200/20"
                            ).props("flat")

    # -----------------------------
    # Connection / Runtime Error
    # -----------------------------

    except Exception as e:

        ui.notify(
            f"Error loading courses: {e}",
            type="negative"
        )


# =========================================================
# Open Course
# =========================================================

def open_course(course):

    offering_id = course.get(
        "offering_id"
    )

    if not offering_id:

        ui.notify(
            "Course offering ID is missing.",
            type="negative"
        )

        return

    ui.navigate.to(
        f"/teacher/course/{offering_id}"
    )