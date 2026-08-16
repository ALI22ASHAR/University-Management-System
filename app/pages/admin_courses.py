from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.database.connection import db


@ui.page("/admin/courses")
def admin_courses():

    # -----------------------------
    # Authentication check
    # -----------------------------

    if not session.is_authenticated:
        ui.navigate.to("/login")
        return

    if session.role != "admin":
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
            ui.label("Course Catalog").classes("text-3xl font-bold text-gray-800")
            ui.label("Create, edit, and manage all university courses.").classes("text-gray-500")

        # Edit Dialog
        edit_dialog = ui.dialog().classes("w-full max-w-lg")
        edit_content = ui.column().classes("p-6 bg-white w-full rounded gap-4")

        # Confirm Dialog
        confirm_dialog = ui.dialog()
        confirm_content = ui.column().classes("p-6 bg-white rounded gap-4")

        # Table container to update dynamically
        table_container = ui.column().classes("w-full")

        def open_edit_course_dialog(course):
            edit_content.clear()
            edit_dialog.open()
            
            with edit_dialog:
                with edit_content:
                    ui.label(f"Edit Course: {course['course_id']}").classes("text-2xl font-bold text-gray-800")
                    ui.separator()
                    
                    edit_name = ui.input("Course Name", value=course["course_name"]).classes("w-full")
                    edit_credits = ui.number("Credit Hours", value=int(course["credit_hours"]), min=1, max=5).classes("w-full")
                    edit_dept = ui.input("Department", value=course["department"]).classes("w-full")
                    
                    def save_course_edit():
                        if not edit_name.value or not edit_credits.value or not edit_dept.value:
                            ui.notify("Please fill in all fields.", type="warning")
                            return
                        try:
                            db.courses.update_one(
                                {"course_id": course["course_id"]},
                                {"$set": {
                                    "course_name": edit_name.value,
                                    "credit_hours": int(edit_credits.value),
                                    "department": edit_dept.value
                                }}
                            )
                            ui.notify("Course catalog updated successfully!", type="positive")
                            edit_dialog.close()
                            load_courses_table()
                        except Exception as ex:
                            ui.notify(f"Update failed: {ex}", type="negative")

                    with ui.row().classes("w-full justify-end gap-3 mt-4"):
                        ui.button("Cancel", on_click=edit_dialog.close).props("flat")
                        ui.button("Save Changes", on_click=save_course_edit).props("color=primary")

        def confirm_delete_course(course_id):
            confirm_content.clear()
            confirm_dialog.open()
            
            with confirm_dialog:
                with confirm_content:
                    ui.label("Confirm Delete").classes("text-xl font-bold text-red-600")
                    ui.label(f"Are you sure you want to delete course {course_id}? This will cascade delete all scheduled offerings, enrollments, and marks associated with this course.").classes("text-gray-600")
                    
                    def delete_course():
                        try:
                            # 1. Find scheduled offerings
                            offerings = list(db.course_offerings.find({"course_id": course_id}))
                            offering_ids = [o["offering_id"] for o in offerings]
                            
                            # 2. Cascading deletes
                            db.courses.delete_one({"course_id": course_id})
                            if offering_ids:
                                db.course_offerings.delete_many({"offering_id": {"$in": offering_ids}})
                                db.enrollments.delete_many({"offering_id": {"$in": offering_ids}})
                                db.assessments.delete_many({"offering_id": {"$in": offering_ids}})
                                db.marks.delete_many({"offering_id": {"$in": offering_ids}})
                            
                            ui.notify("Course deleted successfully!", type="warning")
                            confirm_dialog.close()
                            load_courses_table()
                        except Exception as ex:
                            ui.notify(f"Delete failed: {ex}", type="negative")

                    with ui.row().classes("w-full justify-end gap-3 mt-4"):
                        ui.button("Cancel", on_click=confirm_dialog.close).props("flat")
                        ui.button("Delete", on_click=delete_course).props("color=red")

        def load_courses_table():
            table_container.clear()
            try:
                courses = list(db.courses.find({}, {"_id": 0}))
                columns = [
                    {"name": "course_id", "label": "Course ID", "field": "course_id", "align": "left", "sortable": True},
                    {"name": "course_name", "label": "Course Name", "field": "course_name", "align": "left", "sortable": True},
                    {"name": "credit_hours", "label": "Credit Hours", "field": "credit_hours", "align": "center", "sortable": True},
                    {"name": "department", "label": "Department", "field": "department", "align": "center", "sortable": True},
                    {"name": "action", "label": "Actions", "field": "action", "align": "center"}
                ]
                with table_container:
                    with ui.table(columns=columns, rows=courses, row_key="course_id").classes("w-full") as table:
                        table.add_slot("body-cell-action", """
                            <q-td :props="props">
                                <q-btn flat round dense color="primary" icon="edit" @click="() => $parent.$emit('edit', props.row)" />
                                <q-btn flat round dense color="red" icon="delete" @click="() => $parent.$emit('delete', props.row.course_id)" />
                            </q-td>
                        """)
                    
                    table.on("edit", lambda e: open_edit_course_dialog(e.args))
                    table.on("delete", lambda e: confirm_delete_course(e.args))

            except Exception as e:
                with table_container:
                    ui.label(f"Error loading courses: {e}").classes("text-red-500")

        # Create Course Card
        with ui.card().classes("w-full p-6 shadow border border-gray-100"):
            ui.label("Add New Course").classes("text-xl font-bold mb-4")
            
            with ui.row().classes("w-full gap-4"):
                c_id = ui.input("Course ID", placeholder="e.g. CS302").classes("flex-1")
                c_name = ui.input("Course Name", placeholder="e.g. Operating Systems").classes("flex-2")
                c_credits = ui.number("Credit Hours", value=3, min=1, max=5).classes("flex-1")
                c_dept = ui.input("Department", placeholder="e.g. Computer Science").classes("flex-1")

            def add_course():
                if not c_id.value or not c_name.value or not c_dept.value or not c_credits.value:
                    ui.notify("Please fill in all fields.", type="warning")
                    return

                if db.courses.find_one({"course_id": c_id.value}):
                    ui.notify("Course ID already exists in catalog.", type="negative")
                    return

                try:
                    new_course = {
                        "course_id": c_id.value,
                        "course_name": c_name.value,
                        "credit_hours": int(c_credits.value),
                        "department": c_dept.value
                    }
                    db.courses.insert_one(new_course)
                    ui.notify(f"Course {c_name.value} added to catalog!", type="positive")
                    
                    # Reset Form
                    c_id.value = ""
                    c_name.value = ""
                    c_credits.value = 3
                    c_dept.value = ""
                    
                    load_courses_table()
                except Exception as e:
                    ui.notify(f"Error creating course: {e}", type="negative")

            ui.button("Add Course", icon="library_add", on_click=add_course).classes("mt-4").props("color=primary")

        # Course List Card
        with ui.card().classes("w-full p-6 shadow border border-gray-100"):
            ui.label("Active Courses Catalog").classes("text-xl font-bold mb-4")
            table_container.classes("w-full")
            load_courses_table()
