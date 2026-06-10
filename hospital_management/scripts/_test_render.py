import frappe
import traceback

def run():
    bill_id = "BILL-20260605-0001"
    print(f"\nTesting render for: {bill_id}\n")
    try:
        html = frappe.get_print(
            doctype="Billing",
            name=bill_id,
            print_format="Hospital Bill A2B",
            no_letterhead=1,
        )
        print(f"SUCCESS: Rendered {len(html)} chars")
    except Exception as e:
        print(f"\n!!! RENDER FAILED !!!")
        print(f"Error type: {type(e).__name__}")
        print(f"Message: {str(e)}")
        print(f"\nFull traceback:")
        traceback.print_exc()
