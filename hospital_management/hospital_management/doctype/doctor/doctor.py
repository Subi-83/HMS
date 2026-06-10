import frappe
from frappe.model.document import Document

class Doctor(Document):
    def validate(self):
        if self.consultation_fee and self.consultation_fee < 0:
            frappe.throw("Consultation Fee cannot be negative")
        if self.experience_years and self.experience_years < 0:
            frappe.throw("Experience years cannot be negative")
