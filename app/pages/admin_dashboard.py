from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.database.connection import db


@ui.page("/admin/dashboard")
def admin_dashboard():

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

    with ui.column().classes("w-full p-8 gap-8 bg-slate-50 min-h-screen"):

        # Page Heading
        with ui.column().classes("gap-1 mb-2"):
            with ui.row().classes("items-center gap-3"):
                ui.icon("admin_panel_settings", size="sm").classes("text-3xl text-indigo-500 animate-pulse")
                ui.label("Admin Dashboard").classes("text-3xl font-extrabold text-slate-800 tracking-tight")
            ui.label("Overview of university metrics, user directories, catalog offerings, and pending exam grade approvals.").classes(
                "text-slate-500 text-sm font-medium"
            )

        # Load Stats
        try:
            teachers_count = db.teachers.count_documents({})
            students_count = db.students.count_documents({})
            courses_count  = db.courses.count_documents({})
            # All pending items awaiting admin action
            pending_count = (
                db.fees.count_documents({"status": "submitted"})
                + db.assessments.count_documents({"status": "pending_approval"})
            )
        except Exception as e:
            ui.notify(f"Error reading statistics: {e}", type="negative")
            teachers_count, students_count, courses_count, pending_count = 0, 0, 0, 0

        # Stats Cards Row
        with ui.row().classes("w-full gap-5 wrap"):
            
            def stat_card(label: str, value: str, icon: str, accent_color: str):
                with ui.card().classes(
                    f"flex-1 min-w-[200px] p-6 border-l-4 border-{accent_color}-500 bg-white shadow-md hover:shadow-lg hover:-translate-y-1 transition-all duration-300 rounded-r-2xl"
                ):
                    with ui.row().classes("w-full items-center justify-between"):
                        with ui.column().classes("gap-1"):
                            ui.label(label).classes("text-xs font-bold text-slate-400 tracking-wider uppercase")
                            ui.label(value).classes("text-3xl font-black text-slate-800")
                        ui.icon(icon, size="md").classes(f"text-3xl text-{accent_color}-500 bg-{accent_color}-50 p-2.5 rounded-2xl")

            stat_card("Registered Teachers", str(teachers_count), "people", "indigo")
            stat_card("Registered Students", str(students_count), "school", "indigo")
            stat_card("Courses in Catalog", str(courses_count), "library_books", "indigo")
            stat_card("Awaiting Approval", str(pending_count), "rule", "indigo")

        # Quick approvals card
        with ui.card().classes("w-full p-6 bg-white shadow-md border border-slate-100 rounded-2xl mt-2"):
            with ui.row().classes("items-center gap-2 mb-2"):
                ui.icon("playlist_add_check", size="sm").classes("text-indigo-500 text-xl")
                ui.label("Recent Pending Approvals").classes("text-xl font-extrabold text-slate-800 tracking-tight")
            ui.label("Grade lists submitted by teachers awaiting formal administrative sign-off").classes("text-xs text-slate-400 font-medium mb-4")
            ui.separator().classes("mb-6 bg-slate-100")
            
            try:
                pending_assessments = list(db.assessments.find({"status": "pending_approval"}).limit(5))
                
                rows = []
                for a in pending_assessments:
                    offering_id = a.get("offering_id")
                    offering = db.course_offerings.find_one({"offering_id": offering_id})
                    teacher_name = "Unknown"
                    course_label = offering_id
                    
                    if offering:
                        teacher_data = db.teachers.find_one({"teacher_id": offering.get("teacher_id")})
                        if teacher_data:
                            teacher_name = teacher_data.get("name", "Unknown")
                        course_data = db.courses.find_one({"course_id": offering.get("course_id")})
                        if course_data:
                            course_label = f"{course_data.get('course_id')} - {course_data.get('course_name')}"

                    rows.append({
                        "id": a["assessment_id"],
                        "title": a.get("title", ""),
                        "type": a.get("assessment_type", "").title(),
                        "course": course_label,
                        "teacher": teacher_name,
                        "date": a.get("assessment_date", "")
                    })

                if not rows:
                    with ui.column().classes("w-full items-center justify-center p-8 gap-2 border-2 border-dashed border-slate-200 rounded-xl"):
                        ui.icon("done_all", size="md").classes("text-indigo-400")
                        ui.label("All caught up!").classes("text-slate-400 font-bold")
                        ui.label("No pending results approvals in queue.").classes("text-xs text-slate-400 font-medium")
                else:
                    columns = [
                        {"name": "title", "label": "Assessment Title", "field": "title", "align": "left"},
                        {"name": "course", "label": "Course Name", "field": "course", "align": "left"},
                        {"name": "teacher", "label": "Submitted By", "field": "teacher", "align": "left"},
                        {"name": "type", "label": "Type", "field": "type", "align": "center"},
                        {"name": "date", "label": "Date", "field": "date", "align": "center"}
                    ]
                    
                    ui.table(columns=columns, rows=rows, row_key="id").classes("w-full border border-slate-100 rounded-xl mb-4 shadow-sm")
                    
                    ui.separator().classes("my-4 bg-slate-100")
                    with ui.row().classes("w-full justify-center"):
                        ui.button(
                            "Manage Approvals Queue",
                            icon="arrow_forward",
                            on_click=lambda: ui.navigate.to("/admin/approvals")
                        ).classes(
                            "py-2 px-6 font-bold text-xs text-indigo-600 bg-indigo-50 hover:bg-indigo-100 rounded-xl transition-all duration-200 border border-indigo-200/40"
                        ).props("flat")

            except Exception as e:
                ui.notify(f"Error loading pending approvals: {e}", type="negative")

        # Finance Audit & Batch Billing Card
        try:
            paid_count = db.fees.count_documents({"status": "paid"})
            unpaid_count = db.fees.count_documents({"status": "unpaid"})
            collected_amount = sum(f.get("amount", 0) for f in db.fees.find({"status": "paid"}))
        except Exception:
            paid_count, unpaid_count, collected_amount = 0, 0, 0

        with ui.card().classes("w-full p-6 bg-white shadow-md border border-slate-100 rounded-2xl mt-4"):
            with ui.row().classes("items-center gap-2 mb-2"):
                ui.icon("monetization_on", size="sm").classes("text-indigo-500 text-xl")
                ui.label("Tuition & Finance Operations").classes("text-xl font-extrabold text-slate-800 tracking-tight")
            ui.label("Monitor tuition fee collections and batch-generate student semester billing invoices.").classes("text-xs text-slate-400 font-medium mb-4")
            ui.separator().classes("mb-4 bg-slate-100")

            with ui.row().classes("w-full gap-6 mb-4 items-center justify-around bg-slate-50 p-4 rounded-xl border border-slate-100"):
                with ui.column().classes("items-center"):
                    ui.label("Paid Invoices").classes("text-xs font-bold text-slate-400 uppercase tracking-wider")
                    ui.label(str(paid_count)).classes("text-xl font-black text-green-600")
                with ui.column().classes("items-center"):
                    ui.label("Unpaid Invoices").classes("text-xs font-bold text-slate-400 uppercase tracking-wider")
                    ui.label(str(unpaid_count)).classes("text-xl font-black text-red-500")
                with ui.column().classes("items-center"):
                    ui.label("Total Fees Collected").classes("text-xs font-bold text-slate-400 uppercase tracking-wider")
                    ui.label(f"${collected_amount:,.2f}").classes("text-xl font-black text-indigo-600")

            def generate_billing():
                billing_dialog = ui.dialog().classes("w-full max-w-md")
                with billing_dialog, ui.card().classes("p-6 w-full rounded-2xl gap-4"):
                    ui.label("Generate Semester Invoices").classes("text-lg font-bold text-slate-800")
                    sem_input = ui.input("Semester Title", value="Fall 2026").classes("w-full")
                    rate_input = ui.number("Fee Rate per Credit Hour ($)", value=100, min=10).classes("w-full")

                    def confirm_generation():
                        semester = sem_input.value
                        rate = rate_input.value
                        if not semester or not rate:
                            ui.notify("Please specify valid semester and credit rate.", type="warning")
                            return
                        try:
                            from uuid import uuid4
                            from datetime import datetime
                            # Query all students
                            students = list(db.students.find())
                            generated_count = 0
                            for student in students:
                                student_id = student["student_id"]
                                # Check total registered credit hours for this student
                                enrollments = list(db.enrollments.find({
                                    "student_id": student_id,
                                    "status": {"$ne": "pending_advisor"}
                                }))
                                total_credits = 0
                                for e in enrollments:
                                    offering = db.course_offerings.find_one({"offering_id": e["offering_id"]})
                                    if offering:
                                        course = db.courses.find_one({"course_id": offering["course_id"]})
                                        if course:
                                            total_credits += int(course.get("credit_hours", 3))
                                
                                # Skip billing if no courses are registered
                                if total_credits == 0:
                                    continue

                                amount = total_credits * int(rate)
                                
                                # Check if already billed for this semester
                                existing_bill = db.fees.find_one({"student_id": student_id, "semester": semester})
                                if not existing_bill:
                                    db.fees.insert_one({
                                        "fee_id": f"FEE-{uuid4().hex[:8].upper()}",
                                        "student_id": student_id,
                                        "semester": semester,
                                        "amount": amount,
                                        "status": "unpaid",
                                        "created_at": datetime.utcnow()
                                    })
                                    generated_count += 1
                            
                            ui.notify(f"Generated {generated_count} billing challans for {semester}!", type="positive")
                            billing_dialog.close()
                            # Refresh stats
                            ui.navigate.to("/admin/dashboard")
                        except Exception as ex:
                            ui.notify(f"Billing failed: {ex}", type="negative")

                    with ui.row().classes("w-full justify-between mt-2"):
                        ui.button("Cancel", on_click=billing_dialog.close).props("flat")
                        ui.button("Generate Invoices", icon="payments", on_click=confirm_generation).props("color=indigo")
                billing_dialog.open()

            ui.button("Batch-Generate Semester Invoices", icon="receipt_long", on_click=generate_billing).classes("w-full mt-2 py-2.5 font-bold text-xs").props("color=indigo")

        # Broadcast Announcements Card
        with ui.card().classes("w-full p-6 bg-white shadow-md border border-slate-100 rounded-2xl mt-4"):
            with ui.row().classes("items-center gap-2 mb-2"):
                ui.icon("campaign", size="sm").classes("text-indigo-500 text-xl")
                ui.label("Noticeboard Broadcaster").classes("text-xl font-extrabold text-slate-800 tracking-tight")
            ui.label("Publish announcements that will display on student and teacher portal homepages.").classes("text-xs text-slate-400 font-medium mb-4")
            ui.separator().classes("mb-6 bg-slate-100")

            with ui.row().classes("w-full gap-4 items-center"):
                ann_title = ui.input("Announcement Title", placeholder="e.g. Midterm Exams Schedule").classes("flex-2")
                ann_target = ui.select(label="Target Audience", options={"all": "All Users", "student": "Students Only", "teacher": "Teachers Only"}, value="all").classes("flex-1")
            
            ann_content = ui.textarea("Notice Details / Content", placeholder="Type notice content here...").classes("w-full mt-2")

            def publish_announcement():
                if not ann_title.value or not ann_content.value:
                    ui.notify("Please fill in both title and content.", type="warning")
                    return
                try:
                    from datetime import datetime
                    db.announcements.insert_one({
                        "title": ann_title.value,
                        "content": ann_content.value,
                        "role_target": ann_target.value,
                        "created_at": datetime.utcnow()
                    })
                    ui.notify("Announcement published successfully!", type="positive")
                    ann_title.value = ""
                    ann_content.value = ""
                except Exception as ex:
                    ui.notify(f"Publish failed: {ex}", type="negative")

            ui.button("Broadcast Announcement", icon="send", on_click=publish_announcement).classes("mt-4").props("color=indigo")
