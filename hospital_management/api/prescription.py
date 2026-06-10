import frappe
import json
from frappe.utils import today


def calculate_quantity(frequency, duration_days):
    """Calculate medicine quantity from frequency and duration"""
    if not frequency or not duration_days:
        return 0
    if frequency == "SOS":
        return 1
    parts = frequency.split("-")
    doses_per_day = sum(1 for p in parts if p == "1")
    return doses_per_day * int(duration_days)


@frappe.whitelist(allow_guest=True)
def create_prescription(patient, doctor, encounter=None,
                        prescription_date=None, medicines=None, notes=None):
    """Create prescription with auto-calculated quantities and amounts"""
    try:
        if isinstance(medicines, str):
            medicines = json.loads(medicines)

        doc = frappe.new_doc("Prescription")
        doc.patient = patient
        doc.doctor = doctor
        doc.encounter = encounter
        doc.prescription_date = prescription_date or today()
        doc.notes = notes
        doc.status = "Active"

        total_amount = 0

        for med in (medicines or []):
            # Fetch unit price from Medicine Master
            unit_price = frappe.db.get_value(
                "Medicine Master", med.get("medicine"), "unit_price"
            ) or 0

            # Calculate quantity
            quantity = med.get("quantity") or calculate_quantity(
                med.get("frequency"), med.get("duration_days")
            )

            amount = quantity * unit_price
            total_amount += amount

            doc.append("medicines", {
                "medicine": med.get("medicine"),
                "dosage": med.get("dosage"),
                "frequency": med.get("frequency"),
                "duration_days": med.get("duration_days"),
                "timing": med.get("timing"),
                "quantity": quantity,
                "unit_price": unit_price,
                "amount": amount
            })

        doc.total_amount = total_amount
        doc.insert(ignore_permissions=True)

        # Deduct stock for each medicine
        for item in doc.medicines:
            if item.medicine and item.quantity:
                med_doc = frappe.get_doc("Medicine Master", item.medicine)
                if med_doc.stock_quantity >= item.quantity:
                    med_doc.stock_quantity -= item.quantity
                    med_doc.save(ignore_permissions=True)

        # Link to encounter
        if encounter:
            frappe.db.set_value("Encounter", encounter, "prescription", doc.name)

        frappe.db.commit()
        return {
            "success": True,
            "data": doc.as_dict(),
            "total_amount": total_amount,
            "message": "Prescription created successfully"
        }
    except Exception as e:
        frappe.db.rollback()
        frappe.log_error(frappe.get_traceback(), "Create Prescription Error")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_all_prescriptions(patient=None):
    """Get all prescriptions, optionally filtered by patient"""
    try:
        filters = {}
        if patient:
            filters["patient"] = patient

        prescriptions = frappe.get_all(
            "Prescription",
            filters=filters,
            fields=["name", "patient", "patient_name", "doctor",
                    "prescription_date", "status", "total_amount"],
            order_by="prescription_date desc"
        )

        for pres in prescriptions:
            if pres.get("doctor"):
                pres["doctor_name"] = frappe.db.get_value("Doctor", pres["doctor"], "doctor_name")
            pres["medicines"] = frappe.get_all(
                "Prescription Item",
                filters={"parent": pres["name"]},
                fields=["medicine", "dosage", "frequency",
                        "duration_days", "quantity", "amount"]
            )

        return {"success": True, "data": prescriptions, "count": len(prescriptions)}
    except Exception as e:
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_prescription_details(prescription):
    """Get prescription details"""
    try:
        doc = frappe.get_doc("Prescription", prescription)
        return {"success": True, "data": doc.as_dict()}
    except Exception as e:
        return {"success": False, "error": str(e)}
    



@frappe.whitelist(allow_guest=True)
def update_prescription_status(prescription=None, status=None, **kwargs):
    """Update prescription status - auto-adds to bill when completed"""
    try:
        if not prescription:
            prescription = kwargs.get('prescription') or frappe.form_dict.get('prescription')
        if not status:
            status = kwargs.get('status') or frappe.form_dict.get('status')
        
        if not prescription:
            return {"success": False, "error": "Prescription parameter is required"}
        if not status:
            return {"success": False, "error": "status parameter is required"}
        
        allowed_statuses = ["Pending","Completed"]
        if status not in allowed_statuses:
            return {"success": False, "error": f"Invalid status: {status}"}
        
        if not frappe.db.exists("Prescription", prescription):
            return {"success": False, "error": f"Prescription {prescription} not found"}
        
        # Update status
        frappe.db.sql("""
            UPDATE `tabPrescription`
            SET status = %s, modified = NOW(), modified_by = 'Administrator'
            WHERE name = %s
        """, (status, prescription))
        
        frappe.db.commit()
        
        # AUTO-ADD TO BILL when marked as Completed
        bill_update = None
        if status == "Completed":
            bill_update = add_prescription_to_existing_bill(prescription)
        
        new_status = frappe.db.get_value("Prescription", prescription, "status")
        
        message = f"Status updated to {new_status}"
        if bill_update:
            message += f" • Added ₹{bill_update['added_amount']} to {bill_update['bill']}"
        
        return {
            "success": True, 
            "data": {"name": prescription, "status": new_status},
            "bill_update": bill_update,
            "message": message
        }
    except Exception as e:
        frappe.db.rollback()
        frappe.log_error(frappe.get_traceback(), "Prescription Status Update Error")
        return {"success": False, "error": str(e)}

def add_prescription_to_existing_bill(prescription_name):
    """
    Add a completed Prescription to existing bill for the patient's encounter
    This is called when a Prescription is marked as completed
    """
    try:
        # Get Prescription details
        pr = frappe.db.get_value("Prescription", prescription_name, 
            ["patient", "encounter", "charges", "billed", "payment_status"], 
            as_dict=True
        )
        
        if not pr:
            return None
        
        # Skip if already billed
        if pr.billed:
            return None
        
        # Try to find bill for this encounter
        bill_name = None
        if pr.encounter:
            bill_name = frappe.db.get_value("Encounter", pr.encounter, "billing")
        
        if not bill_name:
            return None  # No bill yet, will be included when bill is generated
        
        # Get the bill
        bill = frappe.get_doc("Billing", bill_name)
        
        # Add pr charges to existing bill
        old_pr_charges = safe_float(bill.pr_charges, 0)
        new_pr_charges = old_pr_charges + safe_float(pr.charges, 0)
        old_total = safe_float(bill.total_amount, 0)
        new_total = old_total + safe_float(pr.charges, 0)
        
        # Calculate new pending amount
        amount_paid = safe_float(bill.amount_paid, 0)
        new_pending = new_total - amount_paid
        
        # Update bill via SQL to bypass validation
        frappe.db.sql("""
            UPDATE `tabBilling`
            SET pr_charges = %s, 
                total_amount = %s, 
                pending_amount = %s,
                payment_status = CASE 
                    WHEN %s = 0 THEN 'Paid'
                    WHEN %s = %s THEN 'Unpaid'
                    ELSE 'Partial Payment'
                END,
                modified = NOW()
            WHERE name = %s
        """, (new_pr_charges, new_total, new_pending, new_pending, amount_paid, 0, bill_name))
        
        # Mark Prescription as billed
        frappe.db.set_value("Prescription", prescription_name, "billed", 1)
        
        frappe.db.commit()
        
        return {
            "bill": bill_name,
            "added_amount": pr.charges,
            "new_total": new_total,
            "new_pending": new_pending
        }
    except Exception as e:
        frappe.log_error(f"Add pr to bill failed: {str(e)}", "pr to Bill Error")
        return None











@frappe.whitelist(allow_guest=True)
def update_prescription_payment(prescription, payment_status, amount_paid=None):
    """Complete prescription - stores paid amount for billing deduction"""
    try:
        if not frappe.db.exists("Prescription", prescription):
            return {"success": False, "error": "Prescription not found"}
        
        total = float(frappe.db.get_value("Prescription", prescription, "total_amount") or 0)
        
        if payment_status == "Paid":
            paid = total
            status = "Completed"
        elif payment_status == "Partial Payment":
            paid = float(amount_paid or 0)
            if paid <= 0:
                paid = total / 2
            if paid >= total:
                paid = total
                payment_status = "Paid"
                status = "Completed"
            else:
                status = "Partial Payment"
        else:
            paid = 0
            status = "Active"
        
        remaining = total - paid
        
        # Store status and paid amount in notes field (for billing to read)
        frappe.db.sql("""
            UPDATE `tabPrescription`
            SET status = %s, notes = %s, modified = NOW()
            WHERE name = %s
        """, (status, str(paid), prescription))
        
        frappe.db.commit()
        
        return {
            "success": True,
            "data": {
                "prescription": prescription,
                "status": status,
                "payment_status": payment_status,
                "total": total,
                "paid": paid,
                "remaining": remaining,
            },
            "message": "Prescription " + status.lower()
        }
    except Exception as e:
        frappe.db.rollback()
        frappe.log_error(frappe.get_traceback(), "Prescription Payment Error")
        return {"success": False, "error": str(e)}
