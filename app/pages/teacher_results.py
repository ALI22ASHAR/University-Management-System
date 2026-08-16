from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.offering.service import CourseOfferingService
from app.enrollment.service import EnrollmentService
from app.assessment.service import AssessmentService


@ui.page("/teacher/results")
def teacher_results():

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
            ui.label("Course Results Overview").classes("text-3xl font-bold")
            ui.label("Overall grading status and results summary for each of your course offerings.").classes("text-gray-500")

        # Load Results
        try:
            courses = CourseOfferingService.get_teacher_offerings(session.user_id)
            
            rows = []
            for course in courses:
                offering_id = course.get("offering_id")
                if not offering_id:
                    continue
                
                enrollments = EnrollmentService.get_students_by_offering(offering_id)
                assessments = AssessmentService.get_by_offering(offering_id)
                
                num_students = len(enrollments)
                num_assessments = len(assessments)
                num_completed = sum(1 for a in assessments if a.get("status") == "submitted")

                status_label = "Completed" if (num_assessments > 0 and num_completed == num_assessments) else "In Progress"
                if num_assessments == 0:
                    status_label = "No Assessments"

                rows.append({
                    "offering_id": offering_id,
                    "course_id": course.get("course_id", ""),
                    "course_name": course.get("course_name", ""),
                    "semester": f"{course.get('semester')} {course.get('academic_year')}",
                    "section": course.get("section", ""),
                    "students": num_students,
                    "assessments": f"{num_completed} / {num_assessments}",
                    "status": status_label
                })

            if not rows:
                with ui.card().classes("w-full p-8 items-center justify-center"):
                    ui.icon("bar_chart", size="lg").classes("text-gray-300")
                    ui.label("No course offerings found.").classes("text-lg font-semibold text-gray-500 mt-2")
            else:
                columns = [
                    {"name": "course_id", "label": "Course ID", "field": "course_id", "align": "left", "sortable": True},
                    {"name": "course_name", "label": "Course Name", "field": "course_name", "align": "left", "sortable": True},
                    {"name": "semester", "label": "Semester", "field": "semester", "align": "center", "sortable": True},
                    {"name": "section", "label": "Section", "field": "section", "align": "center"},
                    {"name": "students", "label": "Enrolled Students", "field": "students", "align": "center"},
                    {"name": "assessments", "label": "Graded / Total", "field": "assessments", "align": "center"},
                    {"name": "status", "label": "Status", "field": "status", "align": "center", "sortable": True},
                    {"name": "action", "label": "View Details", "field": "action", "align": "center"}
                ]

                with ui.table(columns=columns, rows=rows, row_key="offering_id").classes("w-full") as table:
                    table.add_slot("body-cell-action", """
                        <q-td :props="props">
                            <q-btn flat round color="primary" icon="arrow_forward" @click="() => $parent.$emit('go_course', props.row.offering_id)" />
                        </q-td>
                    """)
                
                table.on("go_course", lambda e: ui.navigate.to(f"/teacher/course/{e.args}"))

        except Exception as e:
            ui.notify(f"Error loading course results: {e}", type="negative")
