import frappe


@frappe.whitelist(allow_guest=True)
def get_all_departments():
    """Get all departments with doctor count"""
    try:
        departments = frappe.get_all(
            "Department",
            fields=["name", "department_name", "status", "description"],
            order_by="department_name asc"
        )
        
        for dept in departments:
            dept["doctor_count"] = frappe.db.count("Doctor", {"department": dept["name"], "status": "Active"})
            dept["appointment_count"] = frappe.db.count("Appointment", {"department": dept["name"]})
        
        return {"success": True, "data": departments, "count": len(departments)}
    except Exception as e:
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_department_details(department):
    """Get full department details with all doctors and stats"""
    try:
        doc = frappe.get_doc("Department", department)
        data = doc.as_dict()
        
        doctors = frappe.get_all(
            "Doctor",
            filters={"department": department, "status": "Active"},
            fields=["name", "doctor_name", "specialization", "phone", "email",
                    "consultation_fee", "qualification", "experience_years"],
            order_by="doctor_name asc"
        )
        data["doctors"] = doctors
        data["doctor_count"] = len(doctors)
        
        data["total_appointments"] = frappe.db.count("Appointment", {"department": department})
        data["today_appointments"] = frappe.db.sql("""
            SELECT COUNT(*) FROM `tabAppointment` 
            WHERE department = %s AND appointment_date = CURDATE()
        """, department)[0][0]
        
        revenue = frappe.db.sql("""
            SELECT COALESCE(SUM(b.total_amount), 0) as total
            FROM `tabBilling` b
            INNER JOIN `tabEncounter` e ON e.name = b.encounter
            INNER JOIN `tabDoctor` d ON d.name = e.doctor
            WHERE d.department = %s
        """, department, as_dict=True)
        data["total_revenue"] = float(revenue[0]["total"]) if revenue else 0
        
        if doctors:
            data["avg_consultation_fee"] = sum(d.get("consultation_fee", 0) for d in doctors) / len(doctors)
        else:
            data["avg_consultation_fee"] = 0
        
        return {"success": True, "data": data}
    except frappe.DoesNotExistError:
        return {"success": False, "error": "Department not found"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def create_department(department_name, description=None):
    """Create a new department"""
    try:
        if frappe.db.exists("Department", department_name):
            return {"success": False, "error": "Department already exists"}
        
        doc = frappe.new_doc("Department")
        doc.department_name = department_name
        doc.description = description
        doc.status = "Active"
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
        return {"success": True, "data": doc.as_dict(), "message": "Department created!"}
    except Exception as e:
        frappe.db.rollback()
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def update_department(department, **kwargs):
    """Update department"""
    try:
        doc = frappe.get_doc("Department", department)
        for field in ["department_name", "status", "description"]:
            if field in kwargs and kwargs[field] is not None:
                setattr(doc, field, kwargs[field])
        doc.save(ignore_permissions=True)
        frappe.db.commit()
        return {"success": True, "data": doc.as_dict()}
    except Exception as e:
        frappe.db.rollback()
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def delete_department(department):
    """Delete department - handles linked doctors and appointments"""
    try:
        if not department:
            return {"success": False, "error": "Department name required"}
        
        # Check if department exists
        if not frappe.db.exists("Department", department):
            return {"success": False, "error": "Department not found"}
        
        # Check linked doctors
        doctor_count = frappe.db.count("Doctor", {"department": department})
        
        if doctor_count > 0:
            doctors = frappe.get_all("Doctor", 
                filters={"department": department}, 
                fields=["doctor_name"],
                limit=3
            )
            doctor_names = ", ".join([d.doctor_name for d in doctors])
            more = f" and {doctor_count - 3} more" if doctor_count > 3 else ""
            
            return {
                "success": False,
                "error": f"Cannot delete '{department}'. {doctor_count} doctor(s) assigned: {doctor_names}{more}. Please reassign them first."
            }
        
        # Check appointments
        apt_count = frappe.db.count("Appointment", {"department": department})
        if apt_count > 0:
            return {
                "success": False,
                "error": f"Cannot delete. {apt_count} appointment(s) are linked to this department."
            }
        
        # Force delete using direct SQL to bypass Frappe's standard doctype protection
        frappe.db.sql("DELETE FROM `tabDepartment` WHERE name = %s", department)
        frappe.db.commit()
        
        return {
            "success": True, 
            "message": f"Department '{department}' deleted successfully!"
        }
    except Exception as e:
        frappe.db.rollback()
        frappe.log_error(frappe.get_traceback(), "Delete Department Error")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_department_stats():
    """Get department statistics for dashboard"""
    try:
        stats = frappe.db.sql("""
            SELECT 
                d.name as department,
                d.department_name,
                COUNT(DISTINCT doc.name) as doctor_count,
                COUNT(DISTINCT a.name) as appointment_count
            FROM `tabDepartment` d
            LEFT JOIN `tabDoctor` doc ON doc.department = d.name AND doc.status = 'Active'
            LEFT JOIN `tabAppointment` a ON a.department = d.name
            WHERE d.status = 'Active'
            GROUP BY d.name, d.department_name
            ORDER BY doctor_count DESC
        """, as_dict=True)
        
        return {"success": True, "data": stats}
    except Exception as e:
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def toggle_department_status(department):
    """Toggle department status between Active and Inactive"""
    try:
        doc = frappe.get_doc("Department", department)
        
        new_status = "Inactive" if doc.status == "Active" else "Active"
        old_status = doc.status
        
        if new_status == "Inactive":
            active_doctors = frappe.db.count("Doctor", {
                "department": department,
                "status": "Active"
            })
            if active_doctors > 0:
                doc.status = new_status
                doc.save(ignore_permissions=True)
                frappe.db.commit()
                return {
                    "success": True,
                    "data": doc.as_dict(),
                    "warning": f"Department deactivated. {active_doctors} active doctors are still linked.",
                    "old_status": old_status,
                    "new_status": new_status,
                    "affected_doctors": active_doctors,
                }
        
        doc.status = new_status
        doc.save(ignore_permissions=True)
        frappe.db.commit()
        
        return {
            "success": True,
            "data": doc.as_dict(),
            "message": f"Department {new_status.lower()}!",
            "old_status": old_status,
            "new_status": new_status,
        }
    except frappe.DoesNotExistError:
        return {"success": False, "error": "Department not found"}
    except Exception as e:
        frappe.db.rollback()
        return {"success": False, "error": str(e)}
