from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.database.connection import db


@ui.page("/admin/compliance")
def admin_compliance():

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

    table_container = ui.column().classes("w-full")

    def send_warning_notice(row):
        ui.notify(
            f"Warning notice dispatched to {row['student_id']} for low attendance in {row['course_id']} ({row['percentage']:.1f}%).",
            type="warning"
        )

    def load_compliance_data():
        table_container.clear()
        
        try:
            # 1. Build a map of all attendance records grouped by offering_id
            all_dates_by_offering: dict = {}
            for att_rec in db.attendance.find():
                oid = att_rec.get("offering_id")
                d   = att_rec.get("date")
                if oid and d:
                    all_dates_by_offering.setdefault(oid, set()).add(d)

            # 2. Fetch all students
            students = list(db.students.find())
            defaulter_rows = []

            for student in students:
                student_id = student["student_id"]
                student_name = student.get("name", "Unknown")

                # Get their active course enrollments (skip pending ones)
                enrollments = list(db.enrollments.find({
                    "student_id": student_id,
                    "status": {"$nin": ["pending_advisor", "rejected"]}
                }))

                for reg in enrollments:
                    off_id = reg.get("offering_id")
                    if not off_id:
                        continue
                    offering = db.course_offerings.find_one({"offering_id": off_id})

                    course_name = "-"
                    course_id   = off_id
                    if offering:
                        course_id   = offering.get("course_id", off_id)
                        course_data = db.courses.find_one({"course_id": course_id})
                        if course_data:
                            course_name = course_data.get("course_name", "-")

                    # Total distinct dates this offering held class
                    total_sessions = len(all_dates_by_offering.get(off_id, set()))
                    present_sessions = db.attendance.count_documents({
                        "offering_id": off_id,
                        "student_id":  student_id,
                        "status":      "present"
                    })

                    # If no attendance data at all → skip (no classes held yet)
                    if total_sessions == 0:
                        continue

                    att_pct = (present_sessions / total_sessions) * 100

                    # Defaulter condition: attendance below 75%
                    if att_pct < 75.0:
                        defaulter_rows.append({
                            "student_id": student_id,
                            "name": student_name,
                            "course_id": course_id,
                            "course_name": course_name,
                            "offering_id": off_id,
                            "percentage": round(att_pct, 1),
                            "ratio": f"{present_sessions} / {total_sessions} classes",
                            "status": "Debarred" if att_pct < 60.0 else "Warning Threshold"
                        })

            with table_container:
                if not defaulter_rows:
                    with ui.card().classes("w-full p-8 items-center justify-center border-2 border-dashed border-slate-200 rounded-xl bg-white shadow-sm"):
                        ui.icon("verified", size="md").classes("text-green-500 animate-pulse")
                        ui.label("Excellent Attendance compliance!").classes("text-slate-500 font-bold text-lg mt-2")
                        ui.label("No active students are currently defaulting on the 75% attendance rule.").classes("text-slate-400 font-medium text-xs text-center")
                else:
                    # Defaulters Table Card
                    with ui.card().classes("w-full p-6 bg-white shadow-md border border-slate-100 rounded-2xl"):
                        ui.label("Attendance Defaulters Register").classes("text-xl font-bold mb-4 text-slate-800")
                        
                        columns = [
                            {"name": "student_id", "label": "Student ID", "field": "student_id", "align": "left", "sortable": True},
                            {"name": "name", "label": "Student Name", "field": "name", "align": "left", "sortable": True},
                            {"name": "course_id", "label": "Course", "field": "course_id", "align": "left"},
                            {"name": "ratio", "label": "Classes Attended", "field": "ratio", "align": "center"},
                            {"name": "percentage", "label": "Attendance Rate", "field": "percentage", "align": "center", "sortable": True},
                            {"name": "status", "label": "Compliance Flag", "field": "status", "align": "center"},
                            {"name": "action", "label": "Enforce Action", "field": "action", "align": "center"}
                        ]

                        # Render custom cell template for rate percentage
                        with ui.table(columns=columns, rows=defaulter_rows, row_key="student_id").classes("w-full") as table:
                            table.add_slot("body-cell-percentage", """
                                <q-td :props="props">
                                    <span class="text-red-600 font-extrabold">{{ props.row.percentage.toFixed(1) }}%</span>
                                </q-td>
                            """)
                            table.add_slot("body-cell-status", """
                                <q-td :props="props">
                                    <q-badge :color="props.row.percentage < 60 ? 'red' : 'orange'" outline>
                                        {{ props.row.status }}
                                    </q-badge>
                                </q-td>
                            """)
                            table.add_slot("body-cell-action", """
                                <q-td :props="props">
                                    <q-btn flat round dense color="orange" icon="mail_outline" @click="() => $parent.$emit('warn', props.row)" />
                                </q-td>
                            """)
                        
                        table.on("warn", lambda e: send_warning_notice(e.args))

        except Exception as ex:
            with table_container:
                ui.label(f"Error loading compliance register: {ex}").classes("text-red-500")

    with ui.column().classes("w-full p-8 gap-6 bg-slate-50 min-h-screen"):

        # Page Heading
        with ui.column().classes("gap-1 mb-2"):
            with ui.row().classes("items-center gap-3"):
                ui.icon("warning", size="sm").classes("text-3xl text-red-500 animate-bounce")
                ui.label("Attendance Compliance Monitor").classes("text-3xl font-extrabold text-slate-800 tracking-tight")
            ui.label("Review students whose class attendance falls below the mandatory 75% threshold in any course offering.").classes("text-slate-500 text-sm font-medium")

        table_container.classes("w-full")
        load_compliance_data()
