from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.offering.service import CourseOfferingService
from app.enrollment.service import EnrollmentService
from app.assessment.service import AssessmentService


@ui.page("/teacher/course/{offering_id}")
def teacher_course(offering_id: str):

    # -----------------------------------
    # Authentication
    # -----------------------------------

    if not session.is_authenticated:
        ui.navigate.to("/login")
        return

    if session.role != "teacher":
        ui.navigate.to("/")
        return

    # -----------------------------------
    # Layout
    # -----------------------------------

    create_layout()

    # -----------------------------------
    # Main Content
    # -----------------------------------

    with ui.column().classes(
        "w-full p-8 gap-6"
    ):

        # -----------------------------------
        # Page Header
        # -----------------------------------

        with ui.row().classes(
            "w-full items-center justify-between"
        ):

            with ui.column().classes("gap-1"):

                ui.label(
                    "Course Details"
                ).classes(
                    "text-3xl font-bold"
                )

                ui.label(
                    f"Offering ID: {offering_id}"
                ).classes(
                    "text-gray-500"
                )

            ui.button(
                "Back to Courses",
                icon="arrow_back",
                on_click=lambda: ui.navigate.to(
                    "/teacher/courses"
                )
            ).props(
                "outline"
            )

        # -----------------------------------
        # Containers
        # -----------------------------------

        course_container = ui.column().classes(
            "w-full"
        )

    # -----------------------------------
    # Load Course Offering
    # -----------------------------------

    try:

        offering = CourseOfferingService.get_offering(
            offering_id
        )

        if not offering:

            with course_container:

                with ui.card().classes(
                    "w-full p-8 items-center"
                ):

                    ui.icon(
                        "error_outline"
                    ).classes(
                        "text-5xl"
                    )

                    ui.label(
                        "Course offering not found"
                    ).classes(
                        "text-xl font-semibold"
                    )

                    ui.button(
                        "Back to Courses",
                        on_click=lambda: ui.navigate.to(
                            "/teacher/courses"
                        )
                    )

            return

        # -----------------------------------
        # Security Check
        # -----------------------------------
        # Make sure the teacher only opens
        # their own course offering.

        if offering.get(
            "teacher_id"
        ) != session.user_id:

            with course_container:

                ui.label(
                    "You are not authorized to access this course."
                ).classes(
                    "text-red-500 text-lg"
                )

            return

        # -----------------------------------
        # Course Information
        # -----------------------------------

        with course_container:

            with ui.card().classes(
                "w-full p-6"
            ):

                with ui.row().classes(
                    "w-full items-center gap-5"
                ):

                    ui.icon(
                        "school"
                    ).classes(
                        "text-5xl"
                    )

                    with ui.column().classes(
                        "gap-1"
                    ):

                        ui.label(
                            offering.get(
                                "course_id",
                                "Unknown Course"
                            )
                        ).classes(
                            "text-2xl font-bold"
                        )

                        ui.label(
                            offering.get(
                                "course_name",
                                "Course"
                            )
                        ).classes(
                            "text-lg text-gray-500"
                        )

            # -----------------------------------
            # Course Metadata
            # -----------------------------------

            with ui.row().classes(
                "w-full gap-4 mt-4"
            ):

                # Academic Year

                with ui.card().classes(
                    "flex-1 p-5"
                ):

                    ui.label(
                        "Academic Year"
                    ).classes(
                        "text-sm text-gray-500"
                    )

                    ui.label(
                        str(
                            offering.get(
                                "academic_year",
                                "-"
                            )
                        )
                    ).classes(
                        "text-xl font-semibold"
                    )

                # Semester

                with ui.card().classes(
                    "flex-1 p-5"
                ):

                    ui.label(
                        "Semester"
                    ).classes(
                        "text-sm text-gray-500"
                    )

                    ui.label(
                        offering.get(
                            "semester",
                            "-"
                        )
                    ).classes(
                        "text-xl font-semibold"
                    )

                # Section

                with ui.card().classes(
                    "flex-1 p-5"
                ):

                    ui.label(
                        "Section"
                    ).classes(
                        "text-sm text-gray-500"
                    )

                    ui.label(
                        offering.get(
                            "section",
                            "-"
                        )
                    ).classes(
                        "text-xl font-semibold"
                    )

                # Offering ID

                with ui.card().classes(
                    "flex-1 p-5"
                ):

                    ui.label(
                        "Offering ID"
                    ).classes(
                        "text-sm text-gray-500"
                    )

                    ui.label(
                        offering_id
                    ).classes(
                        "text-xl font-semibold"
                    )

            # -----------------------------------
            # Grading Weightage Configurator
            # -----------------------------------
            weightage = offering.get("weightage", {"Quiz": 15, "Assignment": 15, "Midterm": 30, "Final": 40})
            
            with ui.card().classes("w-full p-6 mt-6"):
                with ui.row().classes("items-center gap-2 mb-2"):
                    ui.icon("tune", size="sm").classes("text-primary text-xl")
                    ui.label("Grading Policy Weightage Configurator").classes("text-xl font-bold text-slate-800")
                ui.label("Define the relative weights for each type of assessment. The total must sum up to exactly 100%.").classes("text-xs text-gray-500 mb-4")
                ui.separator().classes("mb-4")

                with ui.row().classes("w-full gap-4 wrap items-center"):
                    w_quiz = ui.number("Quiz Weight (%)", value=weightage.get("Quiz", 15), min=0, max=100).classes("flex-1")
                    w_assign = ui.number("Assignment Weight (%)", value=weightage.get("Assignment", 15), min=0, max=100).classes("flex-1")
                    w_mid = ui.number("Midterm Weight (%)", value=weightage.get("Midterm", 30), min=0, max=100).classes("flex-1")
                    w_final = ui.number("Final Weight (%)", value=weightage.get("Final", 40), min=0, max=100).classes("flex-1")

                sum_label = ui.label("Total Weight: 100%").classes("text-sm font-bold mt-2")

                def update_sum():
                    val = (w_quiz.value or 0) + (w_assign.value or 0) + (w_mid.value or 0) + (w_final.value or 0)
                    sum_label.text = f"Total Weight: {val}%"
                    if val == 100:
                        sum_label.classes(replace="text-red-500", to="text-green-600")
                        save_btn.enable()
                    else:
                        sum_label.classes(replace="text-green-600", to="text-red-500")
                        save_btn.disable()

                w_quiz.on_value_change(update_sum)
                w_assign.on_value_change(update_sum)
                w_mid.on_value_change(update_sum)
                w_final.on_value_change(update_sum)

                def save_weightages():
                    val = (w_quiz.value or 0) + (w_assign.value or 0) + (w_mid.value or 0) + (w_final.value or 0)
                    if val != 100:
                        ui.notify("Weights must sum up to exactly 100% before saving.", type="warning")
                        return
                    try:
                        db.course_offerings.update_one(
                            {"offering_id": offering_id},
                            {"$set": {
                                "weightage": {
                                    "Quiz": int(w_quiz.value),
                                    "Assignment": int(w_assign.value),
                                    "Midterm": int(w_mid.value),
                                    "Final": int(w_final.value)
                                }
                            }}
                        )
                        ui.notify("Grading weights updated successfully!", type="positive")
                    except Exception as ex:
                        ui.notify(f"Save failed: {ex}", type="negative")

                save_btn = ui.button("Save Weights", icon="save", on_click=save_weightages).classes("mt-4").props("color=primary")
                update_sum()

            # -----------------------------------
            # Enrolled Students
            # -----------------------------------

            with ui.card().classes(
                "w-full p-6 mt-6"
            ):

                with ui.row().classes(
                    "w-full items-center justify-between"
                ):

                    with ui.column().classes(
                        "gap-1"
                    ):

                        ui.label(
                            "Enrolled Students"
                        ).classes(
                            "text-xl font-semibold"
                        )

                        ui.label(
                            "Students enrolled in this course offering."
                        ).classes(
                            "text-gray-500"
                        )

                ui.separator().classes(
                    "my-4"
                )

                students_container = ui.column().classes(
                    "w-full gap-2"
                )

                # -----------------------------------
                # Load Students
                # -----------------------------------

                try:

                    enrollments = (
                        EnrollmentService
                        .get_students_by_offering(
                            offering_id
                        )
                    )

                    # -------------------------------
                    # No Students
                    # -------------------------------

                    if not enrollments:

                        with students_container:

                            ui.label(
                                "No students are enrolled in this course."
                            ).classes(
                                "text-gray-500"
                            )

                    # -------------------------------
                    # Students Found
                    # -------------------------------

                    else:

                        # Header
                        with students_container:

                            with ui.row().classes(
                                "w-full p-3 "
                                "bg-gray-100 "
                                "font-semibold"
                            ):

                                ui.label(
                                    "Student ID"
                                ).classes(
                                    "w-1/2"
                                )

                                ui.label(
                                    "Status"
                                ).classes(
                                    "w-1/2"
                                )

                        # Student rows

                        for enrollment in enrollments:

                            with students_container:

                                with ui.row().classes(
                                    "w-full p-3 "
                                    "items-center"
                                ):

                                    ui.label(
                                        enrollment.get(
                                            "student_id",
                                            "Unknown"
                                        )
                                    ).classes(
                                        "w-1/2"
                                    )

                                    ui.label(
                                        "Enrolled"
                                    ).classes(
                                        "w-1/2 text-gray-500"
                                    )

                except Exception as e:

                    with students_container:

                        ui.label(
                            f"Unable to load students: {e}"
                        ).classes(
                            "text-red-500"
                        )

            # -----------------------------------
            # Assessments
            # -----------------------------------

            with ui.card().classes(
                "w-full p-6 mt-6"
            ):

                with ui.row().classes(
                    "w-full items-center justify-between"
                ):

                    with ui.column().classes(
                        "gap-1"
                    ):

                        ui.label(
                            "Assessments"
                        ).classes(
                            "text-xl font-semibold"
                        )

                        ui.label(
                            "Assessments created for this course."
                        ).classes(
                            "text-gray-500"
                        )

                    ui.button(
                        "Add Assessment",
                        icon="add",
                        on_click=create_assessment
                    )

                ui.separator().classes(
                    "my-4"
                )

                assessments_container = ui.column().classes(
                    "w-full gap-3"
                )

                try:

                    assessments = (
                        AssessmentService
                        .get_by_offering(
                            offering_id
                        )
                    )

                    if not assessments:

                        with assessments_container:

                            ui.label(
                                "No assessments created yet."
                            ).classes(
                                "text-gray-500"
                            )

                    else:

                        for assessment in assessments:

                            with assessments_container:

                                with ui.card().classes(
                                    "w-full p-4"
                                ):

                                    with ui.row().classes(
                                        "w-full "
                                        "items-center "
                                        "justify-between"
                                    ):

                                        # Assessment information

                                        with ui.column().classes(
                                            "gap-1"
                                        ):

                                            ui.label(
                                                assessment.get(
                                                    "title",
                                                    "Assessment"
                                                )
                                            ).classes(
                                                "text-lg "
                                                "font-semibold"
                                            )

                                            ui.label(
                                                assessment.get(
                                                    "assessment_type",
                                                    ""
                                                ).title()
                                            ).classes(
                                                "text-sm "
                                                "text-gray-500"
                                            )

                                        # Marks

                                        with ui.column().classes(
                                            "items-end gap-1"
                                        ):

                                            ui.label(
                                                f"{assessment.get('total_marks', 0)} Marks"
                                            ).classes(
                                                "font-semibold"
                                            )

                                            ui.label(
                                                str(
                                                    assessment.get(
                                                        "assessment_date",
                                                        ""
                                                    )
                                                )
                                            ).classes(
                                                "text-sm "
                                                "text-gray-500"
                                            )

                                            # -----------------------------------
                                            # Enter / View Marks
                                            # -----------------------------------

                                            status = assessment.get("status", "draft")
                                            if status == "submitted":
                                                ui.label("Submitted / Locked").classes("text-green-600 font-semibold text-sm")
                                                sub_date = assessment.get("submitted_at")
                                                if sub_date:
                                                    sub_date_str = sub_date.strftime("%Y-%m-%d") if hasattr(sub_date, "strftime") else str(sub_date)
                                                    ui.label(f"Submitted on: {sub_date_str}").classes("text-xs text-gray-400 mb-1")

                                                ui.button(
                                                    "View Marks",
                                                    icon="visibility",
                                                    on_click=lambda a=assessment: (
                                                        ui.navigate.to(
                                                            f"/teacher/mark-sheet/"
                                                            f"{a['assessment_id']}"
                                                        )
                                                    )
                                                ).props(
                                                    "outline"
                                                )
                                            else:
                                                ui.label("Draft").classes("text-orange-600 font-semibold text-sm mb-1")
                                                ui.button(
                                                    "Enter Marks",
                                                    icon="edit",
                                                    on_click=lambda a=assessment: (
                                                        ui.navigate.to(
                                                            f"/teacher/mark-sheet/"
                                                            f"{a['assessment_id']}"
                                                        )
                                                    )
                                                ).props(
                                                    "outline"
                                                )
                                            

                except Exception as e:

                    with assessments_container:

                        ui.label(
                            f"Unable to load assessments: {e}"
                        ).classes(
                            "text-red-500"
                        )
            # -----------------------------------
            # Course Results Overview
            # -----------------------------------

            with ui.card().classes("w-full p-6 mt-6"):
                ui.label("Course Results").classes("text-xl font-semibold")
                ui.label("Overall results status and summary for this course.").classes("text-gray-500")
                ui.separator().classes("my-4")

                try:
                    num_students = len(enrollments) if enrollments else 0
                    num_assessments = len(assessments) if assessments else 0
                    num_completed = sum(1 for a in assessments if a.get("status") == "submitted") if assessments else 0

                    with ui.row().classes("w-full gap-4 mb-6"):
                        with ui.card().classes("flex-1 p-4 bg-gray-50"):
                            ui.label("Students").classes("text-xs text-gray-400 uppercase font-bold")
                            ui.label(str(num_students)).classes("text-2xl font-bold")
                        with ui.card().classes("flex-1 p-4 bg-gray-50"):
                            ui.label("Assessments").classes("text-xs text-gray-400 uppercase font-bold")
                            ui.label(str(num_assessments)).classes("text-2xl font-bold")
                        with ui.card().classes("flex-1 p-4 bg-gray-50"):
                            ui.label("Completed Assessments").classes("text-xs text-gray-400 uppercase font-bold")
                            ui.label(str(num_completed)).classes("text-2xl font-bold text-green-600")

                    # Assessment Status Table
                    if assessments:
                        overview_columns = [
                            {"name": "title", "label": "Assessment", "field": "title", "align": "left"},
                            {"name": "total_marks", "label": "Total Marks", "field": "total_marks", "align": "center"},
                            {"name": "status", "label": "Status", "field": "status", "align": "center"},
                            {"name": "action", "label": "Action", "field": "action", "align": "center"}
                        ]

                        overview_rows = []
                        for a in assessments:
                            a_status = "Submitted" if a.get("status") == "submitted" else "Draft"
                            overview_rows.append({
                                "title": a.get("title", ""),
                                "total_marks": a.get("total_marks", 0),
                                "status": a_status,
                                "assessment_id": a["assessment_id"]
                            })

                        with ui.table(columns=overview_columns, rows=overview_rows, row_key="title").classes("w-full") as o_table:
                            o_table.add_slot("body-cell-action", """
                                <q-td :props="props">
                                    <q-btn v-if="props.row.status === 'Submitted'" flat color="primary" label="View Marks" @click="() => $parent.$emit('action_click', props.row.assessment_id)" />
                                    <q-btn v-else flat color="warning" label="Enter Marks" @click="() => $parent.$emit('action_click', props.row.assessment_id)" />
                                </q-td>
                            """)
                        o_table.on("action_click", lambda e: ui.navigate.to(f"/teacher/mark-sheet/{e.args}"))
                    else:
                        ui.label("Create an assessment to view the status table.").classes("text-gray-500")

                except Exception as e:
                    ui.label(f"Error loading course results overview: {e}").classes("text-red-500")

# -----------------------------------
# Mark Sheet
# -----------------------------------

                with ui.card().classes(
                    "w-full p-6 mt-6"
                ):

                    ui.label(
                        "Mark Sheet"
                    ).classes(
                        "text-xl font-semibold"
                    )

                    ui.label(
                        "Enter and update student marks."
                    ).classes(
                        "text-gray-500"
                    )

                    ui.separator().classes(
                        "my-4"
                    )

                try:

                    enrollments = (
                        EnrollmentService
                        .get_students_by_offering(
                            offering_id
                        )
                    )

                    assessments = (
                        AssessmentService
                        .get_by_offering(
                            offering_id
                        )
                    )

                    if not enrollments:

                        ui.label(
                            "No students enrolled."
                        ).classes(
                            "text-gray-500"
                        )

                    elif not assessments:

                        ui.label(
                            "Create an assessment first."
                        ).classes(
                            "text-gray-500"
                        )

                    else:

                        columns = [
                            {
                                "name": "student_id",
                                "label": "Student ID",
                                "field": "student_id"
                            }
                        ]

                        for assessment in assessments:

                            columns.append(
                                {
                                    "name": assessment[
                                        "assessment_id"
                                    ],
                                    "label": assessment[
                                        "title"
                                    ],
                                    "field": assessment[
                                        "assessment_id"
                                    ]
                                }
                            )

                        rows = []

                        existing_marks = {}

                        for assessment in assessments:

                            marks = (
                                AssessmentService
                                .get_marks_by_assessment(
                                    assessment[
                                        "assessment_id"
                                    ]
                                )
                            )

                            for mark in marks:

                                key = (
                                    assessment[
                                        "assessment_id"
                                    ],
                                    mark[
                                        "student_id"
                                    ]
                                )

                                existing_marks[key] = mark[
                                    "obtained_marks"
                                ]

                        for enrollment in enrollments:

                            student_id = enrollment[
                                "student_id"
                            ]

                            row = {
                                "student_id": student_id
                            }

                            for assessment in assessments:

                                assessment_id = assessment[
                                    "assessment_id"
                                ]

                                row[
                                    assessment_id
                                ] = existing_marks.get(
                                    (
                                        assessment_id,
                                        student_id
                                    ),
                                    ""
                                )

                            rows.append(row)

                        ui.table(
                            columns=columns,
                            rows=rows,
                            row_key="student_id"
                        ).classes(
                            "w-full"
                        )

                except Exception as e:

                    ui.label(
                        f"Unable to load mark sheet: {e}"
                    ).classes(
                        "text-red-500"
                    )

    # Course Loading Error
    # -----------------------------------

    except Exception as e:

        ui.notify(
            f"Error loading course: {e}",
            type="negative"
        )
# -----------------------------------
# Create Assessment Dialog
# -----------------------------------

def create_assessment():

    with ui.dialog() as dialog:

        with ui.card().classes(
            "w-full max-w-lg p-6"
        ):

            ui.label(
                "Create Assessment"
            ).classes(
                "text-2xl font-bold"
            )

            ui.label(
                "Create an assessment for this course."
            ).classes(
                "text-gray-500 mb-4"
            )

            assessment_type = ui.select(
                options=[
                    "quiz",
                    "assignment",
                    "midterm",
                    "final"
                ],
                label="Assessment Type",
                value="quiz"
            ).classes(
                "w-full"
            )

            title = ui.input(
                label="Title",
                placeholder="e.g. Quiz 1"
            ).classes(
                "w-full"
            )

            total_marks = ui.number(
                label="Total Marks",
                min=1,
                step=1
            ).classes(
                "w-full"
            )

            assessment_date = ui.date(
                label="Assessment Date"
            ).classes(
                "w-full"
            )

            with ui.row().classes(
                "w-full justify-end gap-2 mt-4"
            ):

                ui.button(
                    "Cancel",
                    on_click=dialog.close
                ).props(
                    "flat"
                )

                ui.button(
                    "Create",
                    icon="save",
                    on_click=lambda: save_assessment()
                )

    def save_assessment():

        if not title.value:

            ui.notify(
                "Assessment title is required.",
                type="negative"
            )

            return

        if not total_marks.value:

            ui.notify(
                "Total marks are required.",
                type="negative"
            )

            return

        if not assessment_date.value:

            ui.notify(
                "Assessment date is required.",
                type="negative"
            )

            return

        try:

            data = {
                "offering_id": offering_id,
                "assessment_type": assessment_type.value,
                "title": title.value,
                "total_marks": total_marks.value,
                "assessment_date": assessment_date.value
            }

            AssessmentService.create_assessment(
                data
            )

            ui.notify(
                "Assessment created successfully.",
                type="positive"
            )

            dialog.close()

            ui.navigate.to(
                f"/teacher/course/{offering_id}"
            )

        except Exception as e:

            ui.notify(
                f"Unable to create assessment: {e}",
                type="negative"
            )

    dialog.open()