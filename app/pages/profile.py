from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.database.connection import db
from app.auth.services import AuthService


@ui.page("/profile")
def profile():

    # -----------------------------
    # Authentication check
    # -----------------------------

    if not session.is_authenticated:
        ui.navigate.to("/login")
        return

    # -----------------------------
    # Application Layout
    # -----------------------------

    create_layout()

    # -----------------------------
    # Main Content
    # -----------------------------

    with ui.column().classes("w-full p-8 gap-6 max-w-2xl mx-auto"):

        # Page Heading
        with ui.column().classes("gap-1"):
            ui.label("My Profile").classes("text-3xl font-bold")
            ui.label("Manage your account details and security settings.").classes("text-gray-500")

        # Load Profile Data from database
        user_id = session.user_id
        role = session.role

        name = "Unknown"
        email = "-"
        department = "-"
        extra_info = {}

        try:
            if role == "teacher":
                user = db.teachers.find_one({"teacher_id": user_id})
                if user:
                    name = user.get("name", "Teacher")
                    email = user.get("email", "-")
                    department = user.get("department", "-")
            elif role == "student":
                user = db.students.find_one({"student_id": user_id})
                if user:
                    name = user.get("name", "Student")
                    email = user.get("email", "-")
                    department = user.get("department", "-")
                    extra_info["Batch"] = user.get("batch", "-")
                    extra_info["Semester"] = str(user.get("semester", "-"))
        except Exception as e:
            ui.notify(f"Error retrieving user details: {e}", type="negative")

        # User Info Card
        with ui.card().classes("w-full p-6"):
            ui.label("Account Details").classes("text-xl font-semibold mb-4")
            
            with ui.column().classes("gap-3 w-full"):
                with ui.row().classes("w-full justify-between border-b pb-2"):
                    ui.label("User ID").classes("text-gray-500 font-medium")
                    ui.label(user_id).classes("font-semibold")

                with ui.row().classes("w-full justify-between border-b pb-2"):
                    ui.label("Role").classes("text-gray-500 font-medium")
                    ui.label(role.capitalize()).classes("font-semibold text-primary")

                with ui.row().classes("w-full justify-between border-b pb-2"):
                    ui.label("Name").classes("text-gray-500 font-medium")
                    ui.label(name).classes("font-semibold")

                with ui.row().classes("w-full justify-between border-b pb-2"):
                    ui.label("Email").classes("text-gray-500 font-medium")
                    ui.label(email).classes("font-semibold")

                with ui.row().classes("w-full justify-between border-b pb-2"):
                    ui.label("Department").classes("text-gray-500 font-medium")
                    ui.label(department).classes("font-semibold")

                for label, val in extra_info.items():
                    with ui.row().classes("w-full justify-between border-b pb-2"):
                        ui.label(label).classes("text-gray-500 font-medium")
                        ui.label(val).classes("font-semibold")

        # Change Password Card
        with ui.card().classes("w-full p-6 mt-4"):
            ui.label("Change Password").classes("text-xl font-semibold mb-4")

            current_password = ui.input(
                label="Current Password",
                password=True,
                password_toggle_button=True
            ).classes("w-full")

            new_password = ui.input(
                label="New Password",
                password=True,
                password_toggle_button=True
            ).classes("w-full")

            confirm_password = ui.input(
                label="Confirm New Password",
                password=True,
                password_toggle_button=True
            ).classes("w-full")

            def handle_change_password():
                # Frontend validations
                if not current_password.value or not new_password.value or not confirm_password.value:
                    ui.notify("Please fill in all fields.", type="warning")
                    return

                if new_password.value != confirm_password.value:
                    ui.notify("New passwords do not match.", type="negative")
                    return

                if len(new_password.value) < 6:
                    ui.notify("New password must be at least 6 characters long.", type="warning")
                    return

                try:
                    AuthService.change_password(
                        user_id=user_id,
                        role=role,
                        current_password=current_password.value,
                        new_password=new_password.value
                    )
                    ui.notify("Password changed successfully!", type="positive")
                    
                    # Clear fields
                    current_password.value = ""
                    new_password.value = ""
                    confirm_password.value = ""
                    
                except Exception as e:
                    detail = str(e)
                    if hasattr(e, "detail"):
                        detail = e.detail
                    ui.notify(f"Password update failed: {detail}", type="negative")

            ui.button(
                "Update Password",
                icon="lock",
                on_click=handle_change_password
            ).classes("w-full mt-4").props("color=primary")
