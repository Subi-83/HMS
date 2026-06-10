import frappe
import json

def run():
    # Look up the bill from your screenshot
    bill_id = "BILL-20260605-0001"

    print("=" * 70)
    print(f"DIAGNOSTIC: {bill_id}")
    print("=" * 70)

    try:
        bill = frappe.get_doc("Billing", bill_id)
        print(f"\nBill: {bill.name}")
        print(f"  Encounter: {bill.encounter}")
        print(f"  Medicine charges: {bill.medicine_charges}")
        print(f"  Lab charges: {bill.lab_charges}")
    except Exception as e:
        print(f"Bill lookup failed: {e}")
        return

    if not bill.encounter:
        print("\nNO encounter linked to this bill!")
        return

    # ── Prescription investigation ──
    print(f"\n{'─' * 70}")
    print(f"PRESCRIPTIONS for encounter {bill.encounter}:")
    print(f"{'─' * 70}")
    rx_list = frappe.get_all("Prescription",
                              filters={"encounter": bill.encounter},
                              fields=["name", "creation"])
    print(f"Found {len(rx_list)} prescription(s)")

    for rx in rx_list:
        rx_doc = frappe.get_doc("Prescription", rx.name)
        print(f"\n  Prescription: {rx.name}")
        items = rx_doc.get("items") or []
        print(f"    Items count: {len(items)}")
        if items:
            # Show first item's full field structure
            print(f"\n    First item field structure:")
            first = items[0]
            for field in first.meta.get("fields", []):
                fieldname = field.get("fieldname")
                if fieldname and not fieldname.startswith("_"):
                    val = first.get(fieldname)
                    print(f"      {fieldname}: {val}")

    # ── Lab tests investigation ──
    print(f"\n{'─' * 70}")
    print(f"LAB TESTS for encounter {bill.encounter}:")
    print(f"{'─' * 70}")
    lab_list = frappe.get_all("Lab Test",
                               filters={"encounter": bill.encounter},
                               fields=["name", "test_name", "status", "result"])
    print(f"Found {len(lab_list)} lab test(s)")
    for lab in lab_list:
        print(f"\n  {lab.name}")
        print(f"    test_name: {lab.test_name}")
        print(f"    status:    {lab.status}")
        print(f"    result:    {repr(lab.result)}")

        # Show full field structure
        lab_doc = frappe.get_doc("Lab Test", lab.name)
        print(f"    ─ All fields ─")
        for field in lab_doc.meta.get("fields", []):
            fieldname = field.get("fieldname")
            if fieldname and not fieldname.startswith("_"):
                val = lab_doc.get(fieldname)
                if val:
                    print(f"      {fieldname}: {val}")

    # ── Check Prescription Item DocType structure ──
    print(f"\n{'─' * 70}")
    print(f"PRESCRIPTION ITEM DOCTYPE FIELDS:")
    print(f"{'─' * 70}")
    try:
        pi_meta = frappe.get_meta("Prescription Item")
        for f in pi_meta.fields:
            if not f.fieldname.startswith("_"):
                print(f"  {f.fieldname} ({f.fieldtype})")
    except Exception as e:
        print(f"  Error: {e}")
