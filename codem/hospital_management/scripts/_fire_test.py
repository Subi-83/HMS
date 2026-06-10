import frappe

def run():
    print("Test 1: Default broadcast (no params)")
    frappe.publish_realtime(
        event="stock_update",
        message={"test": "default", "ts": frappe.utils.now()},
        after_commit=False,
    )

    print("Test 2: With user='Administrator'")
    frappe.publish_realtime(
        event="stock_update",
        message={"test": "user_admin", "ts": frappe.utils.now()},
        user="Administrator",
        after_commit=False,
    )

    print("Test 3: With your actual logged-in user")
    frappe.publish_realtime(
        event="stock_update",
        message={"test": "user_specific", "ts": frappe.utils.now()},
        user="admin@a2bhospital.com",
        after_commit=False,
    )

    print("Test 4: Listen on 'list_update' event (Frappe built-in)")
    frappe.publish_realtime(
        event="list_update",
        message={"test": "list_update_test", "ts": frappe.utils.now()},
        after_commit=False,
    )

    print("Test 5: Using 'progress' event (well-known Frappe event)")
    frappe.publish_realtime(
        event="progress",
        message={"progress": 50, "test": "progress"},
        after_commit=False,
    )

    print("\nAll 5 tests fired. Check browser console.")
