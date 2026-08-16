import re
from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.database.connection import db


@ui.page("/admin/offerings")
def admin_offerings():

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
            ui.label("Course Offerings").classes("text-3xl font-bold text-gray-800")
            ui.label("Create, edit, schedule, and assign instructors to course offerings.").classes("text-gray-500")

        # Function to generate next offering ID
        def suggest_next_offering_id():
            try:
                all_ids = [o["offering_id"] for o in db.course_offerings.find({}, {"offering_id": 1})]
                numbers = []
                for off_id in all_ids:
                    match = re.search(r"\d+", off_id)
                    if match:
                        numbers.append(int(match.group()))
                next_num = max(numbers) + 1 if numbers else 1
                return f"OFF{next_num:03d}"
            except Exception:
                return "OFF001"

        # Dropdown options loading helper
        def get_select_options():
            try:
                courses_list = list(db.courses.find({}, {"course_id": 1, "course_name": 1}))
                c_opts = {c["course_id"]: f"{c['course_id']} - {c['course_name']}" for c in courses_list}
                
                teachers_list = list(db.teachers.find({}, {"teacher_id": 1, "name": 1}))
                t_opts = {t["teacher_id"]: f"{t['teacher_id']} - {t['name']}" for t in teachers_list}
                return c_opts, t_opts
            except Exception:
                return {}, {}

        course_options, teacher_options = get_select_options()

        # Edit Dialog
        edit_dialog = ui.dialog().classes("w-full max-w-lg")
        edit_content = ui.column().classes("p-6 bg-white w-full rounded gap-4")

        # Confirm Dialog
        confirm_dialog = ui.dialog()
        confirm_content = ui.column().classes("p-6 bg-white rounded gap-4")

        # Table container to update dynamically
        table_container = ui.column().classes("w-full")

        def open_edit_offering_dialog(row):
            edit_content.clear()
            edit_dialog.open()
            
            c_opts, t_opts = get_select_options()
            
            # Find the active raw offering record
            offering = db.course_offerings.find_one({"offering_id": row["offering_id"]})
            if not offering:
                ui.notify("Offering not found.", type="negative")
                return

            with edit_dialog:
                with edit_content:
                    ui.label(f"Edit Offering: {offering['offering_id']}").classes("text-2xl font-bold text-gray-800")
                    ui.separator()
                    
                    edit_course = ui.select(label="Select Course", options=c_opts, value=offering.get("course_id")).classes("w-full")
                    edit_teacher = ui.select(label="Select Teacher", options=t_opts, value=offering.get("teacher_id")).classes("w-full")
                    edit_year = ui.input("Academic Year", value=offering.get("academic_year")).classes("w-full")
                    edit_sem = ui.select(label="Semester", options=["Spring", "Summer", "Fall"], value=offering.get("semester")).classes("w-full")
                    edit_sec = ui.input("Section", value=offering.get("section")).classes("w-full")
                    edit_timing = ui.input("Schedule Timing", value=offering.get("timing")).classes("w-full")
                    edit_room = ui.input("Classroom / Room", value=offering.get("room")).classes("w-full")

                    def save_offering_edit():
                        if not edit_course.value or not edit_teacher.value or not edit_year.value or not edit_sem.value or not edit_sec.value:
                            ui.notify("Please fill in all required fields.", type="warning")
                            return
                        try:
                            db.course_offerings.update_one(
                                {"offering_id": offering["offering_id"]},
                                {"$set": {
                                    "course_id": edit_course.value,
                                    "teacher_id": edit_teacher.value,
                                    "academic_year": edit_year.value,
                                    "semester": edit_sem.value,
                                    "section": edit_sec.value,
                                    "timing": edit_timing.value or "Not Scheduled",
                                    "room": edit_room.value or "Not Assigned"
                                }}
                            )
                            ui.notify("Course offering updated successfully!", type="positive")
                            edit_dialog.close()
                            load_offerings_table()
                        except Exception as ex:
                            ui.notify(f"Update failed: {ex}", type="negative")

                    with ui.row().classes("w-full justify-end gap-3 mt-4"):
                        ui.button("Cancel", on_click=edit_dialog.close).props("flat")
                        ui.button("Save Changes", on_click=save_offering_edit).props("color=primary")

        def confirm_delete_offering(offering_id):
            confirm_content.clear()
            confirm_dialog.open()
            
            with confirm_dialog:
                with confirm_content:
                    ui.label("Confirm Delete").classes("text-xl font-bold text-red-600")
                    ui.label(f"Are you sure you want to delete offering {offering_id}? This will cascade delete all student enrollments, assessments, and grades for this section.").classes("text-gray-600")
                    
                    def delete_offering():
                        try:
                            # Cascading deletes
                            db.course_offerings.delete_one({"offering_id": offering_id})
                            db.enrollments.delete_many({"offering_id": offering_id})
                            db.assessments.delete_many({"offering_id": offering_id})
                            db.marks.delete_many({"offering_id": offering_id})
                            
                            ui.notify("Offering deleted successfully!", type="warning")
                            confirm_dialog.close()
                            load_offerings_table()
                        except Exception as ex:
                            ui.notify(f"Delete failed: {ex}", type="negative")

                    with ui.row().classes("w-full justify-end gap-3 mt-4"):
                        ui.button("Cancel", on_click=confirm_dialog.close).props("flat")
                        ui.button("Delete", on_click=delete_offering).props("color=red")

        def load_offerings_table():
            table_container.clear()
            try:
                offerings = list(db.course_offerings.find())
                rows = []
                for o in offerings:
                    course_name = "-"
                    course_data = db.courses.find_one({"course_id": o.get("course_id")})
                    if course_data:
                        course_name = course_data.get("course_name", "-")

                    teacher_name = "-"
                    teacher_data = db.teachers.find_one({"teacher_id": o.get("teacher_id")})
                    if teacher_data:
                        teacher_name = teacher_data.get("name", "-")

                    rows.append({
                        "offering_id": o.get("offering_id", ""),
                        "course": f"{o.get('course_id')} - {course_name}",
                        "teacher": teacher_name,
                        "semester": f"{o.get('semester')} {o.get('academic_year')}",
                        "section": o.get("section", ""),
                        "timing": o.get("timing", "Not Scheduled"),
                        "room": o.get("room", "Not Assigned")
                    })

                columns = [
                    {"name": "offering_id", "label": "Offering ID", "field": "offering_id", "align": "left", "sortable": True},
                    {"name": "course", "label": "Course", "field": "course", "align": "left", "sortable": True},
                    {"name": "teacher", "label": "Teacher", "field": "teacher", "align": "left", "sortable": True},
                    {"name": "semester", "label": "Semester", "field": "semester", "align": "center", "sortable": True},
                    {"name": "section", "label": "Section", "field": "section", "align": "center"},
                    {"name": "timing", "label": "Schedule Timing", "field": "timing", "align": "left"},
                    {"name": "room", "label": "Room", "field": "room", "align": "center"},
                    {"name": "action", "label": "Actions", "field": "action", "align": "center"}
                ]
                with table_container:
                    with ui.table(columns=columns, rows=rows, row_key="offering_id").classes("w-full") as table:
                        table.add_slot("body-cell-action", """
                            <q-td :props="props">
                                <q-btn flat round dense color="primary" icon="edit" @click="() => $parent.$emit('edit', props.row)" />
                                <q-btn flat round dense color="red" icon="delete" @click="() => $parent.$emit('delete', props.row.offering_id)" />
                            </q-td>
                        """)
                    
                    table.on("edit", lambda e: open_edit_offering_dialog(e.args))
                    table.on("delete", lambda e: confirm_delete_offering(e.args))

            except Exception as e:
                with table_container:
                    ui.label(f"Error loading offerings: {e}").classes("text-red-500")

        # Create Offering Card
        with ui.card().classes("w-full p-6 shadow border border-gray-100"):
            ui.label("Schedule New Offering").classes("text-xl font-bold mb-4")
            
            with ui.row().classes("w-full gap-4"):
                off_id = ui.input("Offering ID", value=suggest_next_offering_id()).classes("flex-1")
                course_select = ui.select(label="Select Course", options=course_options).classes("flex-2")
                teacher_select = ui.select(label="Select Teacher", options=teacher_options).classes("flex-2")
                
            with ui.row().classes("w-full gap-4 mt-2"):
                acad_year = ui.input("Academic Year", placeholder="e.g. 2026", value="2026").classes("flex-1")
                sem_select = ui.select(label="Semester", options=["Spring", "Summer", "Fall"], value="Fall").classes("flex-1")
                sec_input = ui.input("Section", placeholder="e.g. A").classes("flex-1")
                
            with ui.row().classes("w-full gap-4 mt-2"):
                timing_input = ui.input("Schedule Timing", placeholder="e.g. Monday 09:00 - 12:00").classes("flex-2")
                room_input = ui.input("Classroom / Room", placeholder="e.g. Lab 2").classes("flex-1")

            def add_offering():
                if not off_id.value or not course_select.value or not teacher_select.value or not acad_year.value or not sem_select.value or not sec_input.value:
                    ui.notify("Please fill in all fields (ID, Course, Teacher, Year, Semester, Section).", type="warning")
                    return

                if db.course_offerings.find_one({"offering_id": off_id.value}):
                    ui.notify("Offering ID already exists.", type="negative")
                    return

                try:
                    new_offering = {
                        "offering_id": off_id.value,
                        "course_id": course_select.value,
                        "teacher_id": teacher_select.value,
                        "academic_year": acad_year.value,
                        "semester": sem_select.value,
                        "section": sec_input.value,
                        "timing": timing_input.value or "Not Scheduled",
                        "room": room_input.value or "Not Assigned",
                        "status": "active"
                    }
                    db.course_offerings.insert_one(new_offering)
                    ui.notify(f"Course offering {off_id.value} scheduled successfully!", type="positive")
                    
                    # Reset Form
                    sec_input.value = ""
                    timing_input.value = ""
                    room_input.value = ""
                    off_id.value = suggest_next_offering_id()
                    
                    load_offerings_table()
                except Exception as e:
                    ui.notify(f"Error creating course offering: {e}", type="negative")

            ui.button("Schedule Offering", icon="calendar_today", on_click=add_offering).classes("mt-4").props("color=primary")

        # Offerings List Card
        with ui.card().classes("w-full p-6 shadow border border-gray-100"):
            ui.label("Scheduled Course Offerings").classes("text-xl font-bold mb-4")
            table_container.classes("w-full")
            load_offerings_table()
