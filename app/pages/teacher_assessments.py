from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.offering.service import CourseOfferingService
from app.assessment.service import AssessmentService


@ui.page("/teacher/assessments")
def teacher_assessments():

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
            ui.label("Course Assessments").classes("text-3xl font-bold")
            ui.label("Manage and view all assessments across your course offerings.").classes("text-gray-500")

        # Load Assessments
        try:
            courses = CourseOfferingService.get_teacher_offerings(session.user_id)
            
            rows = []
            for course in courses:
                offering_id = course.get("offering_id")
                if not offering_id:
                    continue
                
                assessments = AssessmentService.get_by_offering(offering_id)
                course_label = f"{course.get('course_id')} - {course.get('course_name')} ({course.get('semester')} {course.get('academic_year')} • Sec {course.get('section')})"

                for assessment in assessments:
                    rows.append({
                        "assessment_id": assessment["assessment_id"],
                        "title": assessment.get("title", ""),
                        "type": assessment.get("assessment_type", "").title(),
                        "total_marks": assessment.get("total_marks", 0),
                        "status": "Submitted" if assessment.get("status") == "submitted" else "Draft",
                        "course": course_label,
                        "date": str(assessment.get("assessment_date", ""))
                    })

            if not rows:
                with ui.card().classes("w-full p-8 items-center justify-center"):
                    ui.icon("assignment", size="lg").classes("text-gray-300")
                    ui.label("No assessments created yet.").classes("text-lg font-semibold text-gray-500 mt-2")
            else:
                columns = [
                    {"name": "title", "label": "Assessment Title", "field": "title", "align": "left", "sortable": True},
                    {"name": "course", "label": "Course Offering", "field": "course", "align": "left", "sortable": True},
                    {"name": "type", "label": "Type", "field": "type", "align": "center"},
                    {"name": "total_marks", "label": "Total Marks", "field": "total_marks", "align": "center"},
                    {"name": "date", "label": "Date", "field": "date", "align": "center"},
                    {"name": "status", "label": "Status", "field": "status", "align": "center", "sortable": True},
                    {"name": "action", "label": "Marks Sheet", "field": "action", "align": "center"}
                ]

                with ui.table(columns=columns, rows=rows, row_key="assessment_id").classes("w-full") as table:
                    table.add_slot("body-cell-action", """
                        <q-td :props="props">
                            <q-btn v-if="props.row.status === 'Submitted'" flat color="primary" label="View Marks" icon="visibility" @click="() => $parent.$emit('go_marks', props.row.assessment_id)" />
                            <q-btn v-else flat color="warning" label="Enter Marks" icon="edit" @click="() => $parent.$emit('go_marks', props.row.assessment_id)" />
                        </q-td>
                    """)
                
                table.on("go_marks", lambda e: ui.navigate.to(f"/teacher/mark-sheet/{e.args}"))

        except Exception as e:
            ui.notify(f"Error loading assessments: {e}", type="negative")
