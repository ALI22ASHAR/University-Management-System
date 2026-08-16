from nicegui import ui
from app.ui.session import session


def logout():
    session.logout()
    ui.notify(
        "Logged out successfully",
        type="positive"
    )
    ui.navigate.to("/")


def create_header():
    # Load Google Font Outfit and apply globally, plus core animations
    ui.add_head_html('<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">')
    ui.add_head_html('''
        <style>
            body {
                font-family: 'Outfit', sans-serif !important;
                background-color: #f8fafc;
            }
            .nicegui-content {
                padding: 0 !important;
            }
        </style>
    ''')

    with ui.header().classes(
        "items-center justify-between px-8 py-4 bg-slate-900 border-b border-slate-800 text-white shadow-lg backdrop-blur-md bg-opacity-95"
    ):
        with ui.row().classes("items-center gap-3"):
            ui.icon("school", size="sm").classes("text-3xl text-indigo-400 animate-pulse")
            ui.label("University Management System").classes("text-xl font-bold tracking-tight bg-gradient-to-r from-white via-slate-100 to-indigo-200 bg-clip-text text-transparent")

        with ui.row().classes("items-center gap-6"):
            with ui.row().classes("items-center gap-3"):
                ui.icon("account_circle", size="sm").classes("text-slate-400")
                ui.label(session.display_name or session.user_id or "").classes("text-sm font-semibold tracking-wide text-slate-200")
                
                role = session.role.upper() if session.role else ""
                if role == "TEACHER":
                    ui.label(role).classes("text-[10px] px-2.5 py-0.5 rounded-full font-extrabold bg-orange-500/20 text-orange-300 border border-orange-500/30 tracking-wider")
                elif role == "STUDENT":
                    ui.label(role).classes("text-[10px] px-2.5 py-0.5 rounded-full font-extrabold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 tracking-wider")
                elif role == "ADMIN":
                    ui.label(role).classes("text-[10px] px-2.5 py-0.5 rounded-full font-extrabold bg-indigo-500/20 text-indigo-300 border border-indigo-500/30 tracking-wider")
                else:
                    ui.label(role).classes("text-[10px] px-2.5 py-0.5 rounded-full font-extrabold bg-gray-500/20 text-gray-300 border border-gray-500/30 tracking-wider")

            ui.button(
                icon="logout",
                on_click=logout
            ).props(
                "flat round dense"
            ).classes("text-slate-400 hover:text-red-400 hover:bg-red-500/10 transition-all duration-200")


def navigate_to(path: str):
    ui.navigate.to(path)


def create_sidebar():
    if not session.is_authenticated:
        return

    # Check active page path
    try:
        active_path = ui.context.client.page.path
    except Exception:
        active_path = ""

    with ui.left_drawer(value=True).classes(
        "bg-slate-950 text-slate-300 border-r border-slate-900 p-6 shadow-2xl"
    ).props("width=260"):
        
        # Navigation builder helper
        def sidebar_item(label: str, icon: str, path: str, theme_color: str):
            is_active = (active_path == path)
            btn = ui.button(label, icon=icon, on_click=lambda: navigate_to(path)).props("flat")
            
            # Different styles for active and inactive elements
            if is_active:
                if theme_color == "orange":
                    btn.classes("w-full justify-start text-left text-sm py-2 px-4 rounded-xl font-bold bg-orange-500/10 text-orange-400 border-l-4 border-orange-500 transition-all duration-200")
                elif theme_color == "emerald":
                    btn.classes("w-full justify-start text-left text-sm py-2 px-4 rounded-xl font-bold bg-emerald-500/10 text-emerald-400 border-l-4 border-emerald-500 transition-all duration-200")
                else:
                    btn.classes("w-full justify-start text-left text-sm py-2 px-4 rounded-xl font-bold bg-indigo-500/10 text-indigo-400 border-l-4 border-indigo-500 transition-all duration-200")
            else:
                btn.classes("w-full justify-start text-left text-sm py-2.5 px-4 rounded-xl text-slate-400 hover:text-white hover:bg-slate-900/80 hover:-translate-x-0.5 transition-all duration-200")

        if session.role == "teacher":
            ui.label("TEACHER PORTAL").classes(
                "text-[10px] font-extrabold text-orange-500 tracking-wider mb-6 ml-4 opacity-75"
            )

            with ui.column().classes("w-full gap-2"):
                sidebar_item("Dashboard", "dashboard", "/teacher/dashboard", "orange")
                sidebar_item("My Courses", "school", "/teacher/courses", "orange")
                sidebar_item("Students", "groups", "/teacher/students", "orange")
                sidebar_item("Assessments", "assignment", "/teacher/assessments", "orange")
                sidebar_item("Results", "assessment", "/teacher/results", "orange")
                sidebar_item("My Advisees", "supervisor_account", "/teacher/advisees", "orange")
                sidebar_item("Mark Attendance", "fact_check", "/teacher/attendance", "orange")

        elif session.role == "student":
            ui.label("STUDENT PORTAL").classes(
                "text-[10px] font-extrabold text-emerald-500 tracking-wider mb-6 ml-4 opacity-75"
            )

            with ui.column().classes("w-full gap-2"):
                sidebar_item("Dashboard", "dashboard", "/student/dashboard", "emerald")
                sidebar_item("My Results", "assessment", "/student/results", "emerald")
                sidebar_item("Academic History", "history_edu", "/student/academic-history", "emerald")
                sidebar_item("Course Registration", "add_task", "/student/course-registration", "emerald")
                sidebar_item("Challans & Fees", "monetization_on", "/student/fees", "emerald")
                sidebar_item("Datesheet & Seating", "event", "/student/datesheet", "emerald")

        elif session.role == "admin":
            ui.label("ADMIN PORTAL").classes(
                "text-[10px] font-extrabold text-indigo-400 tracking-wider mb-6 ml-4 opacity-75"
            )

            with ui.column().classes("w-full gap-2"):
                sidebar_item("Dashboard", "dashboard", "/admin/dashboard", "indigo")
                sidebar_item("User Management", "people", "/admin/users", "indigo")
                sidebar_item("Course Catalog", "library_books", "/admin/courses", "indigo")
                sidebar_item("Course Offerings", "calendar_today", "/admin/offerings", "indigo")
                sidebar_item("Daily Attendance", "event_available", "/admin/attendance", "indigo")
                sidebar_item("Pending Approvals", "rule", "/admin/approvals", "indigo")
                sidebar_item("Exam Schedules", "event_note", "/admin/datesheet", "indigo")
                sidebar_item("Compliance Monitor", "warning", "/admin/compliance", "indigo")

        ui.separator().classes("my-6 bg-slate-900")

        # Profile button at the bottom of sidebar
        sidebar_item("Profile", "person", "/profile", "orange" if session.role == "teacher" else "emerald" if session.role == "student" else "indigo")


def create_layout():
    create_header()
    create_sidebar()