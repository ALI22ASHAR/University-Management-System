from datetime import date, datetime
from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.database.connection import db


@ui.page("/teacher/attendance")
def teacher_attendance():

    if not session.is_authenticated:
        ui.navigate.to("/login")
        return

    if session.role != "teacher":
        ui.navigate.to("/")
        return

    create_layout()

    teacher_id = session.user_id

    # Load course offerings taught by this teacher
    try:
        offerings = list(db.course_offerings.find({"teacher_id": teacher_id}))
        offering_options = {}
        for o in offerings:
            c_doc = db.courses.find_one({"course_id": o.get("course_id")}) or {}
            c_name = c_doc.get("course_name", o.get("course_id", ""))
            offering_options[o["offering_id"]] = f"{o['offering_id']} • {o.get('course_id')} - {c_name} (Sec {o.get('section', 'A')})"
    except Exception:
        offering_options = {}

    default_offering = list(offering_options.keys())[0] if offering_options else None

    with ui.column().classes("w-full p-8 gap-6 bg-slate-50 min-h-screen"):

        # Page Heading
        with ui.column().classes("gap-1 mb-2"):
            with ui.row().classes("items-center gap-3"):
                ui.icon("fact_check", size="sm").classes("text-3xl text-orange-500 animate-pulse")
                ui.label("Daily Attendance Management").classes("text-3xl font-extrabold text-slate-800 tracking-tight")
            ui.label("Mark daily student attendance and inspect day-by-day attendance history registers.").classes("text-slate-500 text-sm font-medium")

        # Tabs for Mark Attendance vs Daily History Register
        with ui.tabs().classes("w-full") as tabs:
            tab_mark = ui.tab("mark_tab", label="Mark Daily Attendance", icon="checklist")
            tab_history = ui.tab("history_tab", label="Daily Attendance Register & History", icon="history_edu")

        with ui.tab_panels(tabs, value="mark_tab").classes("w-full"):

            # ─────────────────────────────────────────────────────────────
            # TAB 1: MARK ATTENDANCE
            # ─────────────────────────────────────────────────────────────
            with ui.tab_panel("mark_tab"):
                with ui.card().classes("w-full p-6 bg-white shadow-md border border-slate-100 rounded-2xl mb-4"):
                    with ui.row().classes("w-full gap-5 wrap items-center justify-between"):
                        offering_select = ui.select(
                            label="Select Course Offering",
                            options=offering_options,
                            value=default_offering
                        ).classes("flex-2 min-w-[320px]").props("outlined dense")

                        date_input = ui.input(
                            label="Session Date",
                            value=date.today().strftime("%Y-%m-%d")
                        ).classes("flex-1 min-w-[180px]").props("outlined dense type=date")

                students_container = ui.column().classes("w-full gap-4")
                attendance_checkboxes: dict = {}

                def load_attendance_sheet():
                    students_container.clear()
                    attendance_checkboxes.clear()

                    off_id = offering_select.value
                    att_date = date_input.value

                    if not off_id or not att_date:
                        with students_container:
                            ui.label("Please select a course offering and date to view student checklist.").classes("text-gray-500 italic")
                        return

                    try:
                        enrollments = list(db.enrollments.find({
                            "offering_id": off_id,
                            "status": {"$nin": ["pending_advisor", "rejected"]}
                        }))
                        student_ids = [e["student_id"] for e in enrollments]

                        students_data = {s["student_id"]: s.get("name", "Unknown") for s in db.students.find({"student_id": {"$in": student_ids}})}

                        existing_records = list(db.attendance.find({
                            "offering_id": off_id,
                            "date": att_date
                        }))
                        present_students = {r["student_id"] for r in existing_records if r.get("status") == "present"}
                        has_existing = len(existing_records) > 0

                        with students_container:
                            if not enrollments:
                                with ui.card().classes("w-full p-8 items-center justify-center border-2 border-dashed border-slate-200 rounded-xl bg-white shadow-sm"):
                                    ui.icon("people_outline", size="md").classes("text-slate-300")
                                    ui.label("No active enrolled students in this offering.").classes("text-slate-400 font-bold mt-2")
                                return

                            with ui.card().classes("w-full p-6 bg-white shadow-md border border-slate-100 rounded-2xl"):
                                with ui.row().classes("w-full justify-between items-center mb-4 border-b pb-3"):
                                    with ui.column().classes("gap-0"):
                                        ui.label(f"Attendance Checklist — {att_date}").classes("text-xl font-bold text-slate-800")
                                        status_sub = "Existing record loaded (updates will overwrite)" if has_existing else "New session entry"
                                        ui.label(status_sub).classes(f"text-xs font-semibold {'text-orange-600' if has_existing else 'text-slate-400'}")
                                    
                                    with ui.row().classes("gap-2 items-center"):
                                        def mark_all(val: bool):
                                            for cb in attendance_checkboxes.values():
                                                cb.value = val

                                        ui.button("All Present", icon="done_all", on_click=lambda: mark_all(True)).props("flat dense color=green")
                                        ui.button("All Absent", icon="clear", on_click=lambda: mark_all(False)).props("flat dense color=red")

                                # Checklist Rows
                                with ui.row().classes("w-full font-bold text-slate-400 text-xs uppercase border-b border-slate-100 pb-2 mb-2"):
                                    ui.label("Roll # / Student ID").classes("w-32")
                                    ui.label("Student Name").classes("flex-1")
                                    ui.label("Present?").classes("w-28 text-center")

                                for student_id in sorted(student_ids):
                                    student_name = students_data.get(student_id, "Unknown")
                                    # If existing, default to DB value; otherwise default to True
                                    is_present = (student_id in present_students) if has_existing else True

                                    with ui.row().classes("w-full items-center py-2.5 border-b border-slate-50 last:border-0 hover:bg-slate-50/50 rounded-lg px-2"):
                                        ui.label(student_id).classes("w-32 text-xs font-mono font-bold text-slate-600")
                                        ui.label(student_name).classes("flex-1 text-sm text-slate-800 font-medium")

                                        with ui.row().classes("w-28 justify-center"):
                                            attendance_checkboxes[student_id] = ui.checkbox(value=is_present).props("dense color=orange")

                                def save_attendance():
                                    try:
                                        for st_id, checkbox in attendance_checkboxes.items():
                                            status_val = "present" if checkbox.value else "absent"
                                            db.attendance.update_one(
                                                {
                                                    "student_id": st_id,
                                                    "offering_id": off_id,
                                                    "date": att_date
                                                },
                                                {
                                                    "$set": {
                                                        "status": status_val,
                                                        "updated_at": datetime.now()
                                                    }
                                                },
                                                upsert=True
                                            )
                                        ui.notify(f"Attendance for {att_date} saved successfully!", type="positive")
                                        load_attendance_sheet()
                                    except Exception as ex:
                                        ui.notify(f"Save failed: {ex}", type="negative")

                                with ui.row().classes("w-full justify-between items-center mt-6 pt-4 border-t border-slate-100"):
                                    ui.label(f"Total Enrolled: {len(student_ids)} Students").classes("text-xs font-bold text-slate-400")
                                    ui.button("Save Daily Attendance", icon="save", on_click=save_attendance).classes("rounded-xl font-bold px-6").props("color=orange")

                    except Exception as e:
                        with students_container:
                            ui.label(f"Error loading attendance sheet: {e}").classes("text-red-500 font-bold")

                offering_select.on_value_change(load_attendance_sheet)
                date_input.on_value_change(load_attendance_sheet)
                load_attendance_sheet()

            # ─────────────────────────────────────────────────────────────
            # TAB 2: ATTENDANCE REGISTER & HISTORY
            # ─────────────────────────────────────────────────────────────
            with ui.tab_panel("history_tab"):
                with ui.card().classes("w-full p-6 bg-white shadow-md border border-slate-100 rounded-2xl mb-4"):
                    hist_offering_select = ui.select(
                        label="Select Course Offering to Inspect History",
                        options=offering_options,
                        value=default_offering
                    ).classes("w-full max-w-lg").props("outlined dense")

                history_container = ui.column().classes("w-full gap-4")

                def load_history_view():
                    history_container.clear()
                    off_id = hist_offering_select.value
                    if not off_id:
                        return

                    try:
                        # 1. Distinct dates for this offering
                        all_records = list(db.attendance.find({"offering_id": off_id}))
                        dates_set = sorted(list(set(r.get("date") for r in all_records if r.get("date"))), reverse=True)

                        enrollments = list(db.enrollments.find({
                            "offering_id": off_id,
                            "status": {"$nin": ["pending_advisor", "rejected"]}
                        }))
                        student_ids = [e["student_id"] for e in enrollments]
                        students_data = {s["student_id"]: s.get("name", "Unknown") for s in db.students.find({"student_id": {"$in": student_ids}})}

                        with history_container:
                            if not dates_set:
                                with ui.card().classes("w-full p-8 items-center justify-center border-2 border-dashed border-slate-200 rounded-xl bg-white shadow-sm"):
                                    ui.icon("event_busy", size="md").classes("text-slate-300")
                                    ui.label("No daily attendance sessions recorded yet for this course offering.").classes("text-slate-400 font-bold mt-2")
                                return

                            # Summary Stats Row
                            total_sessions = len(dates_set)
                            total_entries = len(all_records)
                            present_entries = sum(1 for r in all_records if r.get("status") == "present")
                            avg_pct = (present_entries / total_entries * 100) if total_entries > 0 else 0

                            with ui.row().classes("w-full gap-4 mb-2"):
                                with ui.card().classes("flex-1 p-4 bg-white border border-slate-100 rounded-xl shadow-sm"):
                                    ui.label("TOTAL SESSIONS HELD").classes("text-[10px] font-bold text-slate-400 tracking-wider")
                                    ui.label(str(total_sessions)).classes("text-2xl font-black text-slate-800")
                                with ui.card().classes("flex-1 p-4 bg-white border border-slate-100 rounded-xl shadow-sm"):
                                    ui.label("OVERALL ATTENDANCE RATE").classes("text-[10px] font-bold text-slate-400 tracking-wider")
                                    ui.label(f"{avg_pct:.1f}%").classes(f"text-2xl font-black {'text-emerald-600' if avg_pct >= 75 else 'text-red-500'}")
                                with ui.card().classes("flex-1 p-4 bg-white border border-slate-100 rounded-xl shadow-sm"):
                                    ui.label("ENROLLED CLASS STRENGTH").classes("text-[10px] font-bold text-slate-400 tracking-wider")
                                    ui.label(f"{len(student_ids)} Students").classes("text-2xl font-black text-indigo-600")

                            # Day by Day Sessions Table Card
                            with ui.card().classes("w-full p-6 bg-white shadow-md border border-slate-100 rounded-2xl"):
                                ui.label("Daily Class Sessions Log").classes("text-xl font-bold mb-4 text-slate-800")

                                with ui.row().classes("w-full grid grid-cols-5 gap-2 px-4 py-2 bg-slate-50 rounded-xl text-xs font-bold text-slate-500 uppercase tracking-wider mb-2"):
                                    ui.label("Session Date")
                                    ui.label("Present Count")
                                    ui.label("Absent Count")
                                    ui.label("Daily Attendance %")
                                    ui.label("Action")

                                for d in dates_set:
                                    day_records = [r for r in all_records if r.get("date") == d]
                                    p_count = sum(1 for r in day_records if r.get("status") == "present")
                                    a_count = sum(1 for r in day_records if r.get("status") == "absent")
                                    t_count = p_count + a_count
                                    pct = (p_count / t_count * 100) if t_count > 0 else 0

                                    _d = d
                                    _day_records = day_records

                                    with ui.row().classes("w-full grid grid-cols-5 gap-2 px-4 py-3 border border-slate-100 hover:border-slate-200 rounded-xl mb-1 items-center bg-white"):
                                        ui.label(d).classes("text-xs font-mono font-bold text-slate-800")
                                        ui.badge(f"{p_count} Present", color="green").classes("text-[10px] font-bold w-fit")
                                        ui.badge(f"{a_count} Absent", color="red" if a_count > 0 else "grey").classes("text-[10px] font-bold w-fit")
                                        ui.label(f"{pct:.0f}%").classes(f"text-xs font-black {'text-green-600' if pct >= 75 else 'text-red-500'}")

                                        def inspect_day(session_date=_d, recs=_day_records):
                                            dlg = ui.dialog()
                                            with dlg, ui.card().classes("p-6 bg-white w-full max-w-md rounded-2xl gap-3"):
                                                with ui.row().classes("w-full justify-between items-center border-b pb-2"):
                                                    ui.label(f"Class Attendance: {session_date}").classes("text-base font-bold text-slate-800")
                                                    ui.button(icon="close", on_click=dlg.close).props("flat round dense")

                                                for r in sorted(recs, key=lambda x: x.get("student_id", "")):
                                                    sid = r.get("student_id", "")
                                                    s_name = students_data.get(sid, "Unknown")
                                                    is_p = r.get("status") == "present"
                                                    with ui.row().classes("w-full justify-between items-center py-1.5 border-b border-slate-50 text-xs"):
                                                        ui.label(f"{sid} - {s_name}").classes("font-medium text-slate-700")
                                                        ui.badge("Present" if is_p else "Absent", color="green" if is_p else "red").classes("text-[10px] font-bold")

                                                ui.button("Close", on_click=dlg.close).props("flat").classes("mt-2 self-end")
                                            dlg.open()

                                        ui.button("Inspect Sheet", icon="visibility", on_click=inspect_day).props("flat dense color=primary").classes("w-fit text-xs")

                            # Per-Student Cumulative Attendance Breakdown
                            with ui.card().classes("w-full p-6 bg-white shadow-md border border-slate-100 rounded-2xl mt-4"):
                                ui.label("Student Cumulative Attendance Summary").classes("text-xl font-bold mb-4 text-slate-800")

                                with ui.row().classes("w-full grid grid-cols-5 gap-2 px-4 py-2 bg-slate-50 rounded-xl text-xs font-bold text-slate-500 uppercase tracking-wider mb-2"):
                                    ui.label("Student ID")
                                    ui.label("Student Name")
                                    ui.label("Attended / Total")
                                    ui.label("Percentage")
                                    ui.label("Status Flag")

                                for sid in sorted(student_ids):
                                    s_name = students_data.get(sid, "Unknown")
                                    s_present = sum(1 for r in all_records if r.get("student_id") == sid and r.get("status") == "present")
                                    s_total = total_sessions
                                    s_pct = (s_present / s_total * 100) if s_total > 0 else 100.0

                                    flag_label = "Good Standing" if s_pct >= 75 else "Warning (<75%)" if s_pct >= 60 else "Debarred (<60%)"
                                    flag_color = "green" if s_pct >= 75 else "orange" if s_pct >= 60 else "red"

                                    with ui.row().classes("w-full grid grid-cols-5 gap-2 px-4 py-2.5 border border-slate-100 hover:border-slate-200 rounded-xl mb-1 items-center bg-white"):
                                        ui.label(sid).classes("text-xs font-mono font-bold text-slate-700")
                                        ui.label(s_name).classes("text-xs text-slate-800 font-medium")
                                        ui.label(f"{s_present} / {s_total} classes").classes("text-xs text-slate-500")
                                        ui.label(f"{s_pct:.1f}%").classes(f"text-xs font-black text-{flag_color}-600")
                                        ui.badge(flag_label, color=flag_color).classes("text-[10px] font-bold w-fit")

                    except Exception as e:
                        with history_container:
                            ui.label(f"Error loading attendance history: {e}").classes("text-red-500 font-bold")

                hist_offering_select.on_value_change(load_history_view)
                load_history_view()
