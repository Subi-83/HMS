import frappe

DEMO_USERS = [
    {"email": "admin@a2bhospital.com",    "first_name": "Admin",     "password": "admin@123",     "roles": ["System Manager"]},
    {"email": "reception@a2bhospital.com","first_name": "Reception", "password": "reception@123", "roles": ["Receptionist"]},
    {"email": "dr.rajesh@a2bhospital.com","first_name": "Rajesh",    "password": "doctor@123",    "roles": ["Doctor"]},
    {"email": "lab@a2bhospital.com",      "first_name": "Lab",       "password": "lab@123",       "roles": ["Lab Technician"]},
    {"email": "pharmacy@a2bhospital.com", "first_name": "Pharmacy",  "password": "pharmacy@123",  "roles": ["Pharmacist"]},
    {"email": "billing@a2bhospital.com",  "first_name": "Billing",   "password": "billing@123",   "roles": ["Billing Staff"]},
]

def ensure_role(role_name):
    if not frappe.db.exists("Role", role_name):
        role = frappe.get_doc({"doctype": "Role", "role_name": role_name, "desk_access": 1})
        role.insert(ignore_permissions=True)
        print(f"  ➕ Created role: {role_name}")

def run():
    for u in DEMO_USERS:
        for r in u["roles"]:
            ensure_role(r)

        if frappe.db.exists("User", u["email"]):
            user = frappe.get_doc("User", u["email"])
            existing = {r.role for r in user.roles}
            for r in u["roles"]:
                if r not in existing:
                    user.append("roles", {"role": r})
            user.enabled = 1
            user.save(ignore_permissions=True)
            try:
                from frappe.utils.password import update_password
                update_password(u["email"], u["password"])
            except Exception as e:
                print(f"  ⚠️  Password update failed for {u['email']}: {e}")
            print(f"  🔄 Updated user: {u['email']}")
        else:
            user = frappe.get_doc({
                "doctype": "User",
                "email": u["email"],
                "first_name": u["first_name"],
                "send_welcome_email": 0,
                "enabled": 1,
                "new_password": u["password"],
                "roles": [{"role": r} for r in u["roles"]],
            })
            user.insert(ignore_permissions=True)
            print(f"  ✅ Created user: {u['email']}")

    frappe.db.commit()
    print("\n✅ Done. All demo users seeded.")

run()
