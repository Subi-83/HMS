import frappe
from frappe import _


@frappe.whitelist(allow_guest=True)
def get_all_patients():
    """Get list of all patients"""
    try:
        patients = frappe.get_all(
            "Patient",
            fields=[
                "name", "patient_name", "age", "gender",
                "phone", "email", "blood_group", "status",
                "creation","emergency_contact","address","emergency_phone", "modified"
            ],
            order_by="creation desc"
        )
        return {"success": True, "data": patients, "count": len(patients)}
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Get All Patients Error")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_patient_details(patient):
    """Get full patient details"""
    try:
        doc = frappe.get_doc("Patient", patient)
        return {"success": True, "data": doc.as_dict()}
    except frappe.DoesNotExistError:
        return {"success": False, "error": "Patient not found"}
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Get Patient Details Error")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def create_patient(patient_name, age, gender, phone, email=None,
                   blood_group=None, address=None,
                   emergency_contact=None, emergency_phone=None):
    """Create a new patient"""
    try:
        doc = frappe.new_doc("Patient")
        doc.patient_name = patient_name
        doc.age = age
        doc.gender = gender
        doc.phone = phone
        doc.email = email
        doc.blood_group = blood_group
        doc.address = address
        doc.emergency_contact = emergency_contact
        doc.emergency_phone = emergency_phone
        doc.status = "Active"
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
        return {"success": True, "data": doc.as_dict(), "message": "Patient created successfully"}
    except Exception as e:
        frappe.db.rollback()
        frappe.log_error(frappe.get_traceback(), "Create Patient Error")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def update_patient(patient, **kwargs):
    """Update patient details"""
    try:
        doc = frappe.get_doc("Patient", patient)
        allowed_fields = [
            "patient_name", "age", "gender", "phone", "email",
            "blood_group", "address", "emergency_contact",
            "emergency_phone", "status"
        ]
        for field in allowed_fields:
            if field in kwargs and kwargs[field] is not None:
                setattr(doc, field, kwargs[field])
        doc.save(ignore_permissions=True)
        frappe.db.commit()
        return {"success": True, "data": doc.as_dict(), "message": "Patient updated"}
    except Exception as e:
        frappe.db.rollback()
        frappe.log_error(frappe.get_traceback(), "Update Patient Error")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def delete_patient(patient):
    """Delete patient"""
    try:
        frappe.delete_doc("Patient", patient, ignore_permissions=True)
        frappe.db.commit()
        return {"success": True, "message": "Patient deleted"}
    except Exception as e:
        frappe.db.rollback()
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_patient_history(patient):
    """Get complete patient history including all related records"""
    try:
        # Appointments
        appointments = frappe.get_all(
            "Appointment",
            filters={"patient": patient},
            fields=["name", "appointment_date", "appointment_time", "doctor", "status", "reason"],
            order_by="appointment_date desc"
        )

        # Encounters
        encounters = frappe.get_all(
            "Encounter",
            filters={"patient": patient},
            fields=["name", "encounter_date", "doctor", "status",
                    "chief_complaint", "diagnosis", "prescription", "billing"],
            order_by="encounter_date desc"
        )

        # Prescriptions
        prescriptions = frappe.get_all(
            "Prescription",
            filters={"patient": patient},
            fields=["name", "prescription_date", "doctor", "status", "total_amount"],
            order_by="prescription_date desc"
        )

        # Lab Tests
        lab_tests = frappe.get_all(
            "Lab Test",
            filters={"patient": patient},
            fields=["name", "test_date", "test_name", "status", "charges", "payment_status", "result"],
            order_by="test_date desc"
        )

        # Billings
        billings = frappe.get_all(
            "Billing",
            filters={"patient": patient},
            fields=["name", "billing_date", "total_amount", "amount_paid",
                    "pending_amount", "payment_status"],
            order_by="billing_date desc"
        )

        # Enrich with doctor names
        for appt in appointments:
            if appt.get("doctor"):
                appt["doctor_name"] = frappe.db.get_value("Doctor", appt["doctor"], "doctor_name")

        for enc in encounters:
            if enc.get("doctor"):
                enc["doctor_name"] = frappe.db.get_value("Doctor", enc["doctor"], "doctor_name")

        for pres in prescriptions:
            if pres.get("doctor"):
                pres["doctor_name"] = frappe.db.get_value("Doctor", pres["doctor"], "doctor_name")

        return {
            "success": True,
            "data": {
                "appointments": appointments,
                "encounters": encounters,
                "prescriptions": prescriptions,
                "lab_tests": lab_tests,
                "billings": billings,
                "summary": {
                    "total_appointments": len(appointments),
                    "total_encounters": len(encounters),
                    "total_prescriptions": len(prescriptions),
                    "total_lab_tests": len(lab_tests),
                    "total_billings": len(billings),
                    "total_spent": sum(b.get("amount_paid", 0) for b in billings),
                    "total_pending": sum(b.get("pending_amount", 0) for b in billings)
                }
            }
        }
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Get Patient History Error")
        return {"success": False, "error": str(e)}
