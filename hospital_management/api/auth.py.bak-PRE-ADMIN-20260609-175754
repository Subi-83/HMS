"""
Authentication API for Hospital Management
"""
import frappe
from frappe import _


# Mapping: lowercase canonical role -> primary_role label used by frontend
# Order in ROLE_PRIORITY matters (highest priority first).
ROLE_PRIORITY = [
    ("hospital admin",  "Admin"),
    ("system manager",  "Admin"),
    ("doctor",          "Doctor"),
    ("receptionist",    "Receptionist"),
    ("lab technician",  "Lab Technician"),
    ("pharmacist",      "Pharmacist"),
    ("billing staff",   "Billing Staff"),
]


def _resolve_primary_role(user_roles):
    """Case-insensitive lookup of the user's primary role."""
    lowered = {r.lower() for r in (user_roles or [])}
    for key, label in ROLE_PRIORITY:
        if key in lowered:
            return label
    return "Guest"


def _get_doctor_info(email):
    """Return (doctor_id, doctor_name) if the email belongs to a Doctor record."""
    try:
        doctor = frappe.db.get_value(
            "Doctor", {"email": email}, ["name", "doctor_name"], as_dict=True
        )
        if doctor:
            return doctor.name, doctor.doctor_name
    except Exception:
        pass
    return None, None


@frappe.whitelist(allow_guest=True)
def login(email, password):
    """Login and return user info with role."""
    try:
        from frappe.auth import LoginManager

        login_manager = LoginManager()
        login_manager.authenticate(email, password)
        login_manager.post_login()

        user = frappe.get_doc("User", email)
        roles = frappe.get_roles(email)
        primary_role = _resolve_primary_role(roles)

        csrf_token = frappe.sessions.get_csrf_token()

        doctor_id, doctor_name = (None, None)
        if primary_role == "Doctor":
            doctor_id, doctor_name = _get_doctor_info(email)

        return {
            "success": True,
            "data": {
                "email": email,
                "full_name": user.full_name,
                "first_name": user.first_name,
                "role": primary_role,
                "roles": roles,
                "role_profile": user.role_profile_name,
                "csrf_token": csrf_token,
                "doctor_id": doctor_id,
                "doctor_name": doctor_name,
            },
            "message": f"Welcome, {user.first_name}!",
        }
    except frappe.AuthenticationError:
        return {"success": False, "error": "Invalid email or password"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_current_user():
    """Get currently logged in user info."""
    try:
        if frappe.session.user == "Guest":
            return {"success": False, "error": "Not logged in", "logged_in": False}

        user = frappe.get_doc("User", frappe.session.user)
        roles = frappe.get_roles()
        primary_role = _resolve_primary_role(roles)

        doctor_id, doctor_name = (None, None)
        if primary_role == "Doctor":
            doctor_id, doctor_name = _get_doctor_info(frappe.session.user)

        return {
            "success": True,
            "logged_in": True,
            "data": {
                "email": frappe.session.user,
                "full_name": user.full_name,
                "first_name": user.first_name,
                "role": primary_role,
                "roles": roles,
                "role_profile": user.role_profile_name,
                "doctor_id": doctor_id,
                "doctor_name": doctor_name,
            },
        }
    except Exception as e:
        return {"success": False, "error": str(e), "logged_in": False}


@frappe.whitelist()
def logout():
    """Logout current user."""
    try:
        frappe.local.login_manager.logout()
        return {"success": True, "message": "Logged out"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ============================================================
# SHARED HELPERS — used by other API modules for role scoping
# ============================================================

def get_current_doctor_id():
    """
    Return the Doctor record ID linked to the currently logged-in user's email.
    Returns None if the user is Guest, or no Doctor record is linked.

    Other API modules call this to scope queries to the calling doctor.
    """
    try:
        user = frappe.session.user
        if not user or user == "Guest":
            return None
        doctor_id = frappe.db.get_value("Doctor", {"email": user}, "name")
        if not doctor_id:
            frappe.logger().info(
                f"[scope] No Doctor record linked to user '{user}'"
            )
        return doctor_id
    except Exception as e:
        frappe.log_error(str(e), "get_current_doctor_id failed")
        return None


def is_current_user_doctor():
    """
    True if the current user's primary role is 'Doctor' (case-insensitive).
    Admin / System Manager / other roles return False even if they also
    happen to have the Doctor role (Admin sees everything).
    """
    try:
        user = frappe.session.user
        if not user or user == "Guest":
            return False
        roles = {r.lower() for r in frappe.get_roles(user)}
        # If user has Admin-tier role, do NOT treat them as a scoped doctor
        if "system manager" in roles or "hospital admin" in roles:
            return False
        return "doctor" in roles
    except Exception:
        return False


@frappe.whitelist()
def change_password(current_password, new_password):
    """
    Allow the currently logged-in user to change their own password.

    Rules:
      - User must be logged in (not Guest).
      - Current password must match (verified via Frappe's auth).
      - New password must be at least 6 characters.
      - New password must differ from current password.
      - Administrator cannot change password through this endpoint
        (must use Frappe Desk for safety).
    """
    try:
        user = frappe.session.user
        if not user or user == "Guest":
            return {"success": False, "error": "You must be logged in."}

        if user == "Administrator":
            return {
                "success": False,
                "error": "Administrator password must be changed via Frappe Desk.",
            }

        current_password = (current_password or "").strip()
        new_password = (new_password or "").strip()

        # ---- Basic validation ----
        if not current_password or not new_password:
            return {"success": False, "error": "Both current and new password are required."}

        if len(new_password) < 6:
            return {"success": False, "error": "New password must be at least 6 characters long."}

        if new_password == current_password:
            return {"success": False, "error": "New password must be different from current password."}

        # ---- Verify current password ----
        from frappe.auth import LoginManager
        try:
            lm = LoginManager()
            lm.authenticate(user=user, pwd=current_password)
        except frappe.AuthenticationError:
            return {"success": False, "error": "Current password is incorrect."}

        # ---- Update password ----
        from frappe.utils.password import update_password
        update_password(user, new_password)
        frappe.db.commit()

        return {
            "success": True,
            "message": "Password updated successfully. Please use the new password next time you log in.",
        }
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Change Password Error")
        return {"success": False, "error": str(e)}
