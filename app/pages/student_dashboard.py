from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.database.connection import db
from app.grading.service import GradingService


@ui.page("/student/dashboard")
def student_dashboard():

    # -----------------------------
    # Authentication check
    # -----------------------------

    if not session.is_authenticated:
        ui.navigate.to("/login")
        return

    if session.role != "student":
        ui.navigate.to("/")
        return

    # -----------------------------
    # Application Layout
    # -----------------------------

    create_layout()

    # -----------------------------
    # Main Content
    # -----------------------------

    student_id = session.user_id

    with ui.column().classes("w-full p-8 gap-6 bg-slate-50 min-h-screen"):

        try:
            # Query student details for advisor info
            student_data = db.students.find_one({"student_id": student_id})
            advisor_name = "Not Assigned"
            if student_data and student_data.get("advisor_id"):
                advisor_teacher = db.teachers.find_one({"teacher_id": student_data["advisor_id"]})
                if advisor_teacher:
                    advisor_name = advisor_teacher.get("name", "Unknown")

            # Query CGPA and credits
            cgpa_info = GradingService.calculate_cgpa(student_id)
            cgpa_val = cgpa_info["cgpa"]
            completed_credits = cgpa_info["total_credit_hours"]

            # Query approved course count
            courses_count = db.enrollments.count_documents({
                "student_id": student_id,
                "status": {"$ne": "pending_advisor"}
            })
            
            pending_courses_count = db.enrollments.count_documents({
                "student_id": student_id,
                "status": "pending_advisor"
            })

            # Query academic history for latest Semester GPA
            history = GradingService.get_academic_history(student_id)
            latest_gpa = "N/A"
            if history:
                latest_gpa = f"{history[-1]['gpa']:.2f}"

            # Calculate Attendance Statistics & Alerts
            attendance_courses = []
            attendance_alerts = []
            
            registered_enrollments = list(db.enrollments.find({
                "student_id": student_id,
                "status": {"$ne": "pending_advisor"}
            }))
            
            for reg in registered_enrollments:
                off_id = reg["offering_id"]
                offering = db.course_offerings.find_one({"offering_id": off_id})
                course = db.courses.find_one({"course_id": offering["course_id"]}) if offering else None
                course_name = course["course_name"] if course else off_id

                # Calculate total active class dates for this offering
                total_sessions = len(db.attendance.distinct("date", {"offering_id": off_id}))
                present_sessions = db.attendance.count_documents({
                    "offering_id": off_id,
                    "student_id": student_id,
                    "status": "present"
                })
                
                att_pct = (present_sessions / total_sessions) * 100 if total_sessions > 0 else 100.0
                attendance_courses.append({
                    "course_id": reg["course_id"],
                    "course_name": course_name,
                    "percentage": att_pct,
                    "present": present_sessions,
                    "total": total_sessions
                })
                
                if att_pct < 75.0:
                    attendance_alerts.append(f"{reg['course_id']} ({att_pct:.1f}%)")

            # Welcome Header updates
            with ui.column().classes("w-full gap-1 mb-2"):
                with ui.row().classes("items-center gap-3"):
                    ui.icon("waving_hand", size="sm").classes("text-3xl text-emerald-500 animate-bounce")
                    ui.label(f"Welcome back, {session.display_name}").classes("text-3xl font-extrabold text-slate-800 tracking-tight")
                
                with ui.row().classes("items-center gap-2.5 mt-1"):
                    ui.icon("supervisor_account", size="xs").classes("text-slate-400")
                    ui.label("Advisor:").classes("text-xs font-semibold text-slate-400 uppercase tracking-wider")
                    ui.label(advisor_name).classes("text-xs font-extrabold text-emerald-600 bg-emerald-50 px-2.5 py-0.5 rounded-full")
                    ui.label("•").classes("text-slate-300 text-xs")
                    ui.label("Here's a summary of your academic progress.").classes("text-slate-500 text-xs font-medium")

            # Render active announcements
            try:
                announcements = list(db.announcements.find({
                    "role_target": {"$in": ["all", "student"]}
                }).sort("created_at", -1).limit(3))

                if announcements:
                    with ui.card().classes("w-full p-5 bg-gradient-to-tr from-amber-50 to-orange-50 border border-orange-100 rounded-2xl mb-2 shadow-sm"):
                        with ui.row().classes("items-center gap-2 mb-2"):
                            ui.icon("campaign", size="sm").classes("text-orange-500 text-xl animate-bounce")
                            ui.label("Campus Broadcast Announcements").classes("text-lg font-bold text-orange-850 tracking-tight")
                        
                        with ui.column().classes("w-full gap-3 mt-1"):
                            for a in announcements:
                                with ui.column().classes("gap-0.5 border-b border-orange-200/50 pb-2 last:border-0 last:pb-0"):
                                    ui.label(a.get("title", "")).classes("font-extrabold text-orange-950 text-sm")
                                    ui.label(a.get("content", "")).classes("text-xs text-orange-900 leading-relaxed")
                                    date_str = a.get("created_at").strftime("%Y-%m-%d %H:%M") if a.get("created_at") else ""
                                    ui.label(f"Posted: {date_str}").classes("text-[10px] text-orange-700/80 font-bold")
            except Exception:
                pass

            # Show warning if there are pending course approvals
            if pending_courses_count > 0:
                with ui.row().classes(
                    "w-full bg-amber-50 border border-amber-200 p-5 rounded-2xl items-center justify-between gap-4 mt-2 shadow-sm"
                ):
                    with ui.row().classes("items-center gap-3"):
                        ui.icon("warning", color="warning").classes("text-2xl text-amber-500")
                        with ui.column().classes("gap-0.5"):
                            ui.label("Pending Advisor Approval").classes("text-sm font-bold text-amber-800")
                            ui.label(
                                f"You have {pending_courses_count} course registration request(s) awaiting advisor approval."
                            ).classes("text-xs text-amber-600 font-medium")
                    
                    ui.button(
                        "View Registration",
                        on_click=lambda: ui.navigate.to("/student/course-registration")
                    ).classes(
                        "py-1.5 px-4 font-bold text-xs text-amber-700 bg-amber-100 hover:bg-amber-200/80 rounded-xl transition-all duration-200 border border-amber-300/30"
                    ).props("flat")

            # Show critical warning if attendance falls below 75% in any course
            if attendance_alerts:
                with ui.row().classes(
                    "w-full bg-red-50 border border-red-200 p-5 rounded-2xl items-center gap-3 mt-2 shadow-sm"
                ):
                    ui.icon("error", color="red").classes("text-3xl animate-pulse text-red-500")
                    with ui.column().classes("gap-0.5"):
                        ui.label("Critical Attendance Alert!").classes("text-red-950 font-bold text-sm")
                        ui.label(
                            f"Your attendance has fallen below the mandatory 75% requirement in: {', '.join(attendance_alerts)}. "
                            "Please contact your advisor or course instructor immediately to avoid exam registration debarment."
                        ).classes("text-xs text-red-800 leading-relaxed")

            # -----------------------------
            # Statistics Cards
            # -----------------------------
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

                stat_card("My Courses", str(courses_count), "school", "emerald")
                stat_card("Credits Completed", str(int(completed_credits)), "credit_score", "emerald")
                stat_card("Latest GPA", latest_gpa, "auto_stories", "emerald")
                stat_card("Cumulative CGPA", f"{cgpa_val:.2f}", "workspace_premium", "emerald")

            # ----------------------------------------
            # Two-Column Dashboard (Results + Attendance)
            # ----------------------------------------
            with ui.row().classes("w-full gap-6 items-start mt-2 wrap"):

                # Column 1: Recent Results Section
                with ui.card().classes("flex-1 p-6 bg-white shadow-md border border-slate-100 rounded-2xl min-w-[320px]"):
                    with ui.row().classes("items-center gap-2 mb-2"):
                        ui.icon("emoji_events", size="sm").classes("text-emerald-500 text-xl")
                        ui.label("Recent Final Grades").classes("text-xl font-extrabold text-slate-800 tracking-tight")
                    ui.label("Finalized course grading outcomes published by administrative approval").classes("text-xs text-slate-400 font-medium mb-4")
                    ui.separator().classes("mb-6 bg-slate-100")

                    # Fetch recent results
                    recent_results = []
                    for enrollment in registered_enrollments:
                        offering_id = enrollment.get("offering_id")
                        if not offering_id:
                            continue
                        
                        offering = db.course_offerings.find_one({"offering_id": offering_id})
                        course = db.courses.find_one({"course_id": offering.get("course_id")}) if offering else None
                        course_name = course.get("course_name", offering.get("course_id", "")) if course else offering.get("course_id", "")

                        try:
                            result = GradingService.calculate_course_result(student_id, offering_id)
                            recent_results.append({
                                "course_name": course_name,
                                "grade": result["grade"],
                                "gp": f"{result['grade_point']:.2f}"
                            })
                        except Exception:
                            continue

                    if not recent_results:
                        with ui.column().classes("w-full items-center justify-center p-8 gap-2 border-2 border-dashed border-slate-200 rounded-xl"):
                            ui.icon("school", size="md").classes("text-slate-350")
                            ui.label("No recent results available yet.").classes("text-slate-400 font-bold")
                            ui.label("Your course grades will appear here once finalized and approved.").classes("text-xs text-slate-400 text-center font-medium")
                    else:
                        columns = [
                            {"name": "course_name", "label": "Course Name", "field": "course_name", "align": "left"},
                            {"name": "grade", "label": "Grade", "field": "grade", "align": "center"},
                            {"name": "gp", "label": "Grade Point", "field": "gp", "align": "center"}
                        ]
                        
                        ui.table(columns=columns, rows=recent_results[:3], row_key="course_name").classes("w-full border border-slate-100 rounded-xl mb-4 shadow-sm")

                    # View Complete Results Button
                    ui.separator().classes("my-4 bg-slate-100")
                    with ui.row().classes("w-full justify-center"):
                        ui.button(
                            "View Complete Results",
                            icon="arrow_forward",
                            on_click=lambda: ui.navigate.to("/student/results")
                        ).classes(
                            "py-2 px-6 font-bold text-xs text-emerald-600 bg-emerald-50 hover:bg-emerald-100 rounded-xl transition-all duration-200 border border-emerald-200/40"
                        ).props("flat")

                # Column 2: Attendance Monitor Card
                with ui.card().classes("flex-1 p-6 bg-white shadow-md border border-slate-100 rounded-2xl min-w-[320px]"):
                    with ui.row().classes("items-center gap-2 mb-2"):
                        ui.icon("donut_large", size="sm").classes("text-emerald-500 text-xl")
                        ui.label("My Course Attendance").classes("text-xl font-extrabold text-slate-800 tracking-tight")
                    ui.label("Live tracking of class attendance logs. Stay above 75% limit.").classes("text-xs text-slate-400 font-medium mb-4")
                    ui.separator().classes("mb-6 bg-slate-100")

                    if not attendance_courses:
                        with ui.column().classes("w-full items-center justify-center p-8 gap-2 border-2 border-dashed border-slate-200 rounded-xl"):
                            ui.icon("co_present", size="md").classes("text-slate-350")
                            ui.label("No active attendance records.").classes("text-slate-400 font-bold")
                    else:
                        with ui.column().classes("w-full gap-4"):
                            for course_att in attendance_courses:
                                pct = course_att["percentage"]
                                color = "green" if pct >= 75.0 else "red"
                                
                                with ui.row().classes("w-full items-center justify-between p-3 border border-slate-50 hover:border-slate-100 rounded-xl"):
                                    with ui.column().classes("gap-0.5 flex-2"):
                                        ui.label(course_att["course_name"]).classes("font-extrabold text-sm text-slate-800")
                                        ui.label(f"{course_att['course_id']} • {course_att['present']} / {course_att['total']} classes").classes("text-[11px] font-bold text-slate-450 uppercase tracking-wider")
                                    
                                    # Circular Progress Ring
                                    ui.circular_progress(
                                        value=pct / 100,
                                        show_value=True
                                    ).classes("ml-4").props(f'size="55px" color="{color}" track-color="grey-2" font-size="13px"')

        except Exception as e:
            ui.notify(f"Error loading dashboard data: {e}", type="negative")