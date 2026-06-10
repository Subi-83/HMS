import frappe


@frappe.whitelist(allow_guest=True)
def get_all_medicines(status="Active"):
    """Get all medicines"""
    try:
        filters = {}
        if status:
            filters["status"] = status

        medicines = frappe.get_all(
            "Medicine Master",
            filters=filters,
            fields=["name", "medicine_name", "medicine_type",
                    "unit_price", "stock_quantity", "manufacturer",
                    "reorder_level", "status"],
            order_by="medicine_name asc"
        )

        # Flag low stock
        for med in medicines:
            med["low_stock"] = med["stock_quantity"] <= med["reorder_level"]
            med["stock_status"] = "low" if med["low_stock"] else "ok"

        return {"success": True, "data": medicines, "count": len(medicines)}
    except Exception as e:
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_medicine_details(medicine):
    """Get medicine details"""
    try:
        doc = frappe.get_doc("Medicine Master", medicine)
        return {"success": True, "data": doc.as_dict()}
    except Exception as e:
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def create_medicine(medicine_name, medicine_type, unit_price,
                    stock_quantity=0, manufacturer=None, reorder_level=10):
    """Create new medicine"""
    try:
        if frappe.db.exists("Medicine Master", {"medicine_name": medicine_name}):
            return {"success": False, "error": "Medicine already exists"}

        doc = frappe.new_doc("Medicine Master")
        doc.medicine_name = medicine_name
        doc.medicine_type = medicine_type
        doc.unit_price = unit_price
        doc.stock_quantity = stock_quantity
        doc.manufacturer = manufacturer
        doc.reorder_level = reorder_level
        doc.status = "Active"
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
        return {"success": True, "data": doc.as_dict(), "message": "Medicine created"}
    except Exception as e:
        frappe.db.rollback()
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def update_medicine_stock(medicine, quantity, operation="add"):
    """Add or deduct stock from medicine"""
    try:
        doc = frappe.get_doc("Medicine Master", medicine)
        qty = int(quantity)

        if operation == "add":
            doc.stock_quantity += qty
        elif operation == "deduct":
            if doc.stock_quantity < qty:
                return {
                    "success": False,
                    "error": f"Insufficient stock. Available: {doc.stock_quantity}"
                }
            doc.stock_quantity -= qty
        else:
            return {"success": False, "error": "Invalid operation"}

        old_qty = doc.stock_quantity - qty if operation == "add" else doc.stock_quantity + qty
        new_qty = doc.stock_quantity

        doc.save(ignore_permissions=True)
        frappe.db.commit()

        # ─── REAL-TIME BROADCAST ───
        # Tell all connected users that stock changed
        reorder = doc.reorder_level or 0
        if new_qty == 0:
            stock_status = "out_of_stock"
        elif reorder > 0 and new_qty <= reorder:
            stock_status = "low_stock"
        else:
            stock_status = "in_stock"

        try:
            frappe.publish_realtime(
                event="stock_update",
                message={
                    "medicine_id": medicine,
                    "medicine_name": doc.medicine_name,
                    "old_qty": old_qty,
                    "new_qty": new_qty,
                    "operation": operation,        # "add" or "deduct"
                    "status": stock_status,
                    "reorder_level": reorder,
                    "actor": frappe.session.user,
                },
                after_commit=True,
            )
        except Exception:
            pass  # never let broadcast errors break the actual stock update

        return {
            "success": True,
            "data": {
                "medicine": medicine,
                "new_stock": new_qty,
                "low_stock": new_qty <= reorder,
                "status": stock_status,
            }
        }
    except Exception as e:
        frappe.db.rollback()
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_low_stock_medicines():
    """Get all medicines with stock below reorder level"""
    try:
        medicines = frappe.db.sql("""
            SELECT name, medicine_name, medicine_type,
                   stock_quantity, reorder_level, unit_price
            FROM `tabMedicine Master`
            WHERE stock_quantity <= reorder_level
            AND status = 'Active'
            ORDER BY stock_quantity ASC
        """, as_dict=True)
        return {"success": True, "data": medicines, "count": len(medicines)}
    except Exception as e:
        return {"success": False, "error": str(e)}
