import frappe
from hospital_management.api.auth import is_current_user_doctor, get_current_doctor_id
import json
from frappe.utils import today, nowdate


@frappe.whitelist(allow_guest=True)
def get_all_appointments(filters=None):
    """Get all appointments with optional filters"""
    try:
        query_filters = {}
        if filters:
            if isinstance(filters, str):
                filters = json.loads(filters)
            query_filters = filters

                # [DOCTOR SCOPE] If a Doctor user is calling, restrict to their records
        if is_current_user_doctor():
            did = get_current_doctor_id()
            if not did:
                return {"success": True, "data": [], "count": 0}
            if not isinstance(query_filters, dict):
                query_filters = {}
            query_filters["doctor"] = did

        appointments = frappe.get_all(
            "Appointment",
            filters=query_filters,
            fields=[
                "name", "patient", "patient_name", "doctor",
                "appointment_date", "appointment_time", "status",
                "reason", "department", "encounter"
            ],
            order_by="appointment_date desc, appointment_time desc"
        )

        for appt in appointments:
            if appt.get("doctor"):
                appt["doctor_name"] = frappe.db.get_value(
                    "Doctor", appt["doctor"], "doctor_name"
                )

        return {"success": True, "data": appointments, "count": len(appointments)}
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Get All Appointments Error")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_appointment_details(appointment):
    """Get appointment details"""
    try:
        doc = frappe.get_doc("Appointment", appointment)
        data = doc.as_dict()
        if data.get("doctor"):
            data["doctor_name"] = frappe.db.get_value("Doctor", data["doctor"], "doctor_name")
        return {"success": True, "data": data}
    except Exception as e:
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def create_appointment(patient, doctor, appointment_date, appointment_time,
                       department=None, reason=None, auto_create_encounter=True):
    """Create new appointment and optionally auto-create encounter"""
    try:
        # Check for duplicate
        existing = frappe.db.exists("Appointment", {
            "doctor": doctor,
            "appointment_date": appointment_date,
            "appointment_time": appointment_time,
            "status": ["not in", ["Cancelled"]]
        })
        if existing:
            return {
                "success": False,
                "error": "Doctor already has an appointment at this time slot"
            }

        doc = frappe.new_doc("Appointment")
        doc.patient = patient
        doc.doctor = doctor
        doc.appointment_date = appointment_date
        doc.appointment_time = appointment_time
        doc.department = department
        doc.reason = reason
        doc.status = "Scheduled"
        doc.insert(ignore_permissions=True)

        encounter_data = None

        # Auto-create encounter
        if auto_create_encounter:
            encounter = frappe.new_doc("Encounter")
            encounter.patient = patient
            encounter.appointment = doc.name
            encounter.doctor = doctor
            encounter.encounter_date = appointment_date
            encounter.status = "Open"
            encounter.insert(ignore_permissions=True)

            # Link encounter back to appointment
            frappe.db.set_value("Appointment", doc.name, "encounter", encounter.name)
            encounter_data = encounter.as_dict()

        frappe.db.commit()
        return {
            "success": True,
            "data": doc.as_dict(),
            "encounter": encounter_data,
            "message": "Appointment created successfully"
        }
    except Exception as e:
        frappe.db.rollback()
        frappe.log_error(frappe.get_traceback(), "Create Appointment Error")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def update_appointment_status(appointment, status):
    """Update appointment status"""
    try:
        allowed = ["Scheduled", "Completed", "Cancelled", "No Show"]
        if status not in allowed:
            return {"success": False, "error": f"Invalid status. Allowed: {allowed}"}

        doc = frappe.get_doc("Appointment", appointment)
        doc.status = status
        doc.save(ignore_permissions=True)
        frappe.db.commit()
        return {"success": True, "message": f"Status updated to {status}"}
    except Exception as e:
        frappe.db.rollback()
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_today_appointments():
    """Get today's appointments"""
    try:
        # [DOCTOR SCOPE] If a Doctor user is calling, restrict to their records
        _filters = {"appointment_date": today()}
        if is_current_user_doctor():
            did = get_current_doctor_id()
            if not did:
                return {"success": True, "data": [], "count": 0}
            _filters["doctor"] = did

        appointments = frappe.get_all(
            "Appointment",
            filters=_filters,
            fields=["name", "patient", "patient_name", "doctor",
                    "appointment_time", "status", "reason"],
            order_by="appointment_time asc"
        )
        for a in appointments:
            if a.get("doctor"):
                a["doctor_name"] = frappe.db.get_value("Doctor", a["doctor"], "doctor_name")
        return {"success": True, "data": appointments, "count": len(appointments)}
    except Exception as e:
        return {"success": False, "error": str(e)}
