from nicegui import ui


@ui.page("/")
def home():
    # Load Google Font Outfit and apply globally
    ui.add_head_html('<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">')
    ui.add_head_html('<style>body { font-family: "Outfit", sans-serif; }</style>')

    # Main page container with a rich dark gradient
    with ui.column().classes(
        "w-full min-h-screen items-center justify-center bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-950 p-8 relative overflow-hidden"
    ):
        # Decorative glow elements
        ui.html('<div class="absolute top-[-20%] left-[-10%] w-[500px] h-[500px] rounded-full bg-blue-500/10 blur-[120px] pointer-events-none"></div>')
        ui.html('<div class="absolute bottom-[-20%] right-[-10%] w-[500px] h-[500px] rounded-full bg-indigo-500/10 blur-[120px] pointer-events-none"></div>')

        # Application Title & Subtitle
        with ui.column().classes("items-center gap-2 mb-10 z-10 text-center"):
            ui.icon("school", size="lg").classes("text-6xl text-indigo-400 mb-2 animate-bounce")
            ui.label("University Management System").classes(
                "text-5xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-white via-indigo-100 to-indigo-300 tracking-tight"
            )
            ui.label("A unified academic portal for teachers, students, and administrators").classes(
                "text-lg text-indigo-200/75 font-medium max-w-xl"
            )

        # Login cards container
        with ui.row().classes(
            "gap-8 mt-4 wrap justify-center z-10"
        ):

            # Teacher Card
            with ui.card().classes(
                "w-80 p-8 border border-slate-800/80 bg-slate-900/50 backdrop-blur-lg shadow-2xl hover:shadow-orange-500/10 hover:-translate-y-2 hover:border-orange-500/50 transition-all duration-300 rounded-2xl flex flex-col justify-between h-[380px]"
            ):
                with ui.column().classes("gap-0"):
                    ui.icon("school").classes("text-5xl text-orange-400 mb-4")
                    ui.label("Teacher Portal").classes("text-2xl font-bold text-white tracking-tight")
                    ui.label("Manage course offerings, design student assessments, and submit grades.").classes(
                        "text-slate-400 mt-3 text-sm leading-relaxed"
                    )

                ui.button(
                    "Teacher Login",
                    on_click=lambda: ui.navigate.to("/login?role=teacher")
                ).classes(
                    "w-full py-2.5 rounded-xl font-bold text-slate-900 bg-orange-400 hover:bg-orange-350 transition-all duration-300 transform hover:scale-[1.02]"
                ).props("color=warning")

            # Student Card
            with ui.card().classes(
                "w-80 p-8 border border-slate-800/80 bg-slate-900/50 backdrop-blur-lg shadow-2xl hover:shadow-emerald-500/10 hover:-translate-y-2 hover:border-emerald-500/50 transition-all duration-300 rounded-2xl flex flex-col justify-between h-[380px]"
            ):
                with ui.column().classes("gap-0"):
                    ui.icon("person").classes("text-5xl text-emerald-400 mb-4")
                    ui.label("Student Portal").classes("text-2xl font-bold text-white tracking-tight")
                    ui.label("Check course enrollments, track exam grades, view GPA reports and academic progress.").classes(
                        "text-slate-400 mt-3 text-sm leading-relaxed"
                    )

                ui.button(
                    "Student Login",
                    on_click=lambda: ui.navigate.to("/login?role=student")
                ).classes(
                    "w-full py-2.5 rounded-xl font-bold text-slate-900 bg-emerald-400 hover:bg-emerald-350 transition-all duration-300 transform hover:scale-[1.02]"
                ).props("color=positive")

            # Admin Card
            with ui.card().classes(
                "w-80 p-8 border border-slate-800/80 bg-slate-900/50 backdrop-blur-lg shadow-2xl hover:shadow-indigo-500/10 hover:-translate-y-2 hover:border-indigo-500/50 transition-all duration-300 rounded-2xl flex flex-col justify-between h-[380px]"
            ):
                with ui.column().classes("gap-0"):
                    ui.icon("admin_panel_settings").classes("text-5xl text-indigo-400 mb-4")
                    ui.label("Admin Portal").classes("text-2xl font-bold text-white tracking-tight")
                    ui.label("Create users, manage course catalog, configure sections, and approve finalized results.").classes(
                        "text-slate-400 mt-3 text-sm leading-relaxed"
                    )

                ui.button(
                    "Admin Login",
                    on_click=lambda: ui.navigate.to("/login?role=admin")
                ).classes(
                    "w-full py-2.5 rounded-xl font-bold text-white bg-indigo-500 hover:bg-indigo-450 transition-all duration-300 transform hover:scale-[1.02]"
                ).props("color=primary")