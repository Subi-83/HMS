"""
Professional Billing API - Encounter-based with follow-up fee waiver
"""
import frappe
import json
import math
from frappe.utils import today, add_days, getdate, nowdate


def safe_float(value, default=0.0):
    if value is None or value == '':
        return default
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def safe_int(value, default=0):
    if value is None or value == '':
        return default
    try:
        return int(float(value))
    except (ValueError, TypeError):
        return default


def check_followup_fee(patient, doctor, visit_date):
    """
    3-Day Follow-Up Rule:
    If patient visited SAME doctor within last 3 days AND paid consultation fee,
    then this visit's consultation fee = 0
    """
    try:
        visit = getdate(visit_date)
        three_days_ago = add_days(visit, -3)
        
        recent_paid = frappe.db.sql("""
            SELECT e.name, e.encounter_date, b.consultation_fee
            FROM `tabEncounter` e
            INNER JOIN `tabBilling` b ON b.encounter = e.name
            WHERE e.patient = %s
            AND e.doctor = %s
            AND e.encounter_date >= %s
            AND e.encounter_date <= %s
            AND e.status = 'Completed'
            AND b.consultation_fee > 0
            ORDER BY e.encounter_date DESC
            LIMIT 1
        """, (patient, doctor, three_days_ago, visit), as_dict=True)
        
        if recent_paid:
            return True, str(recent_paid[0].encounter_date)
        return False, None
    except Exception as e:
        frappe.log_error(str(e), "Follow-up Check Error")
        return False, None


@frappe.whitelist(allow_guest=True)
def get_all_billings(filters=None):
    """Get all billings with enriched data"""
    try:
        query_filters = {}
        if filters:
            if isinstance(filters, str):
                filters = json.loads(filters)
            query_filters = filters

        billings = frappe.get_all(
            "Billing",
            filters=query_filters,
            fields=["name", "patient", "patient_name", "encounter",
                    "billing_date", "consultation_fee", "medicine_charges",
                    "lab_charges", "other_charges", "discount", "total_amount", 
                    "amount_paid", "pending_amount", "payment_status"],
            order_by="billing_date desc, creation desc"
        )

        for bill in billings:
            bill["payments"] = frappe.get_all(
                "Payment History",
                filters={"parent": bill["name"]},
                fields=["payment_date", "amount", "mode", "remarks"],
                order_by="payment_date desc"
            )
            
            if bill.get("encounter"):
                enc = frappe.db.get_value(
                    "Encounter", bill["encounter"],
                    ["doctor", "encounter_date", "diagnosis", "chief_complaint"],
                    as_dict=True
                )
                if enc:
                    bill["encounter_date"] = enc.get("encounter_date")
                    bill["diagnosis"] = enc.get("diagnosis")
                    bill["chief_complaint"] = enc.get("chief_complaint")
                    if enc.get("doctor"):
                        bill["doctor"] = enc["doctor"]
                        bill["doctor_name"] = frappe.db.get_value(
                            "Doctor", enc["doctor"], "doctor_name"
                        )

        return {"success": True, "data": billings, "count": len(billings)}
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Get All Billings Error")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_unbilled_encounters():
    """Get completed encounters that don't have a bill yet"""
    try:
        encounters = frappe.db.sql("""
            SELECT 
                e.name, e.patient, e.patient_name, e.doctor, e.encounter_date,
                e.diagnosis, e.chief_complaint, e.appointment, e.prescription,
                d.doctor_name, d.consultation_fee,
                p.patient_name as patient_full_name, p.age, p.gender, p.phone
            FROM `tabEncounter` e
            LEFT JOIN `tabDoctor` d ON d.name = e.doctor
            LEFT JOIN `tabPatient` p ON p.name = e.patient
            WHERE e.status = 'Completed'
            AND (e.billing IS NULL OR e.billing = '')
            ORDER BY e.encounter_date DESC, e.creation DESC
        """, as_dict=True)
        
        for enc in encounters:
            medicine_total = 0
            if enc.get("prescription"):
                medicine_total = safe_float(frappe.db.get_value(
                    "Prescription", enc["prescription"], "total_amount"
                ), 0)
            
            lab_charges = frappe.db.sql("""
                SELECT COALESCE(SUM(charges - amount_paid), 0) as pending
                FROM `tabLab Test`
                WHERE encounter = %s AND payment_status != 'Paid'
            """, enc["name"], as_dict=True)
            lab_pending = safe_float(lab_charges[0]["pending"] if lab_charges else 0, 0)
            
            consultation_fee = safe_float(enc.get("consultation_fee"), 0)
            
            # Check 3-day follow-up rule
            is_followup = False
            patient_id = enc.get("patient")
            doctor_id = enc.get("doctor")
            
            if patient_id and doctor_id and enc.get("encounter_date"):
                is_followup, prev_date = check_followup_fee(
                    patient_id, doctor_id, enc.get("encounter_date")
                )
                if is_followup:
                    consultation_fee = 0
            
            enc["consultation_fee"] = consultation_fee
            enc["medicine_charges"] = medicine_total
            enc["lab_charges"] = lab_pending
            enc["estimated_total"] = consultation_fee + medicine_total + lab_pending
            enc["is_followup"] = is_followup
        
        return {"success": True, "data": encounters}
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Get Unbilled Encounters Error")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_billing_details(billing):
    """Get full billing details"""
    try:
        bill = frappe.get_doc("Billing", billing).as_dict()
        
        if bill.get("patient"):
            patient = frappe.db.get_value(
                "Patient", bill["patient"],
                ["patient_name", "age", "gender", "phone", "email", "blood_group", "address"],
                as_dict=True
            )
            if patient:
                bill["patient_details"] = patient
        
        if bill.get("encounter"):
            enc = frappe.get_doc("Encounter", bill["encounter"]).as_dict()
            bill["encounter_details"] = {
                "name": enc["name"],
                "encounter_date": enc.get("encounter_date"),
                "chief_complaint": enc.get("chief_complaint"),
                "diagnosis": enc.get("diagnosis"),
                "notes": enc.get("notes"),
            }
            
            if enc.get("doctor"):
                doctor = frappe.db.get_value(
                    "Doctor", enc["doctor"],
                    ["doctor_name", "specialization", "consultation_fee"],
                    as_dict=True
                )
                if doctor:
                    bill["doctor_details"] = doctor
            
            if enc.get("prescription"):
                pres = frappe.get_doc("Prescription", enc["prescription"]).as_dict()
                bill["prescription_details"] = {
                    "name": pres["name"],
                    "total_amount": pres.get("total_amount", 0),
                    "medicines": pres.get("medicines", []),
                }
            
            lab_tests = frappe.get_all(
                "Lab Test",
                filters={"encounter": enc["name"]},
                fields=["name", "test_name", "test_date", "charges", 
                        "amount_paid", "status", "payment_status", "result"]
            )
            bill["lab_tests"] = lab_tests
        
        return {"success": True, "data": bill}
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Get Billing Details Error")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def generate_bill_from_encounter(encounter, other_charges=0, discount=0):
    """Generate bill with 3-day follow-up fee waiver"""
    try:
        enc = frappe.get_doc("Encounter", encounter)
        
        if enc.billing:
            return {
                "success": False,
                "error": f"Bill already exists: {enc.billing}",
                "existing_bill": enc.billing,
            }
        
        # Get consultation fee with follow-up check
        is_followup, prev_date = check_followup_fee(
            enc.patient, enc.doctor, enc.encounter_date
        )
        
        if is_followup:
            consultation_fee = 0
        else:
            consultation_fee = safe_float(
                frappe.db.get_value("Doctor", enc.doctor, "consultation_fee"), 0
            )
        
        # Medicine charges - deduct amount already paid at pharmacy
        medicine_charges = 0
        if enc.prescription:
            pres_data = frappe.db.get_value(
                "Prescription", enc.prescription, 
                ["total_amount", "status", "notes"], 
                as_dict=True
            )
            if pres_data:
                pres_total = safe_float(pres_data.get("total_amount"), 0)
                pres_status = pres_data.get("status") or "Active"
                # Paid amount stored in notes field
                paid_at_pharmacy = safe_float(pres_data.get("notes"), 0)
                
                if pres_status == "Completed" and paid_at_pharmacy >= pres_total:
                    # Fully paid at pharmacy
                    medicine_charges = 0
                elif pres_status == "Partial Payment" and paid_at_pharmacy > 0:
                    # Partially paid - bill only the remaining
                    medicine_charges = pres_total - paid_at_pharmacy
                else:
                    # Not paid - full amount in bill
                    medicine_charges = pres_total
        
        # Lab charges
        all_unpaid_labs = frappe.get_all(
            "Lab Test",
            filters={
                "patient": enc.patient,
                "payment_status": ["in", ["Unpaid", "Partial Payment"]],
                "status": ["!=", "Cancelled"]
            },
            fields=["name", "charges", "amount_paid", "encounter"]
        )
        
        lab_tests_to_bill = []
        lab_charges = 0
        for lt in all_unpaid_labs:
            if lt.get("encounter") == encounter or not lt.get("encounter"):
                pending = safe_float(lt.get("charges"), 0) - safe_float(lt.get("amount_paid"), 0)
                if pending > 0:
                    lab_charges += pending
                    lab_tests_to_bill.append(lt["name"])
        
        other_charges = safe_float(other_charges, 0)
        discount = safe_float(discount, 0)
        
        total = consultation_fee + medicine_charges + lab_charges + other_charges - discount
        if total < 0:
            total = 0
        
        bill = frappe.new_doc("Billing")
        bill.patient = enc.patient
        bill.encounter = encounter
        bill.billing_date = today()
        bill.consultation_fee = consultation_fee
        bill.medicine_charges = medicine_charges
        bill.lab_charges = lab_charges
        bill.other_charges = other_charges
        bill.discount = discount
        bill.total_amount = total
        bill.amount_paid = 0
        bill.pending_amount = total
        if total == 0:
            bill.payment_status = "Paid"
            bill.pending_amount = 0
        else:
            bill.payment_status = "Unpaid"
        bill.insert(ignore_permissions=True)
        
        frappe.db.set_value("Encounter", encounter, "billing", bill.name)
        
        for lt_name in lab_tests_to_bill:
            frappe.db.set_value("Lab Test", lt_name, "billed", 1)
        
        frappe.db.commit()
        
        return {
            "success": True,
            "data": {
                "billing_id": bill.name,
                "consultation_fee": consultation_fee,
                "medicine_charges": medicine_charges,
                "lab_charges": lab_charges,
                "total_amount": total,
                "is_followup": is_followup,
            },
            "message": f"Bill generated: {bill.name}" + (" (Follow-up - fee waived)" if is_followup else "")
        }
    except Exception as e:
        frappe.db.rollback()
        frappe.log_error(frappe.get_traceback(), "Generate Bill Error")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def add_payment(billing, amount, mode, payment_date=None, remarks=None):
    """Add payment to bill"""
    try:
        bill = frappe.get_doc("Billing", billing)
        amount = safe_float(amount, 0)
        
        if amount <= 0:
            return {"success": False, "error": "Amount must be greater than 0"}
        
        if amount > bill.pending_amount:
            return {"success": False, "error": f"Amount exceeds pending ({bill.pending_amount})"}
        
        bill.append("payments", {
            "payment_date": payment_date or today(),
            "amount": amount,
            "mode": mode,
            "remarks": remarks
        })
        
        bill.amount_paid = sum(safe_float(p.amount, 0) for p in bill.payments)
        bill.pending_amount = bill.total_amount - bill.amount_paid
        
        if bill.amount_paid == 0:
            bill.payment_status = "Unpaid"
        elif bill.pending_amount > 0:
            bill.payment_status = "Partial Payment"
        else:
            bill.payment_status = "Paid"
            if bill.encounter:
                lab_tests = frappe.get_all(
                    "Lab Test",
                    filters={"patient": bill.patient, "payment_status": ["!=", "Paid"], "billed": 1},
                    fields=["name", "charges"]
                )
                for lt in lab_tests:
                    frappe.db.set_value("Lab Test", lt.name, "payment_status", "Paid")
                    frappe.db.set_value("Lab Test", lt.name, "amount_paid", lt.charges)
        
        bill.save(ignore_permissions=True)
        frappe.db.commit()
        
        return {
            "success": True,
            "data": {
                "billing": billing,
                "amount_paid": bill.amount_paid,
                "pending_amount": bill.pending_amount,
                "payment_status": bill.payment_status
            },
            "message": f"Payment of ₹{amount} recorded"
        }
    except Exception as e:
        frappe.db.rollback()
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_billing_stats():
    """Get billing statistics"""
    try:
        stats = frappe.db.sql("""
            SELECT 
                COUNT(*) as total_bills,
                COALESCE(SUM(total_amount), 0) as total_revenue,
                COALESCE(SUM(amount_paid), 0) as total_collected,
                COALESCE(SUM(pending_amount), 0) as total_pending,
                SUM(CASE WHEN payment_status = 'Paid' THEN 1 ELSE 0 END) as paid_count,
                SUM(CASE WHEN payment_status = 'Partial Payment' THEN 1 ELSE 0 END) as partial_count,
                SUM(CASE WHEN payment_status = 'Unpaid' THEN 1 ELSE 0 END) as unpaid_count
            FROM `tabBilling`
        """, as_dict=True)
        
        today_stats = frappe.db.sql("""
            SELECT COUNT(*) as today_bills, COALESCE(SUM(total_amount), 0) as today_revenue
            FROM `tabBilling` WHERE billing_date = CURDATE()
        """, as_dict=True)
        
        unbilled = frappe.db.sql("""
            SELECT COUNT(*) as count FROM `tabEncounter`
            WHERE status = 'Completed' AND (billing IS NULL OR billing = '')
        """, as_dict=True)
        
        result = stats[0] if stats else {}
        result.update(today_stats[0] if today_stats else {})
        result["unbilled_encounters"] = unbilled[0]["count"] if unbilled else 0
        
        return {"success": True, "data": result}
    except Exception as e:
        return {"success": False, "error": str(e)}
