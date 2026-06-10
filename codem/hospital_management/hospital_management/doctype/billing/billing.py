import frappe
from frappe.model.document import Document

class Billing(Document):
    def validate(self):
        self.calculate_totals()
        self.update_payment_status()

    def calculate_totals(self):
        self.total_amount = (
            (self.consultation_fee or 0) +
            (self.medicine_charges or 0) +
            (self.lab_charges or 0) +
            (self.other_charges or 0) -
            (self.discount or 0)
        )
        if self.total_amount < 0:
            self.total_amount = 0

    def update_payment_status(self):
        self.amount_paid = sum(
            row.amount for row in (self.payments or []) if row.amount
        )
        self.pending_amount = self.total_amount - self.amount_paid

        if self.pending_amount < 0:
            self.pending_amount = 0

        if self.amount_paid == 0:
            self.payment_status = "Unpaid"
        elif self.pending_amount > 0:
            self.payment_status = "Partial Payment"
        else:
            self.payment_status = "Paid"
