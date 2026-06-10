import frappe
from frappe.model.document import Document

class Prescription(Document):
    def validate(self):
        self.calculate_total()

    def calculate_total(self):
        total = 0
        for item in self.medicines:
            if item.medicine:
                unit_price = frappe.db.get_value("Medicine Master", item.medicine, "unit_price") or 0
                item.unit_price = unit_price

                if item.frequency and item.duration_days:
                    if item.frequency == "SOS":
                        item.quantity = 1
                    else:
                        parts = item.frequency.split("-")
                        doses_per_day = sum(1 for p in parts if p == "1")
                        item.quantity = doses_per_day * item.duration_days

                item.amount = (item.quantity or 0) * (item.unit_price or 0)
                total += item.amount

        self.total_amount = total
