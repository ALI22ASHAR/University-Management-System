from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.database.connection import db


@ui.page("/student/datesheet")
def student_datesheet():

    if not session.is_authenticated:
        ui.navigate.to("/login")
        return

    if session.role != "student":
        ui.navigate.to("/")
        return

    create_layout()

    student_id = session.user_id

    def load_datesheet():
        content.clear()

        try:
            # Active enrollments for this student
            enrollments = list(db.enrollments.find({
                "student_id": student_id,
                "status": {"$nin": ["pending_advisor", "rejected"]}
            }))
            offering_ids = [e.get("offering_id") for e in enrollments if e.get("offering_id")]

            # All datesheet slots for those offerings sorted by date
            slots = list(
                db.datesheets.find({"offering_id": {"$in": offering_ids}}).sort("date", 1)
            ) if offering_ids else []

            with content:
                if not slots:
                    with ui.card().classes(
                        "w-full p-8 items-center justify-center border-2 "
                        "border-dashed border-slate-200 rounded-xl bg-white shadow-sm"
                    ):
                        ui.icon("event_busy", size="md").classes("text-slate-300")
                        ui.label("No exams scheduled yet.").classes("text-slate-400 font-bold mt-2")
                        ui.label(
                            "Your exam slots, rooms, and seat assignments will appear here once published by admin."
                        ).classes("text-xs text-slate-400 text-center font-medium mt-1")
                    return

                with ui.card().classes("w-full p-6 bg-white shadow-md border border-slate-100 rounded-2xl"):
                    ui.label("My Exam Datesheet & Seating Plan") \
                        .classes("text-xl font-bold mb-2 text-slate-800")
                    ui.label(
                        "Scheduled midterm and final exams across your registered courses."
                    ).classes("text-xs text-slate-400 font-medium mb-5")

                    # Header row
                    with ui.row().classes(
                        "w-full grid grid-cols-5 gap-3 px-4 py-2 bg-slate-50 rounded-xl "
                        "text-xs font-bold text-slate-500 uppercase tracking-wider mb-2"
                    ):
                        for h in ["Course", "Session", "Date", "Time", "Room & Seat Allocation"]:
                            ui.label(h)

                    session_color = {"Midterm": "teal", "Final": "indigo"}

                    for slot in slots:
                        off_id   = slot["offering_id"]
                        offering = db.course_offerings.find_one({"offering_id": off_id}) or {}
                        c_id     = offering.get("course_id", off_id)
                        c_doc    = db.courses.find_one({"course_id": c_id}) or {}
                        c_name   = c_doc.get("course_name", c_id)

                        exam_type = slot.get("exam_type", "—")
                        badge_color = session_color.get(exam_type, "grey")

                        with ui.row().classes(
                            "w-full grid grid-cols-5 gap-3 px-4 py-3 border border-slate-100 "
                            "hover:border-slate-200 rounded-xl mb-1 items-center bg-white"
                        ):
                            with ui.column().classes("gap-0"):
                                ui.label(c_id).classes("text-xs font-mono font-bold text-slate-700")
                                ui.label(c_name).classes("text-[10px] text-slate-400 font-medium")

                            ui.badge(exam_type, color=badge_color).classes("text-[10px] font-bold w-fit")

                            ui.label(slot.get("date", "—")).classes(
                                "text-sm font-bold text-green-700 bg-green-50 "
                                "px-2 py-0.5 rounded-lg w-fit text-center"
                            )
                            ui.label(slot.get("time", "—")).classes("text-xs text-slate-600 font-medium")

                            with ui.column().classes("gap-0.5"):
                                ui.label(slot.get("room", "—")).classes("text-xs font-bold text-slate-700")
                                ui.label(
                                    f"Seats: {slot.get('seat_range','—')}"
                                ).classes("text-[10px] text-slate-400 font-medium")

        except Exception as ex:
            with content:
                ui.label(f"Error loading datesheet: {ex}").classes("text-red-500 font-bold p-4")

    with ui.column().classes("w-full p-8 gap-6 bg-slate-50 min-h-screen"):
        with ui.column().classes("gap-1 mb-2"):
            with ui.row().classes("items-center gap-3"):
                ui.icon("date_range", size="sm").classes("text-3xl text-indigo-500 animate-pulse")
                ui.label("Exam Datesheet & Seating Plan") \
                    .classes("text-3xl font-extrabold text-slate-800 tracking-tight")
            ui.label(
                "View your midterm and final exam schedule, room assignments, and seating plan."
            ).classes("text-slate-500 text-sm font-medium")

        content = ui.column().classes("w-full")
        load_datesheet()
