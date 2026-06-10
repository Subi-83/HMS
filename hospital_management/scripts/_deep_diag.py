import frappe

def run():
    enc_id = "ENC-2026-0004"
    pat_id = "PAT-20260604-0001"

    print(f"\n{'=' * 70}")
    print(f"DEEP DIAGNOSTIC FOR ENCOUNTER: {enc_id}")
    print(f"{'=' * 70}")

    # 1. ALL prescription records for this patient
    print(f"\n[1] ALL Prescriptions for patient {pat_id}:")
    all_rx = frappe.get_all("Prescription",
                             filters={"patient": pat_id},
                             fields=["name", "encounter", "creation", "doctor"])
    for rx in all_rx:
        print(f"    {rx.name}")
        print(f"      encounter: {rx.encounter}")
        print(f"      doctor: {rx.doctor}")
        print(f"      created: {rx.creation}")
        rx_doc = frappe.get_doc("Prescription", rx.name)
        items = rx_doc.get("items") or []
        print(f"      items: {len(items)}")
        for it in items:
            print(f"        - medicine={it.medicine}, dosage={it.dosage}, freq={it.frequency}, days={it.duration_days}, qty={it.quantity}, timing={it.timing}")

    # 2. ALL prescription items for this encounter (direct query)
    print(f"\n[2] Direct query: ALL Prescription Items where parent links to encounter {enc_id}:")
    # Prescription Item is a child table — find ones whose parent (Prescription) has this encounter
    items_via_enc = frappe.db.sql("""
        SELECT pi.name, pi.parent, pi.medicine, pi.dosage, pi.frequency, pi.duration_days, pi.quantity, pi.timing
        FROM `tabPrescription Item` pi
        JOIN `tabPrescription` p ON pi.parent = p.name
        WHERE p.encounter = %s
    """, (enc_id,), as_dict=True)
    print(f"    Found {len(items_via_enc)} items")
    for it in items_via_enc:
        print(f"    - parent={it.parent} medicine={it.medicine} dosage={it.dosage}")

    # 3. Check encounter's own children/prescriptions
    print(f"\n[3] Encounter {enc_id} fields:")
    enc = frappe.get_doc("Encounter", enc_id)
    for f in enc.meta.fields:
        if f.fieldtype in ("Table", "Link") or "prescr" in f.fieldname.lower():
            val = enc.get(f.fieldname)
            if val:
                print(f"    {f.fieldname} ({f.fieldtype}): {val}")

    # 4. Maybe medicines are stored on the encounter itself?
    print(f"\n[4] Check Encounter child tables:")
    for f in enc.meta.fields:
        if f.fieldtype == "Table":
            children = enc.get(f.fieldname) or []
            print(f"    {f.fieldname}: {len(children)} entries")
            if children:
                first = children[0]
                print(f"      sample fields: {list(first.as_dict().keys())[:10]}")

    # 5. Find what API the UI uses
    print(f"\n[5] What does the Billing UI fetch?")
    bill = frappe.get_doc("Billing", "BILL-20260605-0001")
    print(f"    Bill encounter: {bill.encounter}")
    print(f"    Bill prescription field exists: {hasattr(bill, 'prescription')}")
    if hasattr(bill, 'prescription'):
        print(f"    bill.prescription = {bill.prescription}")
