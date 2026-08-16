import re
from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.database.connection import db
from app.auth.security import hash_password


@ui.page("/admin/users")
def admin_users():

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
            ui.label("User Management").classes("text-3xl font-bold text-gray-800")
            ui.label("Register, edit, and manage student and teacher credentials.").classes("text-gray-500")

        # Load Advisor options dynamically
        def get_advisor_options():
            try:
                teachers_list = list(db.teachers.find({}, {"teacher_id": 1, "name": 1}))
                opts = {t["teacher_id"]: f"{t['teacher_id']} - {t['name']}" for t in teachers_list}
                opts[""] = "No Advisor Assigned"
                return opts
            except Exception:
                return {"": "No Advisor Assigned"}

        # Function to generate next ID suggestions
        def suggest_next_id(prefix):
            try:
                if prefix == "T":
                    all_ids = [t["teacher_id"] for t in db.teachers.find({}, {"teacher_id": 1})]
                else:
                    all_ids = [s["student_id"] for s in db.students.find({}, {"student_id": 1})]
                
                numbers = []
                for user_id in all_ids:
                    match = re.search(r"\d+", user_id)
                    if match:
                        numbers.append(int(match.group()))
                
                next_num = max(numbers) + 1 if numbers else 1
                return f"{prefix}{next_num:03d}"
            except Exception:
                return f"{prefix}001"

        # Edit Dialogs
        edit_dialog = ui.dialog().classes("w-full max-w-lg")
        edit_content = ui.column().classes("p-6 bg-white w-full rounded gap-4")

        # Confirm Dialog
        confirm_dialog = ui.dialog()
        confirm_content = ui.column().classes("p-6 bg-white rounded gap-4")

        # Interactive containers to trigger lists updates
        teacher_table_container = ui.column().classes("w-full")
        student_table_container = ui.column().classes("w-full")

        # --- TEACHER EDIT / DELETE ACTIONS ---
        def open_edit_teacher_dialog(teacher):
            edit_content.clear()
            edit_dialog.open()
            
            with edit_dialog:
                with edit_content:
                    ui.label(f"Edit Teacher: {teacher['teacher_id']}").classes("text-2xl font-bold text-gray-800")
                    ui.separator()
                    
                    edit_name = ui.input("Full Name", value=teacher["name"]).classes("w-full")
                    edit_email = ui.input("Email", value=teacher["email"]).classes("w-full")
                    edit_dept = ui.input("Department", value=teacher["department"]).classes("w-full")
                    
                    def save_teacher_edit():
                        if not edit_name.value or not edit_email.value or not edit_dept.value:
                            ui.notify("Please fill in all fields.", type="warning")
                            return
                        try:
                            db.teachers.update_one(
                                {"teacher_id": teacher["teacher_id"]},
                                {"$set": {
                                    "name": edit_name.value,
                                    "email": edit_email.value,
                                    "department": edit_dept.value
                                }}
                            )
                            ui.notify("Teacher details updated successfully!", type="positive")
                            edit_dialog.close()
                            load_teachers_table()
                        except Exception as ex:
                            ui.notify(f"Update failed: {ex}", type="negative")

                    with ui.row().classes("w-full justify-end gap-3 mt-4"):
                        ui.button("Cancel", on_click=edit_dialog.close).props("flat")
                        ui.button("Save Changes", on_click=save_teacher_edit).props("color=primary")

        def confirm_delete_teacher(teacher_id):
            confirm_content.clear()
            confirm_dialog.open()
            
            with confirm_dialog:
                with confirm_content:
                    ui.label("Confirm Delete").classes("text-xl font-bold text-red-600")
                    ui.label(f"Are you sure you want to delete teacher {teacher_id}? This will reset advisor status and course offerings taught by them.").classes("text-gray-600")
                    
                    def delete_teacher():
                        try:
                            # 1. Delete teacher
                            db.teachers.delete_one({"teacher_id": teacher_id})
                            # 2. Reset student advisor references
                            db.students.update_many({"advisor_id": teacher_id}, {"$set": {"advisor_id": None}})
                            # 3. Reset course offering instructor references
                            db.course_offerings.update_many({"teacher_id": teacher_id}, {"$set": {"teacher_id": None}})
                            
                            ui.notify("Teacher deleted successfully", type="warning")
                            confirm_dialog.close()
                            load_teachers_table()
                        except Exception as ex:
                            ui.notify(f"Delete failed: {ex}", type="negative")

                    with ui.row().classes("w-full justify-end gap-3 mt-4"):
                        ui.button("Cancel", on_click=confirm_dialog.close).props("flat")
                        ui.button("Delete", on_click=delete_teacher).props("color=red")

        def load_teachers_table():
            teacher_table_container.clear()
            try:
                teachers = list(db.teachers.find({}, {"_id": 0, "password_hash": 0}))
                columns = [
                    {"name": "teacher_id", "label": "Teacher ID", "field": "teacher_id", "align": "left", "sortable": True},
                    {"name": "name", "label": "Name", "field": "name", "align": "left", "sortable": True},
                    {"name": "email", "label": "Email", "field": "email", "align": "left"},
                    {"name": "department", "label": "Department", "field": "department", "align": "center"},
                    {"name": "action", "label": "Actions", "field": "action", "align": "center"}
                ]
                with teacher_table_container:
                    with ui.table(columns=columns, rows=teachers, row_key="teacher_id").classes("w-full") as table:
                        table.add_slot("body-cell-action", """
                            <q-td :props="props">
                                <q-btn flat round dense color="primary" icon="edit" @click="() => $parent.$emit('edit', props.row)" />
                                <q-btn flat round dense color="red" icon="delete" @click="() => $parent.$emit('delete', props.row.teacher_id)" />
                            </q-td>
                        """)
                    
                    table.on("edit", lambda e: open_edit_teacher_dialog(e.args))
                    table.on("delete", lambda e: confirm_delete_teacher(e.args))

            except Exception as e:
                with teacher_table_container:
                    ui.label(f"Error loading teachers: {e}").classes("text-red-500")

        # --- STUDENT EDIT / DELETE ACTIONS ---
        def open_edit_student_dialog(student):
            edit_content.clear()
            edit_dialog.open()
            
            with edit_dialog:
                with edit_content:
                    ui.label(f"Edit Student: {student['student_id']}").classes("text-2xl font-bold text-gray-800")
                    ui.separator()
                    
                    edit_name = ui.input("Full Name", value=student["name"]).classes("w-full")
                    edit_email = ui.input("Email", value=student["email"]).classes("w-full")
                    edit_dept = ui.input("Department", value=student["department"]).classes("w-full")
                    edit_batch = ui.input("Batch", value=student["batch"]).classes("w-full")
                    edit_sem = ui.number("Semester", value=int(student["semester"]), min=1, max=8).classes("w-full")
                    edit_adv = ui.select(label="Select Advisor", options=get_advisor_options(), value=student["advisor_id"]).classes("w-full")

                    def save_student_edit():
                        if not edit_name.value or not edit_email.value or not edit_dept.value or not edit_batch.value or not edit_sem.value:
                            ui.notify("Please fill in all fields.", type="warning")
                            return
                        try:
                            db.students.update_one(
                                {"student_id": student["student_id"]},
                                {"$set": {
                                    "name": edit_name.value,
                                    "email": edit_email.value,
                                    "department": edit_dept.value,
                                    "batch": edit_batch.value,
                                    "semester": int(edit_sem.value),
                                    "advisor_id": edit_adv.value or None
                                }}
                            )
                            ui.notify("Student details updated successfully!", type="positive")
                            edit_dialog.close()
                            load_students_table()
                        except Exception as ex:
                            ui.notify(f"Update failed: {ex}", type="negative")

                    with ui.row().classes("w-full justify-end gap-3 mt-4"):
                        ui.button("Cancel", on_click=edit_dialog.close).props("flat")
                        ui.button("Save Changes", on_click=save_student_edit).props("color=primary")

        def confirm_delete_student(student_id):
            confirm_content.clear()
            confirm_dialog.open()
            
            with confirm_dialog:
                with confirm_content:
                    ui.label("Confirm Delete").classes("text-xl font-bold text-red-600")
                    ui.label(f"Are you sure you want to delete student {student_id}? This will also delete all their course enrollments and grades.").classes("text-gray-600")
                    
                    def delete_student():
                        try:
                            # 1. Delete student
                            db.students.delete_one({"student_id": student_id})
                            # 2. Delete enrollments
                            db.enrollments.delete_many({"student_id": student_id})
                            # 3. Delete marks
                            db.marks.delete_many({"student_id": student_id})
                            
                            ui.notify("Student deleted successfully", type="warning")
                            confirm_dialog.close()
                            load_students_table()
                        except Exception as ex:
                            ui.notify(f"Delete failed: {ex}", type="negative")

                    with ui.row().classes("w-full justify-end gap-3 mt-4"):
                        ui.button("Cancel", on_click=confirm_dialog.close).props("flat")
                        ui.button("Delete", on_click=delete_student).props("color=red")

        def load_students_table():
            student_table_container.clear()
            try:
                students = list(db.students.find())
                rows = []
                for s in students:
                    adv_id = s.get("advisor_id")
                    adv_name = "-"
                    if adv_id:
                        adv_teacher = db.teachers.find_one({"teacher_id": adv_id})
                        if adv_teacher:
                            adv_name = adv_teacher.get("name", "-")
                    
                    rows.append({
                        "student_id": s["student_id"],
                        "name": s["name"],
                        "email": s["email"],
                        "department": s["department"],
                        "batch": s["batch"],
                        "semester": s["semester"],
                        "advisor_id": adv_id or "",
                        "advisor": f"{adv_id} - {adv_name}" if adv_id else "-"
                    })

                columns = [
                    {"name": "student_id", "label": "Student ID", "field": "student_id", "align": "left", "sortable": True},
                    {"name": "name", "label": "Name", "field": "name", "align": "left", "sortable": True},
                    {"name": "email", "label": "Email", "field": "email", "align": "left"},
                    {"name": "department", "label": "Department", "field": "department", "align": "center"},
                    {"name": "batch", "label": "Batch", "field": "batch", "align": "center"},
                    {"name": "semester", "label": "Semester", "field": "semester", "align": "center", "sortable": True},
                    {"name": "advisor", "label": "Advisor", "field": "advisor", "align": "left"},
                    {"name": "action", "label": "Actions", "field": "action", "align": "center"}
                ]
                with student_table_container:
                    with ui.table(columns=columns, rows=rows, row_key="student_id").classes("w-full") as table:
                        table.add_slot("body-cell-action", """
                            <q-td :props="props">
                                <q-btn flat round dense color="primary" icon="edit" @click="() => $parent.$emit('edit', props.row)" />
                                <q-btn flat round dense color="red" icon="delete" @click="() => $parent.$emit('delete', props.row.student_id)" />
                            </q-td>
                        """)
                    
                    table.on("edit", lambda e: open_edit_student_dialog(e.args))
                    table.on("delete", lambda e: confirm_delete_student(e.args))

            except Exception as e:
                with student_table_container:
                    ui.label(f"Error loading students: {e}").classes("text-red-500")

        # Tabs Layout
        with ui.tabs().classes("w-full") as tabs:
            teachers_tab = ui.tab("Teachers", icon="people")
            students_tab = ui.tab("Students", icon="school")

        with ui.tab_panels(tabs, value=teachers_tab).classes("w-full bg-transparent"):
            
            # Teachers Tab Panel
            with ui.tab_panel(teachers_tab).classes("p-0 gap-6 column"):
                
                # Register Teacher Card
                with ui.card().classes("w-full p-6 shadow border border-gray-100"):
                    ui.label("Register New Teacher").classes("text-xl font-bold mb-4")
                    
                    with ui.row().classes("w-full gap-4"):
                        t_id = ui.input("Teacher ID", placeholder="e.g. T002", value=suggest_next_id("T")).classes("flex-1")
                        t_name = ui.input("Full Name", placeholder="e.g. Dr. Jane").classes("flex-2")
                        t_email = ui.input("Email", placeholder="e.g. jane@example.com").classes("flex-2")
                        t_dept = ui.input("Department", placeholder="e.g. Computer Science").classes("flex-1")
                        t_pwd = ui.input("Password", password=True, password_toggle_button=True).classes("flex-2")

                    def register_teacher():
                        if not t_id.value or not t_name.value or not t_email.value or not t_dept.value or not t_pwd.value:
                            ui.notify("Please fill in all fields.", type="warning")
                            return

                        if db.teachers.find_one({"teacher_id": t_id.value}):
                            ui.notify("Teacher with this ID already exists.", type="negative")
                            return

                        try:
                            new_teacher = {
                                "teacher_id": t_id.value,
                                "name": t_name.value,
                                "email": t_email.value,
                                "department": t_dept.value,
                                "password_hash": hash_password(t_pwd.value)
                            }
                            db.teachers.insert_one(new_teacher)
                            ui.notify(f"Teacher {t_name.value} registered successfully!", type="positive")
                            
                            # Reset Form
                            t_name.value = ""
                            t_email.value = ""
                            t_dept.value = ""
                            t_pwd.value = ""
                            t_id.value = suggest_next_id("T")
                            
                            load_teachers_table()
                        except Exception as e:
                            ui.notify(f"Registration failed: {e}", type="negative")

                    ui.button("Register Teacher", icon="person_add", on_click=register_teacher).classes("mt-4").props("color=primary")

                # Teachers List Card
                with ui.card().classes("w-full p-6 shadow border border-gray-100"):
                    ui.label("Active Teachers").classes("text-xl font-bold mb-4")
                    teacher_table_container.classes("w-full")
                    load_teachers_table()

            # Students Tab Panel
            with ui.tab_panel(students_tab).classes("p-0 gap-6 column"):
                
                # Register Student Card
                with ui.card().classes("w-full p-6 shadow border border-gray-100"):
                    ui.label("Register New Student").classes("text-xl font-bold mb-4")
                    
                    with ui.row().classes("w-full gap-4"):
                        s_id = ui.input("Student ID", placeholder="e.g. S004", value=suggest_next_id("S")).classes("flex-1")
                        s_name = ui.input("Full Name", placeholder="e.g. John Doe").classes("flex-2")
                        s_email = ui.input("Email", placeholder="e.g. john@example.com").classes("flex-2")
                        s_dept = ui.input("Department", placeholder="e.g. Computer Science").classes("flex-1")

                    with ui.row().classes("w-full gap-4 mt-2"):
                        s_batch = ui.input("Batch", placeholder="e.g. Fall 2026").classes("flex-1")
                        s_sem = ui.number("Current Semester", value=1, min=1, max=8).classes("flex-1")
                        s_adv = ui.select(label="Select Advisor", options=get_advisor_options(), value="").classes("flex-2")
                        s_pwd = ui.input("Password", password=True, password_toggle_button=True).classes("flex-2")

                    def register_student():
                        if not s_id.value or not s_name.value or not s_email.value or not s_dept.value or not s_batch.value or not s_pwd.value:
                            ui.notify("Please fill in all fields.", type="warning")
                            return

                        if db.students.find_one({"student_id": s_id.value}):
                            ui.notify("Student with this ID already exists.", type="negative")
                            return

                        try:
                            new_student = {
                                "student_id": s_id.value,
                                "name": s_name.value,
                                "email": s_email.value,
                                "department": s_dept.value,
                                "batch": s_batch.value,
                                "semester": int(s_sem.value) if s_sem.value else 1,
                                "advisor_id": s_adv.value or None,
                                "password_hash": hash_password(s_pwd.value)
                            }
                            db.students.insert_one(new_student)
                            ui.notify(f"Student {s_name.value} registered successfully!", type="positive")
                            
                            # Reset Form
                            s_name.value = ""
                            s_email.value = ""
                            s_dept.value = ""
                            s_batch.value = ""
                            s_sem.value = 1
                            s_pwd.value = ""
                            s_adv.value = ""
                            s_id.value = suggest_next_id("S")
                            
                            load_students_table()
                        except Exception as e:
                            ui.notify(f"Registration failed: {e}", type="negative")

                    ui.button("Register Student", icon="person_add", on_click=register_student).classes("mt-4").props("color=primary")

                # Students List Card
                with ui.card().classes("w-full p-6 shadow border border-gray-100"):
                    ui.label("Registered Students").classes("text-xl font-bold mb-4")
                    student_table_container.classes("w-full")
                    load_students_table()
