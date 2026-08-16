from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout

from app.marks.service import MarksService


@ui.page("/teacher/mark-sheet/{assessment_id}")
def teacher_mark_sheet(assessment_id: str):

    # ---------------------------------
    # Authentication
    # ---------------------------------

    if not session.is_authenticated:
        ui.navigate.to("/login")
        return

    if session.role != "teacher":
        ui.navigate.to("/")
        return

    # ---------------------------------
    # Application Layout
    # ---------------------------------

    create_layout()

    # ---------------------------------
    # Load Mark Sheet Data
    # ---------------------------------

    try:

        data = MarksService.get_mark_sheet(
            assessment_id
        )

    except Exception as e:

        ui.notify(
            f"Unable to load mark sheet: {e}",
            type="negative"
        )

        return

    assessment = data["assessment"]
    students = data["students"]
    offering = data["offering"]

    # ---------------------------------
    # Get Offering ID
    # ---------------------------------

    offering_id = offering.get(
        "offering_id"
    )

    # ---------------------------------
    # Assessment Status
    # ---------------------------------

    assessment_status = assessment.get(
        "status",
        "draft"
    )

    is_draft = (
        assessment_status == "draft"
    )

    # ---------------------------------
    # Main Content
    # ---------------------------------

    with ui.column().classes(
        "w-full p-8 gap-6"
    ):

        # ---------------------------------
        # Page Header
        # ---------------------------------

        with ui.row().classes(
            "w-full items-center justify-between"
        ):

            with ui.column().classes(
                "gap-1"
            ):

                ui.label(
                    assessment["title"]
                ).classes(
                    "text-3xl font-bold"
                )

                ui.label(
                    f'{assessment["assessment_type"].title()} '
                    f'• {assessment["total_marks"]} marks'
                ).classes(
                    "text-gray-500"
                )

            # ---------------------------------
            # Status
            # ---------------------------------

            if assessment_status == "draft":
                ui.label(
                    "DRAFT"
                ).classes(
                    "text-orange-600 "
                    "font-semibold "
                    "px-3 py-1 "
                    "rounded bg-orange-50 border border-orange-100"
                )
            elif assessment_status == "pending_approval":
                ui.label(
                    "PENDING APPROVAL"
                ).classes(
                    "text-yellow-600 "
                    "font-semibold "
                    "px-3 py-1 "
                    "rounded bg-yellow-50 border border-yellow-100"
                )
            else:
                ui.label(
                    "APPROVED & RELEASED"
                ).classes(
                    "text-green-600 "
                    "font-semibold "
                    "px-3 py-1 "
                    "rounded bg-green-50 border border-green-100"
                )

        # ---------------------------------
        # Course Information
        # ---------------------------------

        with ui.card().classes(
            "w-full p-5"
        ):

            with ui.row().classes(
                "w-full gap-8"
            ):

                with ui.column().classes(
                    "gap-1"
                ):

                    ui.label(
                        "Course"
                    ).classes(
                        "text-sm text-gray-500"
                    )

                    ui.label(
                        offering.get(
                            "course_id",
                            ""
                        )
                    ).classes(
                        "font-semibold"
                    )

                with ui.column().classes(
                    "gap-1"
                ):

                    ui.label(
                        "Semester"
                    ).classes(
                        "text-sm text-gray-500"
                    )

                    ui.label(
                        offering.get(
                            "semester",
                            ""
                        )
                    ).classes(
                        "font-semibold"
                    )

                with ui.column().classes(
                    "gap-1"
                ):

                    ui.label(
                        "Section"
                    ).classes(
                        "text-sm text-gray-500"
                    )

                    ui.label(
                        offering.get(
                            "section",
                            ""
                        )
                    ).classes(
                        "font-semibold"
                    )

        # ---------------------------------
        # Mark Sheet Card
        # ---------------------------------

        with ui.card().classes(
            "w-full p-6"
        ):

            ui.label(
                "Student Marks"
            ).classes(
                "text-xl font-semibold"
            )

            if is_draft:

                ui.label(
                    "You can edit the marks below. "
                    "Save the marks before submitting."
                ).classes(
                    "text-gray-500 mt-1"
                )

            elif assessment_status == "pending_approval":

                ui.label(
                    "Submitted to Admin. Awaiting approval to release grades."
                ).classes(
                    "text-yellow-600 mt-1 font-medium"
                )

            else:

                ui.label(
                    "Approved & Released. Student results have been updated."
                ).classes(
                    "text-green-600 mt-1 font-semibold"
                )

            ui.separator().classes(
                "my-4"
            )

            # ---------------------------------
            # Store input fields
            # ---------------------------------

            mark_inputs = {}

            # ---------------------------------
            # Student Rows
            # ---------------------------------

            if not students:

                ui.label(
                    "No students are enrolled in this course."
                ).classes(
                    "text-gray-500"
                )

            else:

                for student in students:

                    with ui.row().classes(
                        "w-full items-center "
                        "justify-between "
                        "border-b p-3"
                    ):

                        # ---------------------------------
                        # Student Information
                        # ---------------------------------

                        with ui.column().classes(
                            "gap-0"
                        ):

                            ui.label(
                                student["student_id"]
                            ).classes(
                                "font-semibold"
                            )

                            ui.label(
                                student["student_name"]
                            ).classes(
                                "text-sm text-gray-500"
                            )

                        # ---------------------------------
                        # Marks Input
                        # ---------------------------------

                        input_el = ui.number(
                            label=(
                                f'Marks / '
                                f'{student["total_marks"]}'
                            ),
                            value=student[
                                "obtained_marks"
                            ],
                            min=0,
                            max=student[
                                "total_marks"
                            ]
                        ).classes(
                            "w-40"
                        )
                        if not is_draft:
                            input_el.props('readonly')
                        mark_inputs[student["student_id"]] = input_el

            # ---------------------------------
            # Actions
            # ---------------------------------

            ui.separator().classes(
                "my-4"
            )

            # ---------------------------------
            # Marks Completion Indicator
            # ---------------------------------
            if is_draft:
                graded_count = sum(1 for s in students if s.get("obtained_marks") is not None)
                total_count = len(students)
                pct = int((graded_count / total_count) * 100) if total_count > 0 else 0

                with ui.column().classes("w-full bg-blue-50 p-4 rounded mb-4 gap-2 border border-blue-100"):
                    with ui.row().classes("w-full justify-between items-center"):
                        ui.label("Marks Completion").classes("font-semibold text-blue-900")
                        ui.label(f"{pct}%").classes("font-bold text-blue-900")
                    
                    ui.linear_progress(pct / 100.0).props("color=blue size=10px").classes("w-full rounded")

                    if graded_count < total_count:
                        ui.label(f"{graded_count} / {total_count} Students Graded ({total_count - graded_count} students still need marks).").classes("text-sm text-blue-700")
                    else:
                        ui.label("✓ All students graded. Ready to submit!").classes("text-sm text-green-700 font-semibold")

            with ui.row().classes(
                "w-full justify-end gap-3"
            ):

                # ---------------------------------
                # Back Button
                # ---------------------------------

                ui.button(
                    "Back to Course",
                    icon="arrow_back",
                    on_click=lambda: ui.navigate.to(
                        f"/teacher/course/{offering_id}"
                    )
                ).props(
                    "outline"
                )

                # ---------------------------------
                # Draft Actions
                # ---------------------------------

                if is_draft:

                    # ---------------------------------
                    # Save Marks
                    # ---------------------------------

                    def save_marks():

                        try:

                            for student in students:

                                student_id = student[
                                    "student_id"
                                ]

                                input_field = mark_inputs[
                                    student_id
                                ]

                                obtained_marks = (
                                    input_field.value
                                )

                                # Empty field means
                                # no mark entered
                                if obtained_marks is None:
                                    continue

                                MarksService.save_marks(
                                    student_id=student_id,
                                    assessment_id=assessment_id,
                                    obtained_marks=float(
                                        obtained_marks
                                    )
                                )

                            ui.notify(
                                "Marks saved successfully",
                                type="positive"
                            )

                        except Exception as e:

                            ui.notify(
                                f"Unable to save marks: {e}",
                                type="negative"
                            )

                    ui.button(
                        "Save Marks",
                        icon="save",
                        on_click=save_marks
                    ).props(
                        "outline"
                    )

                    # ---------------------------------
                    # Submit Assessment
                    # ---------------------------------

                    def submit_assessment():

                        try:

                            MarksService.submit_assessment(
                                assessment_id=assessment_id,
                                teacher_id=session.user_id
                            )

                            ui.notify(
                                "Assessment submitted successfully",
                                type="positive"
                            )

                            ui.navigate.to(
                                f"/teacher/course/{offering_id}"
                            )

                        except Exception as e:

                            ui.notify(
                                f"Unable to submit assessment: {e}",
                                type="negative"
                            )

                    submit_btn = ui.button(
                        "Submit Final Marks",
                        icon="lock",
                        on_click=submit_assessment
                    ).props(
                        "color=primary"
                    )
                    if is_draft and graded_count < total_count:
                        submit_btn.props("disable")

                # ---------------------------------
                # Submitted State
                # ---------------------------------

                else:

                    ui.label(
                        "✓ Marks Locked"
                    ).classes(
                        "text-green-600 "
                        "font-semibold "
                        "px-3 py-2"
                    )