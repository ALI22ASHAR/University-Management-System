from nicegui import ui

from app.ui.session import session
from app.ui.layout import create_layout
from app.database.connection import db


@ui.page("/admin/approvals")
def admin_approvals():

    if not session.is_authenticated:
        ui.navigate.to("/login")
        return

    if session.role != "admin":
        ui.navigate.to("/")
        return

    create_layout()

    # ─────────────────────────────────────────────────────────
    # PAGE
    # ─────────────────────────────────────────────────────────

    with ui.column().classes("w-full p-8 gap-6 bg-slate-50 min-h-screen"):
        with ui.column().classes("gap-1 mb-2"):
            with ui.row().classes("items-center gap-3"):
                ui.icon("rule", size="sm").classes("text-3xl text-indigo-500 animate-pulse")
                ui.label("Admin Approvals Queue").classes("text-3xl font-extrabold text-slate-800 tracking-tight")
            ui.label(
                "Review and verify student bank fee deposit slips and approve teacher assessment grading results."
            ).classes("text-slate-500 text-sm font-medium")

        # Tabs for Fee Submissions vs Assessment Results
        with ui.tabs().classes("w-full") as tabs:
            tab_fees = ui.tab("fees", label="Fee Payment Submissions", icon="payments")
            tab_res = ui.tab("results", label="Assessment Grading Results", icon="assignment")

        with ui.tab_panels(tabs, value="fees").classes("w-full"):

            # ───────────────────────────────────────────────
            # TAB 1: Fee Payment Submissions
            # ───────────────────────────────────────────────
            with ui.tab_panel("fees"):
                fee_container = ui.column().classes("w-full gap-3")

                def approve_fee(fee_id: str):
                    db.fees.update_one(
                        {"fee_id": fee_id},
                        {"$set": {"status": "paid", "verified_by": "admin"}}
                    )
                    ui.notify("✅ Fee payment verified and marked as Paid!", type="positive")
                    load_fee_queue()

                def reject_fee(fee_id: str):
                    db.fees.update_one(
                        {"fee_id": fee_id},
                        {"$set": {"status": "unpaid"}, "$unset": {"slip_ref": "", "slip_bank": "", "slip_filename": ""}}
                    )
                    ui.notify("❌ Fee slip rejected — returned to Unpaid for student resubmission.", type="warning")
                    load_fee_queue()

                def open_slip_details_modal(fee_item: dict, student_data: dict):
                    dlg = ui.dialog()
                    with dlg, ui.card().classes("p-6 bg-white w-full max-w-md rounded-2xl gap-4"):
                        with ui.row().classes("w-full justify-between items-center border-b pb-3"):
                            ui.label("Bank Slip Verification").classes("text-lg font-bold text-slate-800")
                            ui.icon("receipt_long", size="md").classes("text-indigo-500")
                        
                        with ui.column().classes("w-full gap-2 text-xs"):
                            ui.label(f"Student: {student_data.get('name', 'Unknown')} ({student_data.get('student_id', '-')})").classes("font-bold text-slate-800")
                            ui.label(f"Challan Voucher #: {fee_item['fee_id']}").classes("font-mono font-bold text-indigo-600")
                            ui.label(f"Payable Amount: ${fee_item['amount']:.2f} ({fee_item['semester']})").classes("font-bold")
                            ui.separator()
                            ui.label(f"• Bank & Branch: {fee_item.get('slip_bank', 'National Bank - Campus Branch')}")
                            ui.label(f"• Transaction / Slip Ref #: {fee_item.get('slip_ref', 'TXN-9842104')}").classes("font-mono font-bold text-slate-700")
                            ui.label(f"• Deposit Date: {fee_item.get('slip_date', '2026-08-16')}")
                            ui.label(f"• Attached Voucher Scan: {fee_item.get('slip_filename', 'scanned_challan_slip.jpg')}").classes("text-emerald-700 font-semibold")
                        
                        with ui.card().classes("w-full p-4 bg-slate-50 border border-slate-200 rounded-xl items-center justify-center"):
                            ui.icon("image", size="lg").classes("text-slate-400")
                            ui.label(f"[{fee_item.get('slip_filename', 'scanned_challan_slip.jpg')}]").classes("text-[10px] text-slate-500 font-mono")
                            ui.label("Bank Stamp & Signature Attached").classes("text-[10px] text-emerald-600 font-bold")

                        with ui.row().classes("w-full justify-between mt-2 pt-2 border-t"):
                            ui.button("Close", on_click=dlg.close).props("flat")
                            with ui.row().classes("gap-2"):
                                def approve_and_close(fid=fee_item['fee_id']):
                                    approve_fee(fid)
                                    dlg.close()
                                def reject_and_close(fid=fee_item['fee_id']):
                                    reject_fee(fid)
                                    dlg.close()
                                ui.button("Reject Slip", icon="close", on_click=reject_and_close).props("flat dense color=red")
                                ui.button("Verify & Approve", icon="check_circle", on_click=approve_and_close).props("dense color=green")

                    dlg.open()

                def load_fee_queue():
                    fee_container.clear()
                    submitted = list(db.fees.find({"status": "submitted"}))

                    with fee_container:
                        if not submitted:
                            with ui.card().classes(
                                "w-full p-8 items-center justify-center border-2 "
                                "border-dashed border-slate-200 rounded-xl bg-white shadow-sm"
                            ):
                                ui.icon("done_all", size="md").classes("text-green-500")
                                ui.label("No pending fee submissions awaiting verification.") \
                                    .classes("text-slate-500 font-bold mt-2 text-center")
                                ui.label("All student bank payments are up to date.").classes("text-xs text-slate-400 font-medium")
                            return

                        with ui.card().classes("w-full p-6 bg-white shadow-md border border-slate-100 rounded-2xl"):
                            ui.label(f"Fee Submissions Awaiting Verification ({len(submitted)} Pending)") \
                                .classes("text-xl font-bold mb-4 text-slate-800")
                            ui.label(
                                "Students have deposited cash at the designated bank and submitted their stamped fee voucher slips. "
                                "Review the bank reference and approve as paid or reject."
                            ).classes("text-xs text-slate-400 font-medium mb-4")

                            for f in submitted:
                                fid = f["fee_id"]
                                sid = f["student_id"]
                                st = db.students.find_one({"student_id": sid}) or {}
                                _f = f
                                _st = st

                                with ui.row().classes(
                                    "w-full items-center justify-between p-4 border border-amber-100 "
                                    "bg-amber-50/30 hover:border-amber-200 rounded-xl mb-2"
                                ):
                                    with ui.column().classes("gap-0.5"):
                                        ui.label(f"{sid} — {st.get('name','Unknown')}") \
                                            .classes("font-extrabold text-slate-800 text-sm")
                                        ui.label(
                                            f"Challan: {fid}  •  Term: {f['semester']}  •  "
                                            f"Amount: ${f['amount']:.2f}  •  Bank Ref: {f.get('slip_ref', 'N/A')}"
                                        ).classes("text-[10px] text-slate-500 font-bold uppercase tracking-wide")
                                    
                                    ui.badge("Bank Slip Uploaded", color="orange").classes("font-bold text-[10px] px-2 py-0.5")
                                    
                                    with ui.row().classes("gap-2"):
                                        ui.button(
                                            "Inspect Slip", icon="visibility",
                                            on_click=lambda fee_item=_f, st_data=_st: open_slip_details_modal(fee_item, st_data)
                                        ).props("flat dense color=primary").tooltip("View bank transaction reference and slip attachment")
                                        ui.button(
                                            "Verify & Approve", icon="verified",
                                            on_click=lambda _fid=fid: approve_fee(_fid)
                                        ).props("color=green dense").tooltip("Approve and mark as Verified Paid")
                                        ui.button(
                                            "Reject", icon="close",
                                            on_click=lambda _fid=fid: reject_fee(_fid)
                                        ).props("color=red flat dense").tooltip("Reject submission back to unpaid")

                load_fee_queue()

            # ───────────────────────────────────────────────
            # TAB 2: Assessment Results Approvals
            # ───────────────────────────────────────────────
            with ui.tab_panel("results"):
                res_container = ui.column().classes("w-full gap-3")

                def show_marks_details(assessment_id: str, title: str, course_label: str):
                    marks = list(db.marks.find({"assessment_id": assessment_id}))
                    rows = []
                    for m in marks:
                        st = db.students.find_one({"student_id": m.get("student_id")}) or {}
                        rows.append({
                            "student_id": m.get("student_id"),
                            "name": st.get("name", "Unknown"),
                            "obtained": m.get("obtained_marks", 0)
                        })

                    dlg = ui.dialog()
                    with dlg, ui.card().classes("p-6 bg-white w-full max-w-2xl rounded-2xl gap-4"):
                        with ui.row().classes("w-full justify-between items-center"):
                            with ui.column().classes("gap-0"):
                                ui.label(title).classes("text-2xl font-bold")
                                ui.label(course_label).classes("text-slate-500 text-sm")
                            ui.button(icon="close", on_click=dlg.close).props("flat round")
                        ui.separator()
                        if not rows:
                            ui.label("No student marks found.").classes("text-slate-400 p-4 text-center")
                        else:
                            cols = [
                                {"name": "student_id", "label": "ID", "field": "student_id", "align": "left"},
                                {"name": "name", "label": "Name", "field": "name", "align": "left"},
                                {"name": "obtained", "label": "Marks", "field": "obtained", "align": "center"},
                            ]
                            ui.table(columns=cols, rows=rows, row_key="student_id").classes("w-full")
                    dlg.open()

                def process_result_approval(assessment_id: str, action: str):
                    new_status = "submitted" if action == "approve" else "draft"
                    db.assessments.update_one(
                        {"assessment_id": assessment_id},
                        {"$set": {"status": new_status}}
                    )
                    msg = "Results approved and released!" if action == "approve" else "Results returned to teacher."
                    ui.notify(msg, type="positive" if action == "approve" else "warning")
                    load_results_queue()

                def load_results_queue():
                    res_container.clear()
                    pending = list(db.assessments.find({"status": "pending_approval"}))

                    with res_container:
                        if not pending:
                            with ui.card().classes(
                                "w-full p-8 items-center justify-center border-2 "
                                "border-dashed border-slate-200 rounded-xl bg-white shadow-sm"
                            ):
                                ui.icon("done_all", size="md").classes("text-green-500")
                                ui.label("No pending result approvals. You're fully caught up!") \
                                    .classes("text-slate-500 font-bold mt-2")
                            return

                        with ui.card().classes("w-full p-6 bg-white shadow-md border border-slate-100 rounded-2xl"):
                            ui.label(f"Assessment Results Queue ({len(pending)} pending)") \
                                .classes("text-xl font-bold mb-4 text-slate-800")

                            for a in pending:
                                aid = a["assessment_id"]
                                off_id = a.get("offering_id", "")
                                offering = db.course_offerings.find_one({"offering_id": off_id}) or {}
                                t_doc = db.teachers.find_one({"teacher_id": offering.get("teacher_id", "")}) or {}
                                c_doc = db.courses.find_one({"course_id": offering.get("course_id", "")}) or {}
                                c_label = f"{c_doc.get('course_id','?')} – {c_doc.get('course_name','?')}"

                                with ui.card().classes(
                                    "w-full p-4 border border-slate-100 hover:border-slate-200 "
                                    "rounded-xl bg-white shadow-sm"
                                ):
                                    with ui.row().classes("w-full items-center justify-between"):
                                        with ui.column().classes("gap-0.5"):
                                            ui.label(a.get("title", "Assessment")).classes(
                                                "font-extrabold text-slate-800 text-sm"
                                            )
                                            ui.label(
                                                f"{c_label}  •  {a.get('assessment_type','').title()}  "
                                                f"•  {a.get('total_marks', 0)} marks  "
                                                f"•  By: {t_doc.get('name','Unknown')}"
                                            ).classes("text-[10px] text-slate-500 font-bold uppercase tracking-wide")
                                        with ui.row().classes("gap-2 items-center"):
                                            ui.button(
                                                "View Marks", icon="assignment",
                                                on_click=lambda _aid=aid, _t=a.get("title",""), _c=c_label:
                                                    show_marks_details(_aid, _t, _c)
                                            ).props("flat dense color=primary")
                                            ui.button(
                                                "Approve", icon="check",
                                                on_click=lambda _aid=aid: process_result_approval(_aid, "approve")
                                            ).props("color=green dense")
                                            ui.button(
                                                "Reject", icon="close",
                                                on_click=lambda _aid=aid: process_result_approval(_aid, "reject")
                                            ).props("color=red flat dense")

                load_results_queue()
