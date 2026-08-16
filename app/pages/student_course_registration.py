from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.database.connection import db


@ui.page("/student/course-registration")
def student_course_registration():

    # -----------------------------
    # Authentication check
    # -----------------------------

    if not session.is_authenticated:
        ui.navigate.to("/login")
        return

    if session.role != "student":
        ui.navigate.to("/")
        return

    # -----------------------------
    # Application Layout
    # -----------------------------

    create_layout()

    # -----------------------------
    # Main Content
    # -----------------------------

    student_id = session.user_id

    # Retrieve student's department to filter dropdown
    student_data = db.students.find_one({"student_id": student_id})
    student_dept = student_data.get("department", "") if student_data else ""
    
    # Restrict department selection to the student's own department
    # If the student's department is "Computer Science" or "CS", allow both variations
    if student_dept in ["Computer Science", "CS"]:
        allowed_depts = ["Computer Science", "CS"]
    elif student_dept:
        allowed_depts = [student_dept]
    else:
        allowed_depts = []

    with ui.column().classes("w-full p-8 gap-8 bg-slate-50 min-h-screen"):

        # Page Heading
        with ui.column().classes("gap-1 mb-2"):
            with ui.row().classes("items-center gap-3"):
                ui.icon("add_task", size="sm").classes("text-3xl text-emerald-500 animate-pulse")
                ui.label("Course Registration").classes("text-3xl font-extrabold text-slate-800 tracking-tight")
            ui.label("Manage your registrations and enroll in specific course sections offering by your department.").classes(
                "text-slate-500 text-sm font-medium"
            )

        # Dynamic container for registered courses at the top
        registered_container = ui.column().classes("w-full gap-4")

        # Set default selected department to student's department if allowed
        initial_dept = None
        if allowed_depts:
            if student_dept in allowed_depts:
                initial_dept = student_dept
            else:
                initial_dept = allowed_depts[0]

        # Dropdowns Filter Section (placed directly above Available Offerings)
        filter_card = ui.card().classes("w-full p-6 bg-white shadow-md border border-slate-100 rounded-2xl")
        with filter_card:
            with ui.row().classes("items-center gap-2 mb-4"):
                ui.icon("filter_alt", size="xs").classes("text-emerald-500 text-xl")
                ui.label("Course Selector").classes("text-lg font-bold text-slate-800 tracking-tight")
            
            with ui.row().classes("w-full gap-5 wrap items-center"):
                dept_select = ui.select(
                    label="Select Department",
                    options=allowed_depts,
                    value=initial_dept
                ).classes("flex-1 min-w-[200px]").props("outlined dense placeholder='Choose your department'")
                
                course_select = ui.select(
                    label="Select Course",
                    options=[],
                    value=None
                ).classes("flex-1 min-w-[200px]").props("outlined dense placeholder='Choose a course'")

        # Container for displaying available sections
        available_container = ui.column().classes("w-full gap-4 mt-2")

        # Dynamic helper to load courses based on selected department
        def update_course_options():
            dept = dept_select.value
            if not dept:
                course_select.options = []
                course_select.value = None
                course_select.update()
                return
            
            try:
                # Support both CS and Computer Science variations in query
                if dept in ["Computer Science", "CS"]:
                    query_dept = {"$in": ["Computer Science", "CS"]}
                else:
                    query_dept = dept

                courses_list = list(db.courses.find({"department": query_dept}))
                formatted_options = sorted([f"{c['course_id']} - {c['course_name']}" for c in courses_list])
                course_select.options = formatted_options
                course_select.value = None
                course_select.update()
            except Exception as e:
                ui.notify(f"Error loading courses: {e}", type="negative")

        # -----------------------------
        # Main Data Loading Logic
        # -----------------------------
        def load_registration_data():
            registered_container.clear()
            available_container.clear()

            selected_dept = dept_select.value
            selected_course_str = course_select.value
            
            # Extract course ID from selected value string (e.g. "CS301 - Database Systems" -> "CS301")
            course_id_filter = None
            if selected_course_str:
                course_id_filter = selected_course_str.split(" - ")[0]

            try:
                # 1. Fetch currently registered course offerings
                current_enrollments = list(db.enrollments.find({"student_id": student_id}))
                registered_offering_ids = {e.get("offering_id") for e in current_enrollments}
                registered_course_ids = {e.get("course_id") for e in current_enrollments}

                # Save timings to check conflict issues in real-time
                registered_timings = {}

                # Render Registered Courses List at the Top
                with registered_container:
                    with ui.row().classes("items-center gap-2 mb-2"):
                        ui.icon("assignment_turned_in", size="xs").classes("text-emerald-500 text-xl")
                        ui.label("My Registered Courses").classes("text-xl font-extrabold text-slate-800 tracking-tight")
                    
                    if not current_enrollments:
                        with ui.column().classes("w-full items-center justify-center p-6 border border-slate-100 bg-white rounded-2xl shadow-sm"):
                            ui.label("You have not registered for any courses this semester.").classes("text-slate-400 font-medium italic text-sm")
                    else:
                        with ui.row().classes("w-full gap-5 wrap"):
                            for e in current_enrollments:
                                offering_id = e.get("offering_id")
                                offering = db.course_offerings.find_one({"offering_id": offering_id})
                                
                                course_name = "-"
                                credit_hours = 0
                                course_data = db.courses.find_one({"course_id": e.get("course_id")})
                                if course_data:
                                    course_name = course_data.get("course_name", "-")
                                    credit_hours = course_data.get("credit_hours", 0)

                                teacher_name = "-"
                                timing = "Not Scheduled"
                                room = "Not Assigned"
                                if offering:
                                    timing = offering.get("timing", "Not Scheduled")
                                    room = offering.get("room", "Not Assigned")
                                    registered_timings[offering_id] = timing
                                    
                                    teacher_data = db.teachers.find_one({"teacher_id": offering.get("teacher_id")})
                                    if teacher_data:
                                        teacher_name = teacher_data.get("name", "-")

                                # Card for registered course
                                with ui.card().classes(
                                    "p-5 border border-emerald-100 bg-emerald-50/40 w-72 rounded-2xl hover:shadow-md transition-shadow relative overflow-hidden"
                                ):
                                    with ui.column().classes("gap-1"):
                                        ui.label(f"{e.get('course_id')} - {course_name}").classes("font-extrabold text-emerald-900 tracking-tight")
                                        ui.label(f"Offering: {offering_id} (Sec {e.get('section')})").classes("text-[11px] font-bold text-emerald-600 uppercase tracking-wider")
                                        ui.separator().classes("my-2 bg-emerald-100/50")
                                        
                                        # Details
                                        with ui.column().classes("gap-0.5 text-xs text-slate-600 font-medium"):
                                            ui.label(f"Instructor: {teacher_name}")
                                            ui.label(f"Schedule: {timing}")
                                            ui.label(f"Room: {room}")
                                            ui.label(f"Credits: {credit_hours} Credits")
                                        
                                        # Status Chip
                                        status = e.get("status", "approved")
                                        if status == "pending_advisor":
                                            ui.label("Awaiting Advisor").classes(
                                                "text-[9px] font-extrabold uppercase tracking-wider text-orange-600 px-2 py-0.5 rounded-full bg-orange-50 border border-orange-200/50 mt-2 self-start"
                                            )
                                        else:
                                            ui.label("Approved & Active").classes(
                                                "text-[9px] font-extrabold uppercase tracking-wider text-green-600 px-2 py-0.5 rounded-full bg-green-50 border border-green-200/50 mt-2 self-start"
                                            )

                                        # Drop function
                                        def drop_course(o_id=offering_id):
                                            try:
                                                db.enrollments.delete_one({"student_id": student_id, "offering_id": o_id})
                                                ui.notify("Course dropped successfully", type="positive")
                                                load_registration_data()
                                            except Exception as ex:
                                                ui.notify(f"Error dropping course: {ex}", type="negative")

                                        ui.button(
                                            "Drop Course", 
                                            on_click=drop_course
                                        ).classes(
                                            "w-full mt-4 py-1 rounded-xl text-xs font-bold text-red-600 hover:bg-red-50 hover:text-red-700 transition-colors"
                                        ).props("flat")

            except Exception as e:
                ui.notify(f"Error loading registered courses: {e}", type="negative")
                return

            # 2. Render Available Offerings (ONLY shown when department and course are both selected!)
            with available_container:
                with ui.row().classes("items-center gap-2 mb-2"):
                    ui.icon("menu_book", size="xs").classes("text-emerald-500 text-xl")
                    ui.label("Available Offerings").classes("text-xl font-extrabold text-slate-800 tracking-tight")

                if not selected_dept or not course_id_filter:
                    with ui.column().classes("w-full items-center justify-center p-8 border border-slate-100 bg-white rounded-2xl shadow-sm gap-2"):
                        ui.icon("info", size="md").classes("text-slate-350")
                        ui.label("Please select department and course to view available sections.").classes("text-slate-400 font-semibold text-sm")
                    return

                # Render active course offerings for the selected course
                try:
                    all_offerings = list(db.course_offerings.find({
                        "course_id": course_id_filter,
                        "status": "active"
                    }))

                    if not all_offerings:
                        with ui.column().classes("w-full items-center justify-center p-8 border border-slate-200 border-dashed rounded-xl"):
                            ui.icon("find_in_page", size="md").classes("text-slate-350")
                            ui.label("No active sections/offerings found for this course.").classes("text-slate-400 font-bold")
                    else:
                        for offering in all_offerings:
                            offering_id = offering.get("offering_id")
                            course_id = offering.get("course_id")
                            
                            course_name = "-"
                            credit_hours = 0
                            course_data = db.courses.find_one({"course_id": course_id})
                            if course_data:
                                course_name = course_data.get("course_name", "-")
                                credit_hours = course_data.get("credit_hours", 0)

                            teacher_name = "-"
                            teacher_data = db.teachers.find_one({"teacher_id": offering.get("teacher_id")})
                            if teacher_data:
                                teacher_name = teacher_data.get("name", "-")

                            timing = offering.get("timing", "Not Scheduled")
                            room = offering.get("room", "Not Assigned")
                            section = offering.get("section", "")

                            # Determine status checks
                            already_enrolled = offering_id in registered_offering_ids
                            other_section_enrolled = (course_id in registered_course_ids) and (not already_enrolled)
                            
                            # Check timing conflict
                            has_conflict = False
                            conflicting_course = ""
                            if timing != "Not Scheduled" and not already_enrolled:
                                for reg_offering_id, reg_timing in registered_timings.items():
                                    if reg_timing != "Not Scheduled" and reg_timing == timing:
                                        has_conflict = True
                                        conflict_offering = db.course_offerings.find_one({"offering_id": reg_offering_id})
                                        conflicting_course = conflict_offering.get("course_id") if conflict_offering else reg_offering_id

                            # Offering Card
                            with ui.card().classes(
                                "w-full p-6 bg-white shadow-md border border-slate-100 hover:border-emerald-200/50 hover:shadow-lg rounded-2xl transition-all duration-300"
                            ):
                                with ui.row().classes("w-full items-center justify-between wrap gap-4"):
                                    with ui.row().classes("items-start gap-4"):
                                        ui.icon("class", size="md").classes("text-emerald-500 bg-emerald-50 p-2.5 rounded-2xl mt-1")
                                        with ui.column().classes("gap-1"):
                                            ui.label(f"{course_id} - {course_name}").classes("text-xl font-extrabold text-slate-800 tracking-tight")
                                            
                                            with ui.row().classes("gap-3 wrap text-xs font-semibold text-slate-400"):
                                                ui.label(f"Offering ID: {offering_id}")
                                                ui.label("•")
                                                ui.label(f"Instructor: {teacher_name}")
                                                ui.label("•")
                                                ui.label(f"Credits: {credit_hours} Credits")
                                                
                                            with ui.row().classes("gap-3 wrap text-xs font-bold mt-1"):
                                                ui.label(f"Schedule: {timing}").classes("text-emerald-600 bg-emerald-50 px-2.5 py-0.5 rounded-full")
                                                ui.label(f"Room: {room}").classes("text-slate-500 bg-slate-100 px-2.5 py-0.5 rounded-full")
                                                ui.label(f"Section {section}").classes("text-orange-600 bg-orange-50 px-2.5 py-0.5 rounded-full")

                                    # Action Button & Conflict Warning Column
                                    with ui.column().classes("items-end gap-1.5"):
                                        if already_enrolled:
                                            ui.button(
                                                "Registered", 
                                                icon="done"
                                            ).props("disabled").classes(
                                                "bg-green-50 text-green-700 py-1.5 px-4 font-bold text-xs rounded-xl"
                                            )
                                        elif other_section_enrolled:
                                            ui.button(
                                                "Other Section Enrolled", 
                                                icon="warning"
                                            ).props("disabled").classes(
                                                "bg-amber-50 text-amber-700 py-1.5 px-4 font-bold text-xs rounded-xl"
                                            )
                                        else:
                                            # Register function
                                            def register_course(off=offering):
                                                try:
                                                    enrollment = {
                                                        "student_id": student_id,
                                                        "course_id": off["course_id"],
                                                        "semester": off["semester"],
                                                        "section": off["section"],
                                                        "offering_id": off["offering_id"],
                                                        "status": "pending_advisor"
                                                    }
                                                    db.enrollments.insert_one(enrollment)
                                                    ui.notify(f"Successfully registered in {off['course_id']}", type="positive")
                                                    load_registration_data()
                                                except Exception as ex:
                                                    ui.notify(f"Registration failed: {ex}", type="negative")

                                            btn = ui.button(
                                                "Register", 
                                                icon="add", 
                                                on_click=register_course
                                            ).classes(
                                                "py-1.5 px-5 font-bold text-xs text-white bg-emerald-500 hover:bg-emerald-600 rounded-xl transition-all shadow-sm"
                                            )
                                            
                                            if has_conflict:
                                                btn.classes("bg-orange-500 hover:bg-orange-600")
                                                with ui.row().classes("items-center gap-1 mt-1 text-[10px] text-orange-600 font-extrabold uppercase tracking-wider"):
                                                    ui.icon("warning", size="xs")
                                                    ui.label(f"Schedule Conflict with {conflicting_course}")
                except Exception as e:
                    ui.notify(f"Error loading course offerings: {e}", type="negative")

        # Setup event bindings
        dept_select.on_value_change(lambda: (update_course_options(), load_registration_data()))
        course_select.on_value_change(lambda: load_registration_data())

        # Load initial values
        update_course_options()
        load_registration_data()
