import frappe
from hospital_management.api.auth import is_current_user_doctor, get_current_doctor_id
import json
from frappe.utils import today


@frappe.whitelist(allow_guest=True)
def get_all_encounters(filters=None):
    """Get all encounters"""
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

        encounters = frappe.get_all(
            "Encounter",
            filters=query_filters,
            fields=["name", "patient", "patient_name", "doctor", "doctor_name",
                    "appointment", "encounter_date", "status", "chief_complaint",
                    "diagnosis", "prescription", "billing"],
            order_by="encounter_date desc"
        )
        return {"success": True, "data": encounters, "count": len(encounters)}
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Get All Encounters Error")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_encounter_details(encounter):
    """Get encounter with patient details"""
    try:
        doc = frappe.get_doc("Encounter", encounter)
        data = doc.as_dict()

        # Add patient details
        if data.get("patient"):
            patient_doc = frappe.get_doc("Patient", data["patient"])
            data["patient_details"] = {
                "patient_name": patient_doc.patient_name,
                "age": patient_doc.age,
                "gender": patient_doc.gender,
                "blood_group": patient_doc.blood_group,
                "phone": patient_doc.phone
            }

        # Add doctor details
        if data.get("doctor"):
            doctor_doc = frappe.get_doc("Doctor", data["doctor"])
            data["doctor_details"] = {
                "doctor_name": doctor_doc.doctor_name,
                "specialization": doctor_doc.specialization,
                "consultation_fee": doctor_doc.consultation_fee
            }

        return {"success": True, "data": data}
    except frappe.DoesNotExistError:
        return {"success": False, "error": "Encounter not found"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def create_encounter(patient, doctor, encounter_date=None, appointment=None,
                     chief_complaint=None, diagnosis=None, notes=None):
    """Create new encounter"""
    try:
        doc = frappe.new_doc("Encounter")
        doc.patient = patient
        doc.doctor = doctor
        doc.encounter_date = encounter_date or today()
        doc.appointment = appointment
        doc.chief_complaint = chief_complaint
        doc.diagnosis = diagnosis
        doc.notes = notes
        doc.status = "Open"
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
        return {"success": True, "data": doc.as_dict(), "message": "Encounter created"}
    except Exception as e:
        frappe.db.rollback()
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def update_encounter(encounter, **kwargs):
    """Update encounter"""
    try:
        doc = frappe.get_doc("Encounter", encounter)
        allowed = ["status", "chief_complaint", "diagnosis", "notes",
                   "prescription", "billing"]
        for field in allowed:
            if field in kwargs and kwargs[field] is not None:
                setattr(doc, field, kwargs[field])
        doc.save(ignore_permissions=True)
        frappe.db.commit()
        return {"success": True, "data": doc.as_dict()}
    except Exception as e:
        frappe.db.rollback()
        return {"success": False, "error": str(e)}
