from datetime import date
from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.database.connection import db


@ui.page("/admin/attendance")
def admin_attendance():

    if not session.is_authenticated:
        ui.navigate.to("/login")
        return

    if session.role != "admin":
        ui.navigate.to("/")
        return

    create_layout()

    # ─────────────────────────────────────────────────────────────
    # Load Initial Offerings and Departments
    # ─────────────────────────────────────────────────────────────
    try:
        all_offerings = list(db.course_offerings.find())
        offering_map = {o["offering_id"]: o for o in all_offerings}
        
        all_courses = {c["course_id"]: c for c in db.courses.find()}
        all_teachers = {t["teacher_id"]: t for t in db.teachers.find()}
        all_students = {s["student_id"]: s for s in db.students.find()}
        
        departments = sorted(list(set(c.get("department", "Computer Science") for c in all_courses.values())))
        if not departments:
            departments = ["Computer Science", "Electrical Engineering", "Business"]
    except Exception:
        all_offerings = []
        offering_map = {}
        all_courses = {}
        all_teachers = {}
        all_students = {}
        departments = ["All"]

    offering_filter_opts = {"all": "All Course Offerings"}
    for oid, o in offering_map.items():
        cname = all_courses.get(o.get("course_id"), {}).get("course_name", o.get("course_id", ""))
        tname = all_teachers.get(o.get("teacher_id"), {}).get("name", "Unknown")
        offering_filter_opts[oid] = f"{oid} • {o.get('course_id')} ({cname}) - Prof. {tname}"

    with ui.column().classes("w-full p-8 gap-6 bg-slate-50 min-h-screen"):

        # Page Heading
        with ui.column().classes("gap-1 mb-2"):
            with ui.row().classes("items-center justify-between w-full"):
                with ui.row().classes("items-center gap-3"):
                    ui.icon("event_available", size="sm").classes("text-3xl text-indigo-500 animate-pulse")
                    ui.label("Daily Attendance Operations & Register").classes("text-3xl font-extrabold text-slate-800 tracking-tight")
                
                ui.button(
                    "Compliance Defaulters Monitor", icon="warning",
                    on_click=lambda: ui.navigate.to("/admin/compliance")
                ).props("color=orange outline").classes("font-bold")
            
            ui.label("Campus-wide daily attendance logs, session registers, and class-by-class audit inspection.").classes("text-slate-500 text-sm font-medium")

        # KPI Summary Cards
        try:
            total_records = db.attendance.count_documents({})
            present_records = db.attendance.count_documents({"status": "present"})
            overall_pct = (present_records / total_records * 100) if total_records > 0 else 100.0
            
            # Distinct dates
            total_sessions_count = len(list(db.attendance.distinct("date")))
            active_offerings_with_att = len(list(db.attendance.distinct("offering_id")))
        except Exception:
            total_records = 0
            overall_pct = 0.0
            total_sessions_count = 0
            active_offerings_with_att = 0

        with ui.row().classes("w-full gap-5 wrap"):
            def stat_card(label: str, value: str, icon: str, color: str):
                with ui.card().classes(
                    f"flex-1 min-w-[200px] p-5 border-l-4 border-{color}-500 bg-white shadow-md rounded-r-2xl"
                ):
                    with ui.row().classes("w-full items-center justify-between"):
                        with ui.column().classes("gap-1"):
                            ui.label(label).classes("text-[10px] font-bold text-slate-400 uppercase tracking-wider")
                            ui.label(value).classes("text-2xl font-black text-slate-800")
                        ui.icon(icon, size="md").classes(f"text-2xl text-{color}-500 bg-{color}-50 p-2 rounded-xl")

            stat_card("Total Sessions Logged", str(total_sessions_count), "calendar_month", "indigo")
            stat_card("Active Offerings Recorded", str(active_offerings_with_att), "class", "indigo")
            stat_card("University Attendance Rate", f"{overall_pct:.1f}%", "analytics", "emerald" if overall_pct >= 75 else "red")
            stat_card("Total Check-ins Logged", str(total_records), "check_circle", "indigo")

        # Filters Card
        with ui.card().classes("w-full p-6 bg-white shadow-md border border-slate-100 rounded-2xl"):
            ui.label("Filter Daily Attendance Logs").classes("text-base font-bold text-slate-800 mb-3")
            with ui.row().classes("w-full gap-4 wrap items-center"):
                offering_filter = ui.select(
                    label="Course Offering",
                    options=offering_filter_opts,
                    value="all"
                ).classes("flex-2 min-w-[300px]").props("outlined dense")

                date_filter = ui.input(
                    label="Session Date (Optional)",
                    placeholder="YYYY-MM-DD"
                ).classes("flex-1 min-w-[180px]").props("outlined dense type=date clearable")

                ui.button("Reset Filters", icon="refresh", on_click=lambda: (
                    setattr(offering_filter, "value", "all"),
                    setattr(date_filter, "value", None),
                    load_admin_attendance_data()
                )).props("flat dense color=primary").classes("self-center")

        # Main Log Container
        log_container = ui.column().classes("w-full gap-4")

        def inspect_session_modal(off_id: str, session_date: str):
            records = list(db.attendance.find({"offering_id": off_id, "date": session_date}))
            offering = offering_map.get(off_id, {})
            c_doc = all_courses.get(offering.get("course_id"), {})
            c_name = c_doc.get("course_name", offering.get("course_id", "-"))
            t_name = all_teachers.get(offering.get("teacher_id"), {}).get("name", "Unknown")

            dlg = ui.dialog()
            with dlg, ui.card().classes("p-6 bg-white w-full max-w-lg rounded-2xl gap-4"):
                with ui.row().classes("w-full justify-between items-center border-b pb-3"):
                    with ui.column().classes("gap-0"):
                        ui.label(f"Daily Attendance: {session_date}").classes("text-lg font-bold text-slate-800")
                        ui.label(f"{off_id} • {offering.get('course_id')} - {c_name} (Sec {offering.get('section','A')})").classes("text-xs text-slate-500 font-semibold")
                        ui.label(f"Instructor: Prof. {t_name}").classes("text-[11px] text-indigo-600 font-bold")
                    ui.button(icon="close", on_click=dlg.close).props("flat round dense")

                p_count = sum(1 for r in records if r.get("status") == "present")
                a_count = sum(1 for r in records if r.get("status") == "absent")
                t_count = len(records)
                rate = (p_count / t_count * 100) if t_count > 0 else 0

                with ui.row().classes("w-full justify-between bg-slate-50 p-3 rounded-xl text-xs font-bold"):
                    ui.label(f"Total Enrolled: {t_count}")
                    ui.label(f"Present: {p_count}").classes("text-emerald-700")
                    ui.label(f"Absent: {a_count}").classes("text-red-600")
                    ui.label(f"Rate: {rate:.0f}%").classes("text-indigo-700")

                with ui.column().classes("w-full gap-1 max-h-72 overflow-y-auto mt-2"):
                    for r in sorted(records, key=lambda x: x.get("student_id", "")):
                        sid = r.get("student_id", "")
                        s_name = all_students.get(sid, {}).get("name", "Unknown")
                        is_p = r.get("status") == "present"

                        with ui.row().classes("w-full justify-between items-center py-2 px-2 border-b border-slate-100 text-xs"):
                            with ui.row().classes("items-center gap-2"):
                                ui.icon("person", size="xs").classes("text-slate-400")
                                ui.label(f"{sid} • {s_name}").classes("font-semibold text-slate-700")
                            ui.badge("Present" if is_p else "Absent", color="green" if is_p else "red").classes("text-[10px] font-bold")

                ui.button("Close Window", on_click=dlg.close).props("flat").classes("self-end mt-2")
            dlg.open()

        def load_admin_attendance_data():
            log_container.clear()

            # Build query
            query = {}
            if offering_filter.value and offering_filter.value != "all":
                query["offering_id"] = offering_filter.value
            if date_filter.value:
                query["date"] = date_filter.value

            try:
                records = list(db.attendance.find(query))

                # Group by (offering_id, date)
                grouped: dict = {}
                for r in records:
                    key = (r.get("offering_id"), r.get("date"))
                    grouped.setdefault(key, []).append(r)

                # Sort keys by date desc
                sorted_keys = sorted(grouped.keys(), key=lambda k: (k[1] or "", k[0] or ""), reverse=True)

                with log_container:
                    if not sorted_keys:
                        with ui.card().classes("w-full p-8 items-center justify-center border-2 border-dashed border-slate-200 rounded-xl bg-white shadow-sm"):
                            ui.icon("search_off", size="md").classes("text-slate-300")
                            ui.label("No daily attendance records match the selected filters.").classes("text-slate-400 font-bold mt-2")
                        return

                    with ui.card().classes("w-full p-6 bg-white shadow-md border border-slate-100 rounded-2xl"):
                        ui.label(f"Daily Attendance Sessions ({len(sorted_keys)} Sessions Recorded)").classes("text-xl font-bold mb-4 text-slate-800")

                        # Table Header
                        with ui.row().classes("w-full grid grid-cols-6 gap-2 px-4 py-2 bg-slate-50 rounded-xl text-xs font-bold text-slate-500 uppercase tracking-wider mb-2"):
                            ui.label("Session Date")
                            ui.label("Course Offering")
                            ui.label("Teacher Instructor")
                            ui.label("Present / Enrolled")
                            ui.label("Session Rate")
                            ui.label("Actions")

                        for (off_id, s_date) in sorted_keys:
                            if not off_id or not s_date:
                                continue

                            recs = grouped[(off_id, s_date)]
                            p_cnt = sum(1 for r in recs if r.get("status") == "present")
                            t_cnt = len(recs)
                            pct = (p_cnt / t_cnt * 100) if t_cnt > 0 else 0

                            offering = offering_map.get(off_id, {})
                            c_doc = all_courses.get(offering.get("course_id"), {})
                            c_name = c_doc.get("course_name", offering.get("course_id", "-"))
                            t_doc = all_teachers.get(offering.get("teacher_id"), {})
                            t_name = t_doc.get("name", "Unknown")

                            _oid = off_id
                            _sdate = s_date

                            with ui.row().classes("w-full grid grid-cols-6 gap-2 px-4 py-3 border border-slate-100 hover:border-slate-200 rounded-xl mb-1 items-center bg-white"):
                                ui.label(s_date).classes("text-xs font-mono font-bold text-slate-800")
                                
                                with ui.column().classes("gap-0"):
                                    ui.label(off_id).classes("text-xs font-mono font-bold text-indigo-600")
                                    ui.label(f"{offering.get('course_id', '')} - {c_name}").classes("text-[10px] text-slate-400 truncate")

                                ui.label(f"Prof. {t_name}").classes("text-xs text-slate-700 font-medium")
                                
                                ui.label(f"{p_cnt} / {t_cnt} Present").classes("text-xs font-bold text-slate-600")
                                
                                ui.badge(f"{pct:.0f}%", color="green" if pct >= 75 else "orange" if pct >= 60 else "red").classes("text-[10px] font-bold w-fit")

                                ui.button(
                                    "Inspect Sheet", icon="visibility",
                                    on_click=lambda oid=_oid, dt=_sdate: inspect_session_modal(oid, dt)
                                ).props("flat dense color=primary").classes("w-fit text-xs").tooltip("Inspect full student checklist for this day")

            except Exception as e:
                with log_container:
                    ui.label(f"Error loading attendance log: {e}").classes("text-red-500 font-bold")

        offering_filter.on_value_change(load_admin_attendance_data)
        date_filter.on_value_change(load_admin_attendance_data)
        load_admin_attendance_data()
