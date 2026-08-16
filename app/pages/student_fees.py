from nicegui import ui
from datetime import datetime

from app.ui.session import session
from app.ui.layout import create_layout
from app.database.connection import db


@ui.page("/student/fees")
def student_fees():

    if not session.is_authenticated:
        ui.navigate.to("/login")
        return

    if session.role != "student":
        ui.navigate.to("/")
        return

    create_layout()

    student_id = session.user_id
    table_container = ui.column().classes("w-full")
    fees_cache: dict = {}

    # ─── Upload Slip Dialog ──────────────────────────────────────────────────
    def open_upload_slip_modal(fee_id: str):
        fee = fees_cache.get(fee_id)
        if not fee:
            ui.notify("Invoice not found.", type="warning")
            return

        dlg = ui.dialog()
        with dlg, ui.card().classes("p-6 bg-white w-full max-w-lg rounded-2xl gap-4"):
            with ui.row().classes("w-full justify-between items-center border-b pb-3 border-slate-100"):
                with ui.column().classes("gap-0"):
                    ui.label("Submit Bank Deposit Slip").classes("text-lg font-bold text-slate-800")
                    ui.label(f"Challan #{fee_id} — ${fee['amount']:.2f} ({fee['semester']})").classes("text-xs text-slate-400 font-medium")
                ui.icon("cloud_upload", size="md").classes("text-indigo-500 bg-indigo-50 p-2 rounded-xl")

            ui.label("Please provide the bank transaction details and upload a photo/scan of the stamped paid fee voucher.").classes("text-xs text-slate-500")

            bank_name = ui.input("Bank & Branch Name", value="National Bank - Campus Branch", placeholder="e.g. Allied Bank / HBL Campus Branch").classes("w-full")
            tran_ref = ui.input("Bank Transaction / Deposit Slip Ref #", placeholder="e.g. TXN-9842104").classes("w-full")
            dep_date = ui.input("Payment Deposit Date", value=datetime.now().strftime("%Y-%m-%d")).props("type=date").classes("w-full")
            
            uploaded_file_name = {"name": "scanned_challan_slip.jpg"}
            file_label = ui.label("Attached Slip: scanned_challan_slip.jpg (Ready to upload)").classes("text-xs text-emerald-600 font-semibold bg-emerald-50 p-2 rounded-lg w-full")

            def handle_upload(e):
                uploaded_file_name["name"] = e.name
                file_label.set_text(f"Attached Slip: {e.name} (Uploaded successfully)")
                ui.notify(f"File '{e.name}' selected!", type="positive")

            ui.upload(
                label="Select / Drop Paid Voucher Scan (JPG, PNG, PDF)",
                on_upload=handle_upload,
                max_file_size=5_000_000,
                auto_upload=True
            ).classes("w-full").props("accept=.jpg,.jpeg,.png,.pdf flat bordered")

            def confirm_submission():
                if not tran_ref.value or not bank_name.value:
                    ui.notify("Please enter the Bank Branch and Transaction Reference #", type="warning")
                    return

                try:
                    db.fees.update_one(
                        {"fee_id": fee_id},
                        {"$set": {
                            "status": "submitted",
                            "slip_bank": bank_name.value,
                            "slip_ref": tran_ref.value,
                            "slip_date": dep_date.value or datetime.now().strftime("%Y-%m-%d"),
                            "slip_filename": uploaded_file_name["name"],
                            "submitted_at": datetime.now()
                        }}
                    )
                    ui.notify("Paid voucher submitted successfully! Admin will verify and mark as paid.", type="positive")
                    dlg.close()
                    load_fees_data()
                except Exception as ex:
                    ui.notify(f"Submission failed: {ex}", type="negative")

            with ui.row().classes("w-full justify-between items-center mt-3 pt-2 border-t border-slate-100"):
                ui.button("Cancel", on_click=dlg.close).props("flat")
                ui.button("Submit Slip to Admin", icon="send", on_click=confirm_submission).props("color=indigo")

        dlg.open()

    # ─── Official Challan Modal (3-Part Voucher) ──────────────────────────────
    def open_challan_modal(fee_id: str):
        fee = fees_cache.get(fee_id)
        if not fee:
            ui.notify("Invoice not found.", type="warning")
            return

        st = db.students.find_one({"student_id": student_id}) or {}
        created_str = (
            fee["created_at"].strftime("%Y-%m-%d")
            if isinstance(fee.get("created_at"), datetime) else
            str(fee.get("created_at", "—"))
        )

        status = fee.get("status", "unpaid")
        color_map = {"paid": "green", "submitted": "orange", "unpaid": "red"}
        label_map = {"paid": "VERIFIED & PAID", "submitted": "SLIP SUBMITTED — PENDING ADMIN", "unpaid": "UNPAID (PAYABLE AT BANK)"}
        badge_color = color_map.get(status, "red")
        badge_label = label_map.get(status, "UNPAID")

        dlg = ui.dialog()
        with dlg, ui.card().classes("p-8 bg-white w-full max-w-3xl rounded-2xl gap-5"):

            # Header
            with ui.row().classes("w-full justify-between items-center border-b pb-4 border-slate-100"):
                with ui.column().classes("gap-0.5"):
                    ui.label("UNIVERSITY OF EXCELLENCE • TREASURY DIVISION").classes("text-xs font-bold text-slate-400 tracking-widest")
                    ui.label("Official Tuition Fee Voucher").classes("text-2xl font-black text-slate-800")
                with ui.row().classes("items-center gap-2"):
                    ui.icon("account_balance", size="lg").classes("text-indigo-600 bg-indigo-50 p-2.5 rounded-2xl")

            # Bank Designated Information Card
            with ui.row().classes("w-full justify-between items-center bg-indigo-50/60 border border-indigo-100 p-3.5 rounded-xl text-xs"):
                with ui.column().classes("gap-0.5"):
                    ui.label("Designated Bank:").classes("font-extrabold text-indigo-900")
                    ui.label("National Bank of Pakistan / HBL Campus Branch").classes("text-indigo-700 font-medium")
                with ui.column().classes("gap-0.5 text-right items-end"):
                    ui.label("Treasury A/C No:").classes("font-extrabold text-indigo-900")
                    ui.label("0042-1089201-001 (Collection Account)").classes("text-indigo-700 font-mono font-bold")

            # Meta Grid
            with ui.row().classes("w-full gap-4 justify-between text-xs font-medium text-slate-600 bg-slate-50 p-4 rounded-xl"):
                with ui.column().classes("gap-1"):
                    ui.label(f"Student: {st.get('name','Unknown')}").classes("font-bold text-slate-800 text-sm")
                    ui.label(f"Student ID: {student_id}").classes("font-mono font-bold")
                    ui.label(f"Department: {st.get('department','Computer Science')}")
                with ui.column().classes("gap-1 text-right items-end"):
                    ui.label(f"Challan Voucher #: {fee_id}").classes("font-mono font-black text-indigo-600 text-sm")
                    ui.label(f"Billing Term: {fee['semester']}")
                    ui.label(f"Issue Date: {created_str}")

            # Fee Itemization Table
            with ui.column().classes("w-full gap-2 mt-2"):
                ui.label("Fee Particulars Breakdown").classes("text-xs font-bold text-slate-400 uppercase tracking-wider")
                with ui.row().classes("w-full justify-between items-center border-b border-slate-100 pb-2 text-xs"):
                    ui.label("Tuition & Academic Credit Fee").classes("text-slate-700 font-semibold")
                    ui.label(f"${fee['amount'] * 0.85:.2f}").classes("text-slate-800 font-bold")
                with ui.row().classes("w-full justify-between items-center border-b border-slate-100 pb-2 text-xs"):
                    ui.label("Laboratory & Technology Infrastructure Services").classes("text-slate-700 font-semibold")
                    ui.label(f"${fee['amount'] * 0.10:.2f}").classes("text-slate-800 font-bold")
                with ui.row().classes("w-full justify-between items-center border-b border-slate-100 pb-2 text-xs"):
                    ui.label("Library, Sports & Examination Fund").classes("text-slate-700 font-semibold")
                    ui.label(f"${fee['amount'] * 0.05:.2f}").classes("text-slate-800 font-bold")

            # Grand Total
            with ui.row().classes("w-full justify-between items-center border-t-2 border-slate-200 pt-3 mt-1"):
                ui.label("Net Payable Balance:").classes("text-base font-extrabold text-slate-800")
                ui.label(f"${fee['amount']:.2f}").classes("text-2xl font-black text-indigo-600")

            # Status stamp
            with ui.row().classes("w-full justify-center mt-2"):
                ui.label(badge_label).classes(
                    f"border-2 border-{badge_color}-500 text-{badge_color}-600 "
                    f"px-6 py-1.5 rounded font-black tracking-widest text-sm "
                    f"transform rotate-1 bg-{badge_color}-50/40"
                )

            # Slip details if submitted
            if status == "submitted":
                with ui.card().classes("w-full p-4 bg-orange-50 border border-orange-200 rounded-xl mt-1 text-xs"):
                    ui.label("Submitted Bank Slip Information:").classes("font-extrabold text-orange-900 mb-1")
                    ui.label(f"• Bank Branch: {fee.get('slip_bank', '-')}")
                    ui.label(f"• Transaction Ref #: {fee.get('slip_ref', '-')}")
                    ui.label(f"• Deposit Date: {fee.get('slip_date', '-')}")
                    ui.label(f"• File Attached: {fee.get('slip_filename', 'scanned_challan.jpg')}")
                    ui.label("Awaiting final administrative verification and sign-off.").classes("text-orange-700 italic mt-1 font-semibold")

            # Action buttons
            with ui.row().classes("w-full justify-between items-center mt-4 pt-3 border-t border-slate-100"):
                ui.button("Close Voucher", on_click=dlg.close).props("flat")
                
                if status == "unpaid":
                    def proceed_to_upload():
                        dlg.close()
                        open_upload_slip_modal(fee_id)
                    ui.button("Upload Paid Bank Slip", icon="cloud_upload", on_click=proceed_to_upload).props("color=indigo")
                elif status == "paid":
                    ui.badge("Official Receipt Verified", color="green").classes("p-2 text-xs font-bold")

        dlg.open()

    # ─── Fee list ────────────────────────────────────────────────────────────
    def load_fees_data():
        table_container.clear()
        fees_cache.clear()

        try:
            fees_list = list(db.fees.find({"student_id": student_id}).sort("created_at", -1))
            for f in fees_list:
                fees_cache[f["fee_id"]] = f

            with table_container:
                if not fees_list:
                    with ui.card().classes(
                        "w-full p-8 items-center justify-center border-2 "
                        "border-dashed border-slate-200 rounded-xl bg-white shadow-sm"
                    ):
                        ui.icon("payments", size="md").classes("text-slate-300")
                        ui.label("No tuition fee vouchers issued.").classes("text-slate-400 font-bold mt-2")
                        ui.label(
                            "Semester vouchers will be generated by the Treasury / Admin office."
                        ).classes("text-xs text-slate-400 text-center font-medium mt-1")
                else:
                    with ui.card().classes("w-full p-6 bg-white shadow-md border border-slate-100 rounded-2xl"):
                        ui.label("Tuition Fee Vouchers Register") \
                            .classes("text-xl font-bold mb-4 text-slate-800")

                        for f in fees_list:
                            fid = f["fee_id"]
                            status = f.get("status", "unpaid")
                            created_str = (
                                f["created_at"].strftime("%Y-%m-%d")
                                if isinstance(f.get("created_at"), datetime) else "—"
                            )

                            color_map = {"paid": "green", "submitted": "orange", "unpaid": "red"}
                            badge_color = color_map.get(status, "red")
                            status_title = (
                                "Paid & Verified" if status == "paid" else
                                "Slip Under Review" if status == "submitted" else
                                "Unpaid Voucher"
                            )

                            with ui.row().classes(
                                "w-full items-center justify-between p-4 border border-slate-100 "
                                "hover:border-slate-200 rounded-xl mb-2 bg-white"
                            ):
                                with ui.column().classes("gap-0.5"):
                                    ui.label(f"{f['semester']} Tuition Fee") \
                                        .classes("font-extrabold text-slate-800 text-sm")
                                    ui.label(
                                        f"Challan #{fid}  •  Issued: {created_str}"
                                    ).classes("text-[10px] text-slate-400 font-bold uppercase tracking-wide")

                                with ui.row().classes("items-center gap-3"):
                                    ui.label(f"${f['amount']:.2f}") \
                                        .classes("text-lg font-black text-indigo-600")
                                    
                                    ui.badge(status_title, color=badge_color).classes("font-bold text-xs px-2 py-1")

                                    # Action 1: View voucher
                                    ui.button(
                                        "View Voucher", icon="receipt",
                                        on_click=lambda fid=fid: open_challan_modal(fid)
                                    ).props("flat dense color=primary").tooltip("View official 3-part bank voucher")

                                    # Action 2: Upload slip if unpaid
                                    if status == "unpaid":
                                        ui.button(
                                            "Upload Slip", icon="cloud_upload",
                                            on_click=lambda fid=fid: open_upload_slip_modal(fid)
                                        ).props("dense color=indigo").tooltip("Upload scanned paid voucher slip")

        except Exception as e:
            with table_container:
                ui.label(f"Error loading invoices: {e}").classes("text-red-500 font-bold p-4")

    # ─── Page Layout ─────────────────────────────────────────────────────────
    with ui.column().classes("w-full p-8 gap-6 bg-slate-50 min-h-screen"):
        with ui.column().classes("gap-1 mb-2"):
            with ui.row().classes("items-center gap-3"):
                ui.icon("receipt_long", size="sm").classes("text-3xl text-indigo-500 animate-pulse")
                ui.label("Challans & Tuition Vouchers") \
                    .classes("text-3xl font-extrabold text-slate-800 tracking-tight")
            ui.label(
                "Generate your semester fee voucher, pay at the designated bank branch, and upload the stamped receipt slip for admin verification."
            ).classes("text-slate-500 text-sm font-medium")

        # Step by Step Instructions Card
        with ui.row().classes("w-full items-start gap-4 p-5 bg-indigo-50/70 border border-indigo-100 rounded-2xl shadow-sm"):
            ui.icon("help_outline", size="sm").classes("text-indigo-600 mt-1 shrink-0")
            with ui.column().classes("gap-1"):
                ui.label("3-Step Fee Payment Procedure:").classes("font-extrabold text-indigo-900 text-sm")
                ui.label(
                    "1. Click 'View Voucher' to view your printable 3-part Challan with student details and bank collection account.\n"
                    "2. Deposit cash at the designated bank branch and get the voucher stamped by the bank teller.\n"
                    "3. Click 'Upload Slip' to submit the transaction reference and voucher scan. Admin will verify and mark your account as Paid."
                ).classes("text-xs text-indigo-800 leading-relaxed whitespace-pre-line")

        table_container.classes("w-full")
        load_fees_data()
