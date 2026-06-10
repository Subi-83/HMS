import frappe
from frappe.model.document import Document

class Appointment(Document):
    def validate(self):
        self.validate_duplicate()

    def validate_duplicate(self):
        existing = frappe.db.exists("Appointment", {
            "doctor": self.doctor,
            "appointment_date": self.appointment_date,
            "appointment_time": self.appointment_time,
            "status": ["not in", ["Cancelled"]],
            "name": ["!=", self.name]
        })
        if existing:
            frappe.throw("Doctor already has an appointment at this time slot")
