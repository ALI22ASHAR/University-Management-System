from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.database.connection import db


@ui.page("/admin/datesheet")
def admin_datesheet():

    if not session.is_authenticated:
        ui.navigate.to("/login")
        return

    if session.role != "admin":
        ui.navigate.to("/")
        return

    create_layout()

    # ------------------------------------------------
    # Main Content
    # ------------------------------------------------

    content_area = ui.column().classes("w-full")

    def open_schedule_modal(off_id: str, exam_type: str, existing_data: dict | None = None):
        dlg = ui.dialog()
        e_date  = existing_data.get("date",       "")               if existing_data else ""
        e_time  = existing_data.get("time",       "09:00 - 12:00") if existing_data else "09:00 - 12:00"
        e_room  = existing_data.get("room",       "Exam Hall A")    if existing_data else "Exam Hall A"
        e_seats = existing_data.get("seat_range", "All Enrolled")   if existing_data else "All Enrolled"
        title_lbl = "Edit Exam Slot" if existing_data else "Schedule Exam Slot"

        with dlg, ui.card().classes("p-6 bg-white w-full max-w-md rounded-2xl gap-4"):
            ui.label(title_lbl).classes("text-lg font-bold text-slate-800")
            ui.label(f"Offering: {off_id}  |  Session: {exam_type}").classes(
                "text-xs font-semibold text-slate-400 uppercase tracking-wider"
            )
            ui.separator()

            date_input  = ui.input(label="Exam Date (YYYY-MM-DD)", value=e_date,
                                   placeholder="YYYY-MM-DD").classes("w-full").props("type=date")
            time_input  = ui.input(label="Time Window", value=e_time,
                                   placeholder="e.g. 09:00 - 12:00").classes("w-full")
            room_input  = ui.input(label="Room / Hall", value=e_room,
                                   placeholder="e.g. Exam Hall A").classes("w-full")
            seats_input = ui.input(label="Seating Plan", value=e_seats,
                                   placeholder="e.g. S001 - S020").classes("w-full")

            def save_slot():
                if not date_input.value or not time_input.value or not room_input.value:
                    ui.notify("Please fill Date, Time and Room.", type="warning")
                    return
                try:
                    db.datesheets.update_one(
                        {"offering_id": off_id, "exam_type": exam_type},
                        {"$set": {
                            "date":       date_input.value,
                            "time":       time_input.value,
                            "room":       room_input.value,
                            "seat_range": seats_input.value,
                        }},
                        upsert=True,
                    )
                    ui.notify(f"{exam_type} slot saved!", type="positive")
                    dlg.close()
                    load_schedules()
                except Exception as ex:
                    ui.notify(f"Save failed: {ex}", type="negative")

            with ui.row().classes("w-full justify-between mt-2"):
                ui.button("Cancel", on_click=dlg.close).props("flat")
                ui.button("Save Slot", icon="schedule", on_click=save_slot).props("color=indigo")

        dlg.open()

    def delete_schedule(off_id: str, exam_type: str):
        try:
            db.datesheets.delete_one({"offering_id": off_id, "exam_type": exam_type})
            ui.notify("Exam slot deleted.", type="warning")
            load_schedules()
        except Exception as ex:
            ui.notify(f"Delete failed: {ex}", type="negative")

    def load_schedules():
        content_area.clear()

        try:
            offerings = list(db.course_offerings.find())

            # Build slot lookup: {offering_id: {exam_type: slot_doc}}
            slot_lookup: dict[str, dict] = {}
            for o in offerings:
                oid = o["offering_id"]
                slots = list(db.datesheets.find({"offering_id": oid}))
                slot_lookup[oid] = {s["exam_type"]: s for s in slots}

            with content_area:
                with ui.card().classes("w-full p-6 bg-white shadow-md border border-slate-100 rounded-2xl"):
                    ui.label("Exam Schedules Catalog").classes("text-xl font-bold mb-4 text-slate-800")

                    if not offerings:
                        with ui.column().classes("items-center p-8"):
                            ui.icon("event_busy", size="md").classes("text-slate-300")
                            ui.label("No course offerings found.").classes("text-slate-400 font-bold mt-2")
                        return

                    # Header row
                    with ui.row().classes(
                        "w-full grid grid-cols-6 gap-2 px-4 py-2 bg-slate-50 rounded-xl "
                        "text-xs font-bold text-slate-500 uppercase tracking-wider mb-2"
                    ):
                        for hdr in ["Offering", "Course", "Session", "Date", "Room / Seat Plan", "Actions"]:
                            ui.label(hdr)

                    for o in offerings:
                        oid       = o["offering_id"]
                        course    = db.courses.find_one({"course_id": o["course_id"]}) or {}
                        cname     = course.get("course_name", "-")
                        c_label   = f"{o['course_id']} – {cname}"

                        for exam_session in ["Midterm", "Final"]:
                            slot = slot_lookup.get(oid, {}).get(exam_session)
                            scheduled = slot is not None
                            date_str  = slot.get("date", "—") if scheduled else "Not Scheduled"
                            room_str  = f"{slot.get('room','—')}  |  {slot.get('seat_range','—')}" if scheduled else "—"

                            # Capture loop vars for closures
                            _oid   = oid
                            _sess  = exam_session
                            _slot  = slot

                            with ui.row().classes(
                                "w-full grid grid-cols-6 gap-2 px-4 py-3 border border-slate-100 "
                                "hover:border-slate-200 rounded-xl mb-1 items-center bg-white"
                            ):
                                ui.label(oid).classes("text-xs font-mono text-slate-600 font-bold")
                                ui.label(c_label).classes("text-xs text-slate-700 font-medium")
                                ui.badge(exam_session,
                                         color="indigo" if exam_session == "Final" else "teal"
                                         ).classes("font-bold text-[10px] w-fit")

                                # Date badge
                                if scheduled:
                                    ui.badge(date_str, color="green").classes("text-[10px] font-bold w-fit")
                                else:
                                    ui.badge("Not Scheduled", color="grey").classes("text-[10px] font-bold w-fit")

                                ui.label(room_str).classes("text-xs text-slate-500 font-medium truncate")

                                with ui.row().classes("items-center gap-1"):
                                    ui.button(
                                        icon="edit",
                                        on_click=lambda _oid=_oid, _sess=_sess, _slot=_slot:
                                            open_schedule_modal(_oid, _sess, _slot)
                                    ).props("flat round dense color=indigo").tooltip("Schedule / Edit")
                                    if scheduled:
                                        ui.button(
                                            icon="delete",
                                            on_click=lambda _oid=_oid, _sess=_sess:
                                                delete_schedule(_oid, _sess)
                                        ).props("flat round dense color=red").tooltip("Remove Slot")

        except Exception as ex:
            with content_area:
                ui.label(f"Error loading exam schedules: {ex}").classes("text-red-500 font-bold p-4")

    with ui.column().classes("w-full p-8 gap-6 bg-slate-50 min-h-screen"):
        with ui.column().classes("gap-1 mb-2"):
            with ui.row().classes("items-center gap-3"):
                ui.icon("event_note", size="sm").classes("text-3xl text-indigo-500 animate-pulse")
                ui.label("Exam Datesheet Scheduling").classes("text-3xl font-extrabold text-slate-800 tracking-tight")
            ui.label(
                "Manage official midterm and final exam schedules, room assignments, and student seating plans."
            ).classes("text-slate-500 text-sm font-medium")

        content_area.classes("w-full")
        load_schedules()
