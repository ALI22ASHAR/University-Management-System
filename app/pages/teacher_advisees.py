from bson import ObjectId
from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.database.connection import db


@ui.page("/teacher/advisees")
def teacher_advisees():

    # -----------------------------
    # Authentication check
    # -----------------------------

    if not session.is_authenticated:
        ui.navigate.to("/login")
        return

    if session.role != "teacher":
        ui.navigate.to("/")
        return

    # -----------------------------
    # Application Layout
    # -----------------------------

    create_layout()

    # -----------------------------
    # Main Content
    # -----------------------------

    teacher_id = session.user_id
    table_container = ui.column().classes("w-full")

    # Counselor Notes Dialog
    notes_dialog = ui.dialog().classes("w-full max-w-xl")
    notes_content = ui.column().classes("p-6 bg-white w-full rounded-2xl gap-4")

    def open_notes_dialog(student_id, student_name):
        notes_content.clear()
        notes_dialog.open()
        
        with notes_dialog:
            with notes_content:
                ui.label(f"Advising Notes: {student_id} - {student_name}").classes("text-xl font-bold text-slate-800")
                ui.separator()
                
                # Notes history container
                history_container = ui.column().classes("w-full gap-2 max-h-60 overflow-y-auto")
                
                def load_notes_history():
                    history_container.clear()
                    try:
                        notes_list = list(db.advising_notes.find({"student_id": student_id}).sort("date", -1))
                        with history_container:
                            if not notes_list:
                                ui.label("No previous advising logs found.").classes("text-xs text-gray-400 italic p-2")
                            else:
                                for note in notes_list:
                                    with ui.card().classes("w-full p-4 bg-slate-50 border border-slate-100 shadow-sm rounded-xl"):
                                        ui.label(note.get("notes", "")).classes("text-xs text-slate-700 font-medium")
                                        ui.label(f"Logged on: {note.get('date', '')}").classes("text-[9px] text-slate-400 font-extrabold uppercase mt-1")
                    except Exception as ex:
                        with history_container:
                            ui.label(f"Failed to load logs: {ex}").classes("text-red-500 text-xs")

                load_notes_history()
                
                # New note input
                new_note_input = ui.textarea("Add New Note", placeholder="Type counseling notes here...").classes("w-full")
                
                def save_note():
                    if not new_note_input.value:
                        ui.notify("Note content cannot be empty.", type="warning")
                        return
                    try:
                        from datetime import datetime
                        db.advising_notes.insert_one({
                            "student_id": student_id,
                            "teacher_id": teacher_id,
                            "date": datetime.utcnow().strftime("%Y-%m-%d %H:%M"),
                            "notes": new_note_input.value
                        })
                        ui.notify("Advising note logged successfully!", type="positive")
                        new_note_input.value = ""
                        load_notes_history()
                    except Exception as ex:
                        ui.notify(f"Failed to log note: {ex}", type="negative")

                with ui.row().classes("w-full justify-between items-center mt-2"):
                    ui.button("Close", on_click=notes_dialog.close).props("flat")
                    ui.button("Add Log Entry", icon="save", on_click=save_note).props("color=primary")

    def approve_enrollment(enrollment_id):
        try:
            query = {}
            try:
                query = {"$or": [{"_id": ObjectId(enrollment_id)}, {"enrollment_id": enrollment_id}]}
            except Exception:
                query = {"$or": [{"_id": enrollment_id}, {"enrollment_id": enrollment_id}]}

            db.enrollments.update_one(
                query,
                {"$set": {"status": "approved"}}
            )
            ui.notify("Course registration approved! Student is now enrolled.", type="positive")
            load_advisees_data()
        except Exception as e:
            ui.notify(f"Approval failed: {e}", type="negative")

    def reject_enrollment(enrollment_id):
        try:
            query = {}
            try:
                query = {"$or": [{"_id": ObjectId(enrollment_id)}, {"enrollment_id": enrollment_id}]}
            except Exception:
                query = {"$or": [{"_id": enrollment_id}, {"enrollment_id": enrollment_id}]}

            # Delete or mark rejected
            res = db.enrollments.delete_one(query)
            if res.deleted_count == 0:
                db.enrollments.update_one(query, {"$set": {"status": "rejected"}})
            ui.notify("Course registration declined and removed.", type="warning")
            load_advisees_data()
        except Exception as e:
            ui.notify(f"Rejection failed: {e}", type="negative")

    def load_advisees_data():
        table_container.clear()
        
        try:
            # 1. Fetch advisees assigned to this teacher
            advisees = list(db.students.find({"advisor_id": teacher_id}))
            advisee_ids = [s["student_id"] for s in advisees]

            if not advisees:
                with table_container:
                    with ui.card().classes("w-full p-8 items-center justify-center shadow border border-gray-100 rounded-2xl"):
                        ui.icon("supervisor_account", size="lg").classes("text-gray-300")
                        ui.label("No advisees assigned to you yet.").classes("text-lg font-semibold text-gray-500 mt-2")
                return

            # 2. Fetch pending registration requests for these advisees
            pending_enrollments = list(db.enrollments.find({
                "student_id": {"$in": advisee_ids},
                "status": "pending_advisor"
            }))

            # Render summary card
            with table_container:
                # Overview Card
                with ui.card().classes("w-full p-6 mb-6 shadow border border-gray-100 rounded-2xl"):
                    ui.label("Advisees Overview").classes("text-xl font-bold mb-4 text-slate-800")
                    with ui.row().classes("w-full justify-between items-center"):
                        ui.label(f"Total Advisees Assigned: {len(advisees)}").classes("text-slate-600 font-semibold")
                        pending_badge_color = "text-orange-600 font-bold" if pending_enrollments else "text-green-600 font-bold"
                        ui.label(f"Pending Course Approvals: {len(pending_enrollments)}").classes(pending_badge_color)

                # Advisees List Card
                with ui.card().classes("w-full p-6 mb-6 shadow border border-gray-100 rounded-2xl"):
                    ui.label("Assigned Advisees List").classes("text-xl font-bold mb-4 text-slate-800")
                    
                    advisee_rows = []
                    for s in advisees:
                        advisee_rows.append({
                            "student_id": s.get("student_id"),
                            "name": s.get("name", ""),
                            "email": s.get("email", ""),
                            "department": s.get("department", ""),
                            "semester": s.get("semester", 1)
                        })
                    
                    adv_columns = [
                        {"name": "student_id", "label": "Student ID", "field": "student_id", "align": "left", "sortable": True},
                        {"name": "name", "label": "Name", "field": "name", "align": "left", "sortable": True},
                        {"name": "email", "label": "Email", "field": "email", "align": "left"},
                        {"name": "semester", "label": "Semester", "field": "semester", "align": "center", "sortable": True},
                        {"name": "notes", "label": "Counselor Ledger", "field": "notes", "align": "center"}
                    ]
                    
                    with ui.table(columns=adv_columns, rows=advisee_rows, row_key="student_id").classes("w-full") as adv_table:
                        adv_table.add_slot("body-cell-notes", """
                            <q-td :props="props">
                                <q-btn flat round dense color="primary" icon="rate_review" @click="() => $parent.$emit('notes', props.row)" />
                            </q-td>
                        """)
                    
                    adv_table.on("notes", lambda e: open_notes_dialog(e.args["student_id"], e.args["name"]))

                # Pending Requests List Card
                with ui.card().classes("w-full p-6 shadow border border-gray-100 rounded-2xl"):
                    ui.label("Pending Course Registrations").classes("text-xl font-bold text-slate-800 mb-3")
                    
                    if not pending_enrollments:
                        with ui.column().classes("w-full p-8 items-center justify-center border-2 border-dashed border-slate-100 rounded-xl"):
                            ui.icon("done_all", size="lg").classes("text-green-500")
                            ui.label("No pending course registration requests from advisees.").classes("text-base font-bold text-slate-700 mt-2")
                            ui.label("You are all caught up!").classes("text-xs text-slate-400 font-medium")
                    else:
                        ui.label(f"Review and act on course registration requests from your student advisees ({len(pending_enrollments)} pending).").classes("text-xs text-slate-400 font-medium mb-4")
                        
                        # Header Row
                        with ui.row().classes("w-full grid grid-cols-6 gap-2 px-4 py-2 bg-slate-50 rounded-xl text-xs font-bold text-slate-500 uppercase tracking-wider mb-2"):
                            ui.label("Student")
                            ui.label("Course")
                            ui.label("Section")
                            ui.label("Timing Schedule")
                            ui.label("Classroom")
                            ui.label("Actions")

                        for e in pending_enrollments:
                            enr_id = str(e["_id"])
                            student_data = db.students.find_one({"student_id": e["student_id"]})
                            student_name = student_data.get("name", "Unknown") if student_data else "Unknown"
                            
                            course_name = "-"
                            cid = e.get("course_id", "")
                            offering = db.course_offerings.find_one({"offering_id": e.get("offering_id")})
                            if offering:
                                if not cid:
                                    cid = offering.get("course_id", "")
                                course_data = db.courses.find_one({"course_id": offering.get("course_id")})
                                if course_data:
                                    course_name = course_data.get("course_name", "-")
                                timing = offering.get("timing", "Not Scheduled")
                                room = offering.get("room", "Not Assigned")
                            else:
                                timing = "Not Scheduled"
                                room = "Not Assigned"

                            _eid = enr_id

                            with ui.row().classes("w-full grid grid-cols-6 gap-2 px-4 py-3 border border-slate-100 hover:border-slate-200 rounded-xl mb-1 items-center bg-white"):
                                ui.label(f"{e['student_id']} - {student_name}").classes("text-xs text-slate-800 font-bold")
                                ui.label(f"{cid} - {course_name}").classes("text-xs text-slate-700 font-medium truncate")
                                ui.badge(e.get("section", "A"), color="teal").classes("text-[10px] font-bold w-fit")
                                ui.label(timing).classes("text-xs text-slate-500 font-medium")
                                ui.label(room).classes("text-xs text-slate-500 font-medium")

                                with ui.row().classes("items-center gap-1"):
                                    ui.button(
                                        "Accept", icon="check",
                                        on_click=lambda eid=_eid: approve_enrollment(eid)
                                    ).props("color=green dense").classes("text-xs font-bold").tooltip("Approve registration directly")

                                    ui.button(
                                        "Decline", icon="close",
                                        on_click=lambda eid=_eid: reject_enrollment(eid)
                                    ).props("color=red flat dense").classes("text-xs").tooltip("Decline registration request")

        except Exception as e:
            with table_container:
                ui.label(f"Error loading advisees data: {e}").classes("text-red-500 font-bold p-4")

    with ui.column().classes("w-full p-8 gap-6 bg-slate-50 min-h-screen"):

        # Page Heading
        with ui.column().classes("gap-1 mb-2"):
            with ui.row().classes("items-center gap-3"):
                ui.icon("supervisor_account", size="sm").classes("text-3xl text-orange-500 animate-pulse")
                ui.label("Student Advisees & Approvals").classes("text-3xl font-extrabold text-slate-800 tracking-tight")
            ui.label("Approve or decline course registrations directly and document counselor notes for your assigned student advisees.").classes("text-slate-500 text-sm font-medium")

        table_container.classes("w-full")
        load_advisees_data()
