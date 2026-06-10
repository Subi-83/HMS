import frappe
from frappe.utils import today, add_months


@frappe.whitelist(allow_guest=True)
def get_dashboard_metrics():
    """Get all dashboard metrics for the home page"""
    try:
        # Core counts
        total_patients = frappe.db.count("Patient", {"status": "Active"})
        total_doctors = frappe.db.count("Doctor", {"status": "Active"})
        total_appointments = frappe.db.count("Appointment")
        total_encounters = frappe.db.count("Encounter")
        total_prescriptions = frappe.db.count("Prescription")
        total_lab_tests = frappe.db.count("Lab Test")
        total_bills = frappe.db.count("Billing")

        # Revenue
        revenue_data = frappe.db.sql("""
            SELECT
                COALESCE(SUM(total_amount), 0) as total_revenue,
                COALESCE(SUM(amount_paid), 0) as collected_revenue,
                COALESCE(SUM(pending_amount), 0) as pending_revenue
            FROM `tabBilling`
        """, as_dict=True)

        revenue = revenue_data[0] if revenue_data else {
            "total_revenue": 0, "collected_revenue": 0, "pending_revenue": 0
        }

        # Today's stats
        today_date = today()
        today_appointments = frappe.db.count("Appointment", {"appointment_date": today_date})
        today_encounters = frappe.db.count("Encounter", {"encounter_date": today_date})

        # Monthly revenue (last 6 months)
        monthly_revenue = frappe.db.sql("""
            SELECT
                DATE_FORMAT(billing_date, '%%Y-%%m') as month,
                COALESCE(SUM(total_amount), 0) as total,
                COALESCE(SUM(amount_paid), 0) as collected
            FROM `tabBilling`
            WHERE billing_date >= DATE_SUB(CURDATE(), INTERVAL 6 MONTH)
            GROUP BY DATE_FORMAT(billing_date, '%%Y-%%m')
            ORDER BY month ASC
        """, as_dict=True)

        # Appointment status breakdown
        appointment_stats = frappe.db.sql("""
            SELECT status, COUNT(*) as count
            FROM `tabAppointment`
            GROUP BY status
        """, as_dict=True)

        # Top doctors
        top_doctors = frappe.db.sql("""
            SELECT
                a.doctor,
                d.doctor_name,
                d.specialization,
                COUNT(*) as appointment_count
            FROM `tabAppointment` a
            JOIN `tabDoctor` d ON d.name = a.doctor
            GROUP BY a.doctor
            ORDER BY appointment_count DESC
            LIMIT 5
        """, as_dict=True)

        # Low stock medicines
        low_stock = frappe.db.sql("""
            SELECT medicine_name, stock_quantity, reorder_level
            FROM `tabMedicine Master`
            WHERE stock_quantity <= reorder_level
            AND status = 'Active'
            ORDER BY stock_quantity ASC
            LIMIT 10
        """, as_dict=True)

        # Payment status breakdown
        payment_stats = frappe.db.sql("""
            SELECT payment_status, COUNT(*) as count,
                   COALESCE(SUM(total_amount), 0) as total
            FROM `tabBilling`
            GROUP BY payment_status
        """, as_dict=True)

        return {
            "success": True,
            "data": {
                "overview": {
                    "total_patients": total_patients,
                    "total_doctors": total_doctors,
                    "total_appointments": total_appointments,
                    "total_encounters": total_encounters,
                    "total_prescriptions": total_prescriptions,
                    "total_lab_tests": total_lab_tests,
                    "total_bills": total_bills
                },
                "revenue": {
                    "total_revenue": float(revenue["total_revenue"]),
                    "collected_revenue": float(revenue["collected_revenue"]),
                    "pending_revenue": float(revenue["pending_revenue"])
                },
                "today": {
                    "appointments": today_appointments,
                    "encounters": today_encounters
                },
                "monthly_revenue": monthly_revenue,
                "appointment_stats": appointment_stats,
                "top_doctors": top_doctors,
                "low_stock_alerts": low_stock,
                "payment_stats": payment_stats
            }
        }
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Get Dashboard Metrics Error")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_revenue_analytics(from_date=None, to_date=None, group_by="month"):
    """Get detailed revenue analytics"""
    try:
        from_date = from_date or add_months(today(), -12)
        to_date = to_date or today()

        if group_by == "day":
            date_format = "%%Y-%%m-%%d"
        elif group_by == "week":
            date_format = "%%Y-%%u"
        else:
            date_format = "%%Y-%%m"

        analytics = frappe.db.sql(f"""
            SELECT
                DATE_FORMAT(billing_date, '{date_format}') as period,
                COALESCE(SUM(consultation_fee), 0) as consultation_revenue,
                COALESCE(SUM(medicine_charges), 0) as medicine_revenue,
                COALESCE(SUM(lab_charges), 0) as lab_revenue,
                COALESCE(SUM(total_amount), 0) as total_revenue,
                COALESCE(SUM(amount_paid), 0) as collected,
                COUNT(*) as bill_count
            FROM `tabBilling`
            WHERE billing_date BETWEEN %s AND %s
            GROUP BY DATE_FORMAT(billing_date, '{date_format}')
            ORDER BY period ASC
        """, (from_date, to_date), as_dict=True)

        return {"success": True, "data": analytics}
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Get Revenue Analytics Error")
        return {"success": False, "error": str(e)}
