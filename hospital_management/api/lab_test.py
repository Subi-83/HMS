"""
Lab Test API - With auto-billing integration
"""
import frappe
import json
from frappe.utils import today, nowdate


def safe_float(value, default=0.0):
    if value is None or value == '':
        return default
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


@frappe.whitelist(allow_guest=True)
def get_all_lab_test_masters():
    try:
        tests = frappe.get_all(
            "Lab Test Master",
            filters={"status": "Active"},
            fields=["name", "test_name", "standard_charges", "description"],
            order_by="test_name asc"
        )
        return {"success": True, "data": tests, "count": len(tests)}
    except Exception as e:
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_all_lab_tests(patient=None, status=None, payment_status=None):
    try:
        filters = {}
        if patient:
            filters["patient"] = patient
        if status and status != "all":
            filters["status"] = status
        if payment_status and payment_status != "all":
            filters["payment_status"] = payment_status

        tests = frappe.get_all(
            "Lab Test",
            filters=filters,
            fields=["name", "patient", "patient_name", "doctor",
                    "test_name", "test_date", "charges", "status",
                    "payment_status", "amount_paid", "result",
                    "encounter", "notes", "billed"],
            order_by="test_date desc, creation desc"
        )

        for test in tests:
            test["pending_amount"] = safe_float(test.get("charges"), 0) - safe_float(test.get("amount_paid"), 0)
            if test.get("doctor"):
                test["doctor_name"] = frappe.db.get_value("Doctor", test["doctor"], "doctor_name")

        return {"success": True, "data": tests, "count": len(tests)}
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Get Lab Tests Error")
        return {"success": False, "error": str(e)}


def add_lab_to_existing_bill(lab_test_name):
    """
    Add a completed lab test to existing bill for the patient's encounter
    This is called when a lab test is marked as completed
    """
    try:
        # Get lab test details
        lab = frappe.db.get_value("Lab Test", lab_test_name, 
            ["patient", "encounter", "charges", "billed", "payment_status"], 
            as_dict=True
        )
        
        if not lab:
            return None
        
        # Skip if already billed
        if lab.billed:
            return None
        
        # Try to find bill for this encounter
        bill_name = None
        if lab.encounter:
            bill_name = frappe.db.get_value("Encounter", lab.encounter, "billing")
        
        if not bill_name:
            return None  # No bill yet, will be included when bill is generated
        
        # Get the bill
        bill = frappe.get_doc("Billing", bill_name)
        
        # Add lab charges to existing bill
        old_lab_charges = safe_float(bill.lab_charges, 0)
        new_lab_charges = old_lab_charges + safe_float(lab.charges, 0)
        old_total = safe_float(bill.total_amount, 0)
        new_total = old_total + safe_float(lab.charges, 0)
        
        # Calculate new pending amount
        amount_paid = safe_float(bill.amount_paid, 0)
        new_pending = new_total - amount_paid
        
        # Update bill via SQL to bypass validation
        frappe.db.sql("""
            UPDATE `tabBilling`
            SET lab_charges = %s, 
                total_amount = %s, 
                pending_amount = %s,
                payment_status = CASE 
                    WHEN %s = 0 THEN 'Paid'
                    WHEN %s = %s THEN 'Unpaid'
                    ELSE 'Partial Payment'
                END,
                modified = NOW()
            WHERE name = %s
        """, (new_lab_charges, new_total, new_pending, new_pending, amount_paid, 0, bill_name))
        
        # Mark lab test as billed
        frappe.db.set_value("Lab Test", lab_test_name, "billed", 1)
        
        frappe.db.commit()
        
        return {
            "bill": bill_name,
            "added_amount": lab.charges,
            "new_total": new_total,
            "new_pending": new_pending
        }
    except Exception as e:
        frappe.log_error(f"Add lab to bill failed: {str(e)}", "Lab to Bill Error")
        return None


@frappe.whitelist(allow_guest=True)
def update_lab_test_status(lab_test=None, status=None, payment_status=None, amount_paid=None, **kwargs):
    """Update lab test status with optional payment info"""
    try:
        if not lab_test:
            lab_test = kwargs.get('lab_test') or frappe.form_dict.get('lab_test')
        if not status:
            status = kwargs.get('status') or frappe.form_dict.get('status')
        if not payment_status:
            payment_status = kwargs.get('payment_status') or frappe.form_dict.get('payment_status')
        if amount_paid is None:
            amount_paid = kwargs.get('amount_paid') or frappe.form_dict.get('amount_paid')
        
        if not lab_test:
            return {"success": False, "error": "lab_test parameter is required"}
        if not status:
            return {"success": False, "error": "status parameter is required"}
        
        allowed_statuses = ["Pending", "In Progress", "Completed", "Cancelled"]
        if status not in allowed_statuses:
            return {"success": False, "error": f"Invalid status: {status}"}
        
        if not frappe.db.exists("Lab Test", lab_test):
            return {"success": False, "error": f"Lab Test {lab_test} not found"}
        
        # Get current lab test data
        charges = safe_float(frappe.db.get_value("Lab Test", lab_test, "charges"), 0)
        
        # Update status
        frappe.db.sql("""
            UPDATE `tabLab Test`
            SET status = %s, modified = NOW(), modified_by = 'Administrator'
            WHERE name = %s
        """, (status, lab_test))
        
        # Handle payment when completing
        if status == "Completed" and payment_status:
            paid_amount = 0
            
            if payment_status == "Paid":
                paid_amount = charges
            elif payment_status == "Partial Payment":
                paid_amount = safe_float(amount_paid, 0)
                if paid_amount <= 0:
                    paid_amount = charges / 2
                if paid_amount > charges:
                    paid_amount = charges
            
            frappe.db.sql("""
                UPDATE `tabLab Test`
                SET payment_status = %s, amount_paid = %s
                WHERE name = %s
            """, (payment_status, paid_amount, lab_test))
            
            # Update linked billing if exists
            encounter = frappe.db.get_value("Lab Test", lab_test, "encounter")
            if encounter:
                bill_name = frappe.db.get_value("Encounter", encounter, "billing")
                if bill_name:
                    # Recalculate bill lab charges
                    total_lab = frappe.db.sql("""
                        SELECT COALESCE(SUM(charges), 0) as total_charges,
                               COALESCE(SUM(amount_paid), 0) as total_paid
                        FROM `tabLab Test`
                        WHERE encounter = %s AND status != 'Cancelled'
                    """, encounter, as_dict=True)
                    
                    if total_lab:
                        lab_charges = safe_float(total_lab[0].total_charges, 0)
                        
                        # Update bill
                        bill = frappe.get_doc("Billing", bill_name)
                        old_lab = safe_float(bill.lab_charges, 0)
                        
                        bill.lab_charges = lab_charges
                        bill.total_amount = (
                            safe_float(bill.consultation_fee, 0) +
                            safe_float(bill.medicine_charges, 0) +
                            lab_charges +
                            safe_float(bill.other_charges, 0) -
                            safe_float(bill.discount, 0)
                        )
                        bill.pending_amount = bill.total_amount - safe_float(bill.amount_paid, 0)
                        
                        if bill.pending_amount <= 0:
                            bill.payment_status = "Paid"
                            bill.pending_amount = 0
                        elif safe_float(bill.amount_paid, 0) > 0:
                            bill.payment_status = "Partial Payment"
                        else:
                            bill.payment_status = "Unpaid"
                        
                        bill.save(ignore_permissions=True)
            
            # Mark as billed
            frappe.db.set_value("Lab Test", lab_test, "billed", 1)
        
        frappe.db.commit()
        
        new_status = frappe.db.get_value("Lab Test", lab_test, "status")
        new_payment = frappe.db.get_value("Lab Test", lab_test, "payment_status")
        
        message = f"Status updated to {new_status}"
        if payment_status:
            message += f" • Payment: {new_payment}"
        
        return {
            "success": True, 
            "data": {"name": lab_test, "status": new_status, "payment_status": new_payment},
            "message": message
        }
    except Exception as e:
        frappe.db.rollback()
        frappe.log_error(frappe.get_traceback(), "Lab Test Status Update Error")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_lab_test_details(lab_test):
    try:
        doc = frappe.get_doc("Lab Test", lab_test).as_dict()
        
        if doc.get("patient"):
            patient = frappe.db.get_value(
                "Patient", doc["patient"],
                ["patient_name", "age", "gender", "phone", "blood_group"],
                as_dict=True
            )
            if patient:
                doc["patient_details"] = patient
        
        if doc.get("doctor"):
            doctor = frappe.db.get_value(
                "Doctor", doc["doctor"],
                ["doctor_name", "specialization"],
                as_dict=True
            )
            if doctor:
                doc["doctor_details"] = doctor
        
        doc["pending_amount"] = safe_float(doc.get("charges"), 0) - safe_float(doc.get("amount_paid"), 0)
        
        return {"success": True, "data": doc}
    except Exception as e:
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def create_lab_test(patient, doctor, test_name, encounter=None,
                    test_date=None, charges=None, notes=None):
    try:
        if not charges:
            charges = safe_float(
                frappe.db.get_value("Lab Test Master", test_name, "standard_charges"),
                0
            )

        doc = frappe.new_doc("Lab Test")
        doc.patient = patient
        doc.doctor = doctor
        doc.encounter = encounter
        doc.test_name = test_name
        doc.test_date = test_date or today()
        doc.charges = charges
        doc.status = "Pending"
        doc.payment_status = "Unpaid"
        doc.amount_paid = 0
        doc.notes = notes
        doc.billed = 0
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
        
        return {
            "success": True, 
            "data": doc.as_dict(), 
            "message": f"Lab test ordered: ₹{charges}"
        }
    except Exception as e:
        frappe.db.rollback()
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def update_lab_test_payment(lab_test, amount_paid, payment_mode="Cash", remarks=None):
    try:
        doc = frappe.get_doc("Lab Test", lab_test)
        amount_paid = safe_float(amount_paid, 0)
        
        if amount_paid < 0:
            return {"success": False, "error": "Amount cannot be negative"}
        
        old_amount_paid = safe_float(doc.amount_paid, 0)
        new_total_paid = old_amount_paid + amount_paid
        
        if new_total_paid > doc.charges:
            new_total_paid = doc.charges
        
        doc.amount_paid = new_total_paid
        
        if new_total_paid == 0:
            doc.payment_status = "Unpaid"
        elif new_total_paid >= doc.charges:
            doc.payment_status = "Paid"
        else:
            doc.payment_status = "Partial Payment"
        
        doc.save(ignore_permissions=True)
        frappe.db.commit()
        
        return {
            "success": True,
            "data": doc.as_dict(),
            "message": f"Payment of ₹{amount_paid} recorded"
        }
    except Exception as e:
        frappe.db.rollback()
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_lab_stats():
    try:
        stats = frappe.db.sql("""
            SELECT 
                COUNT(*) as total_tests,
                SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END) as pending_count,
                SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END) as in_progress_count,
                SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END) as completed_count,
                SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END) as cancelled_count
            FROM `tabLab Test`
        """, as_dict=True)
        return {"success": True, "data": stats[0] if stats else {}}
    except Exception as e:
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_patient_unpaid_lab_tests(patient):
    try:
        tests = frappe.get_all(
            "Lab Test",
            filters={
                "patient": patient,
                "payment_status": ["in", ["Unpaid", "Partial Payment"]],
                "status": ["!=", "Cancelled"]
            },
            fields=["name", "test_name", "test_date", "charges", "amount_paid", 
                    "payment_status", "encounter"],
            order_by="test_date desc"
        )
        
        for t in tests:
            t["pending_amount"] = safe_float(t.get("charges"), 0) - safe_float(t.get("amount_paid"), 0)
        
        total_pending = sum(t["pending_amount"] for t in tests)
        
        return {
            "success": True,
            "data": tests,
            "total_pending": total_pending,
            "count": len(tests)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def sync_all_completed_labs_to_bills():
    """
    Utility function to sync all completed lab tests to their respective bills
    Use this to fix existing data
    """
    try:
        # Find all completed but unbilled lab tests
        unbilled_completed = frappe.db.sql("""
            SELECT name, patient, encounter, charges
            FROM `tabLab Test`
            WHERE status = 'Completed'
            AND (billed = 0 OR billed IS NULL)
            AND encounter IS NOT NULL
            AND encounter != ''
        """, as_dict=True)
        
        results = []
        for lab in unbilled_completed:
            result = add_lab_to_existing_bill(lab.name)
            if result:
                results.append({
                    "lab_test": lab.name,
                    "added_to_bill": result["bill"],
                    "amount": result["added_amount"]
                })
        
        return {
            "success": True,
            "count": len(results),
            "synced": results,
            "message": f"Synced {len(results)} lab tests to bills"
        }
    except Exception as e:
        frappe.db.rollback()
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def cancel_lab_test(lab_test):
    """Cancel a lab test and update billing"""
    try:
        if not frappe.db.exists("Lab Test", lab_test):
            return {"success": False, "error": "Lab Test not found"}
        
        # Update status to Cancelled and payment to Unpaid
        frappe.db.sql("""
            UPDATE `tabLab Test`
            SET status = 'Cancelled', 
                payment_status = 'Unpaid',
                amount_paid = 0,
                modified = NOW()
            WHERE name = %s
        """, lab_test)
        
        # Remove from billing if billed
        encounter = frappe.db.get_value("Lab Test", lab_test, "encounter")
        charges = safe_float(frappe.db.get_value("Lab Test", lab_test, "charges"), 0)
        
        if encounter:
            bill_name = frappe.db.get_value("Encounter", encounter, "billing")
            if bill_name:
                bill = frappe.get_doc("Billing", bill_name)
                # Reduce lab charges
                bill.lab_charges = safe_float(bill.lab_charges, 0) - charges
                if bill.lab_charges < 0:
                    bill.lab_charges = 0
                # Recalculate total
                bill.total_amount = (
                    safe_float(bill.consultation_fee, 0) +
                    safe_float(bill.medicine_charges, 0) +
                    bill.lab_charges +
                    safe_float(bill.other_charges, 0) -
                    safe_float(bill.discount, 0)
                )
                bill.pending_amount = bill.total_amount - safe_float(bill.amount_paid, 0)
                if bill.pending_amount < 0:
                    bill.pending_amount = 0
                if bill.pending_amount <= 0:
                    bill.payment_status = "Paid"
                elif safe_float(bill.amount_paid, 0) > 0:
                    bill.payment_status = "Partial Payment"
                else:
                    bill.payment_status = "Unpaid"
                bill.save(ignore_permissions=True)
        
        # Unmark as billed
        frappe.db.set_value("Lab Test", lab_test, "billed", 0)
        frappe.db.commit()
        
        return {"success": True, "message": "Lab test cancelled"}
    except Exception as e:
        frappe.db.rollback()
        return {"success": False, "error": str(e)}
