from nicegui import ui
import requests


API_URL = "http://127.0.0.1:8000"


def teacher_dashboard(token):

    ui.label(
        "Teacher Dashboard"
    ).classes(
        "text-3xl font-bold"
    )


    ui.label(
        "My Assigned Courses"
    ).classes(
        "text-lg"
    )


    response = requests.get(
        f"{API_URL}/offerings/my-courses",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )


    if response.status_code != 200:

        ui.notify(
            "Unable to load courses",
            type="negative"
        )

        return


    courses = response.json()


    if not courses:

        ui.label(
            "No courses assigned."
        )

        return


    for course in courses:

        with ui.card().classes(
            "w-full max-w-2xl"
        ):

            ui.label(
                course["course_id"]
            ).classes(
                "text-xl font-bold"
            )

            ui.label(
                f"Semester: {course['semester']}"
            )

            ui.label(
                f"Section: {course['section']}"
            )

            ui.label(
                f"Academic Year: "
                f"{course['academic_year']}"
            )

            ui.button(
                "Open Course",
                on_click=lambda c=course:
                    open_course(c, token)
            )
def open_course(course, token):

    ui.notify(
        f"Opening {course['course_id']}"
    )
