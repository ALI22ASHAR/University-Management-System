from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.database.connection import db
from app.offering.service import CourseOfferingService
from app.enrollment.service import EnrollmentService


@ui.page("/teacher/students")
def teacher_students():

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
            ui.label("Enrolled Students").classes("text-3xl font-bold")
            ui.label("List of all students enrolled in your course offerings.").classes("text-gray-500")

        # Load Students
        try:
            courses = CourseOfferingService.get_teacher_offerings(session.user_id)
            
            rows = []
            seen_combinations = set()

            for course in courses:
                offering_id = course.get("offering_id")
                if not offering_id:
                    continue
                
                enrollments = EnrollmentService.get_students_by_offering(offering_id)
                course_label = f"{course.get('course_id')} - {course.get('course_name')} ({course.get('semester')} {course.get('academic_year')} • Sec {course.get('section')})"

                for enrollment in enrollments:
                    student_id = enrollment.get("student_id")
                    
                    # Prevent duplicate rows for the exact same offering/student if database duplicates exist
                    combo = (student_id, offering_id)
                    if combo in seen_combinations:
                        continue
                    seen_combinations.add(combo)

                    student_data = db.students.find_one({"student_id": student_id})
                    
                    rows.append({
                        "student_id": student_id,
                        "name": student_data.get("name", "Unknown") if student_data else "Unknown",
                        "email": student_data.get("email", "-") if student_data else "-",
                        "department": student_data.get("department", "-") if student_data else "-",
                        "course": course_label,
                        "offering_id": offering_id
                    })

            if not rows:
                with ui.card().classes("w-full p-8 items-center justify-center"):
                    ui.icon("people", size="lg").classes("text-gray-300")
                    ui.label("No students enrolled in your courses yet.").classes("text-lg font-semibold text-gray-500 mt-2")
            else:
                columns = [
                    {"name": "student_id", "label": "Student ID", "field": "student_id", "align": "left", "sortable": True},
                    {"name": "name", "label": "Name", "field": "name", "align": "left", "sortable": True},
                    {"name": "email", "label": "Email", "field": "email", "align": "left"},
                    {"name": "department", "label": "Department", "field": "department", "align": "center"},
                    {"name": "course", "label": "Enrolled Course Offering", "field": "course", "align": "left", "sortable": True},
                    {"name": "action", "label": "Course Page", "field": "action", "align": "center"}
                ]

                with ui.table(columns=columns, rows=rows, row_key="student_id").classes("w-full") as table:
                    table.add_slot("body-cell-action", """
                        <q-td :props="props">
                            <q-btn flat round color="primary" icon="arrow_forward" @click="() => $parent.$emit('go_course', props.row.offering_id)" />
                        </q-td>
                    """)
                
                table.on("go_course", lambda e: ui.navigate.to(f"/teacher/course/{e.args}"))

        except Exception as e:
            ui.notify(f"Error loading students: {e}", type="negative")
