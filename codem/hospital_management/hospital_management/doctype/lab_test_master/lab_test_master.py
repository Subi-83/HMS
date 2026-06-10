import frappe
from frappe.model.document import Document

class LabTestMaster(Document):
    def validate(self):
        if self.standard_charges and self.standard_charges < 0:
            frappe.throw("Standard Charges cannot be negative")
