import frappe
from frappe.model.document import Document

class MedicineMaster(Document):
    def validate(self):
        if self.unit_price and self.unit_price < 0:
            frappe.throw("Unit Price cannot be negative")
        if self.stock_quantity and self.stock_quantity < 0:
            frappe.throw("Stock Quantity cannot be negative")
        self.check_low_stock()

    def check_low_stock(self):
        if self.stock_quantity <= self.reorder_level:
            frappe.msgprint(
                f"Low Stock Alert: {self.medicine_name} has only {self.stock_quantity} units left. Reorder level is {self.reorder_level}.",
                alert=True,
                indicator="orange"
            )

    def deduct_stock(self, quantity):
        if self.stock_quantity < quantity:
            frappe.throw(
                f"Insufficient stock for {self.medicine_name}. Available: {self.stock_quantity}, Required: {quantity}"
            )
        self.stock_quantity -= quantity
        self.save(ignore_permissions=True)
        self.check_low_stock()
