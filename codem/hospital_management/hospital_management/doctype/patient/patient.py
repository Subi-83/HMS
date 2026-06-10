import frappe
from frappe.model.document import Document

class Patient(Document):
    def validate(self):
        if self.age and (self.age < 0 or self.age > 150):
            frappe.throw("Age must be between 0 and 150")
        if self.phone and len(self.phone) < 10:
            frappe.throw("Phone number must be at least 10 digits")
