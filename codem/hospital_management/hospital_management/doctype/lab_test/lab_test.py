import frappe
from frappe.model.document import Document

class LabTest(Document):
    def validate(self):
        if self.test_name and not self.charges:
            self.charges = frappe.db.get_value(
                "Lab Test Master", self.test_name, "standard_charges"
            ) or 0
