from nicegui import ui
from fastapi import HTTPException, Request
from app.auth.services import AuthService
from app.ui.session import session


@ui.page("/login")
def login_page(request: Request):
    target_role = request.query_params.get("role") or ""
    portal_name = "University"
    portal_color = "primary"
    portal_icon = "school"
    accent_class = "text-indigo-400"
    
    if target_role == "teacher":
        portal_name = "Teacher Portal"
        portal_color = "warning"
        portal_icon = "school"
        accent_class = "text-orange-400"
    elif target_role == "student":
        portal_name = "Student Portal"
        portal_color = "positive"
        portal_icon = "person"
        accent_class = "text-emerald-400"
    elif target_role == "admin":
        portal_name = "Admin Portal"
        portal_color = "primary"
        portal_icon = "admin_panel_settings"
        accent_class = "text-indigo-400"

    # Setup Google Font Outfit
    ui.add_head_html('<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">')
    ui.add_head_html('<style>body { font-family: "Outfit", sans-serif; }</style>')

    with ui.column().classes(
        "w-full min-h-screen items-center justify-center bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-950 p-8 relative overflow-hidden"
    ):
        # Glow highlights
        ui.html('<div class="absolute top-[-10%] w-[300px] h-[300px] rounded-full bg-indigo-500/10 blur-[80px] pointer-events-none"></div>')

        # Back navigation
        with ui.row().classes("absolute top-8 left-8 cursor-pointer items-center gap-1 text-slate-400 hover:text-white transition-colors duration-200"):
            ui.icon("arrow_back")
            ui.label("Back to Home").classes("text-sm font-semibold").on("click", lambda: ui.navigate.to("/"))

        # Portal Header
        with ui.column().classes("items-center gap-1 mb-8 text-center"):
            ui.icon(portal_icon, size="lg").classes(f"{accent_class} mb-2 text-5xl animate-pulse")
            ui.label("University Management System").classes(
                "text-2xl font-extrabold text-white tracking-tight"
            )
            ui.label(
                f"Sign in to {portal_name}" if target_role else "Sign in to continue"
            ).classes(
                "text-slate-400 text-sm font-medium"
            )

        # Login Form Card
        with ui.card().classes("w-[380px] p-8 border border-slate-800/80 bg-slate-900/40 backdrop-blur-md shadow-2xl rounded-2xl"):

            ui.label(
                f"{portal_name} Login" if target_role else "Login"
            ).classes(
                "text-xl font-bold mb-6 text-white tracking-tight"
            )

            user_id = ui.input(
                label="User ID"
            ).classes("w-full mb-4").props("dark label-color=indigo-200 input-class=text-white")

            password = ui.input(
                label="Password",
                password=True,
                password_toggle_button=True
            ).classes("w-full mb-6").props("dark label-color=indigo-200 input-class=text-white")

            error_label = ui.label().classes(
                "text-red-400 text-sm font-medium mb-2 text-center w-full"
            )

            def login():
                if not user_id.value or not password.value:
                    error_label.text = "Please enter User ID and password."
                    return

                try:
                    # Authentication
                    token = AuthService.login(user_id.value, password.value)

                    from jose import jwt
                    payload = jwt.get_unverified_claims(token)

                    logged_in_user_id = payload.get("sub")
                    role = payload.get("role")

                    if not logged_in_user_id or not role:
                        error_label.text = "Invalid authentication response."
                        return

                    # Role enforcement
                    if target_role and role != target_role:
                        error_label.text = f"Access denied. This login form is restricted to {portal_name} credentials."
                        return

                    session.login(
                        access_token=token,
                        user_id=logged_in_user_id,
                        role=role
                    )

                    ui.notify("Login successful", type="positive")

                    # Navigation
                    if role == "teacher":
                        ui.navigate.to("/teacher/dashboard")
                    elif role == "student":
                        ui.navigate.to("/student/dashboard")
                    elif role == "admin":
                        ui.navigate.to("/admin/dashboard")
                    else:
                        error_label.text = "Unknown user role."

                except HTTPException as e:
                    error_label.text = e.detail
                except Exception as e:
                    error_label.text = f"Login failed: {e}"

            # Login Button
            btn_color = "warning" if target_role == "teacher" else "positive" if target_role == "student" else "primary"
            btn_class = "w-full py-2.5 rounded-xl font-bold mt-4 transition-all duration-300 transform hover:scale-[1.01]"
            if target_role == "teacher":
                btn_class += " bg-orange-400 text-slate-950 hover:bg-orange-350"
            elif target_role == "student":
                btn_class += " bg-emerald-400 text-slate-950 hover:bg-emerald-350"
            else:
                btn_class += " bg-indigo-500 text-white hover:bg-indigo-450"

            ui.button(
                "Login",
                on_click=login
            ).classes(btn_class).props(f"color={btn_color}")