import frappe

def run():
    pf = frappe.get_doc('Print Format', 'Hospital Bill A2B')
    html = pf.html

    # FIX 1: Add safe left padding to patient column (was 0, now 4px)
    old_patient_col = '<div class="col" style="width:50%; padding-right:10px;">'
    new_patient_col = '<div class="col" style="width:50%; padding-left:4px; padding-right:10px;">'

    if old_patient_col in html:
        html = html.replace(old_patient_col, new_patient_col)
        print("Patient column padding added")

    # FIX 2: Reduce min-width of labels to prevent overflow
    old_kv = '.kv b { color: #111; display: inline-block; min-width: 110px; }'
    new_kv = '.kv b { color: #111; display: inline-block; min-width: 95px; }'

    if old_kv in html:
        html = html.replace(old_kv, new_kv)
        print("Label min-width reduced (110px to 95px)")

    pf.html = html
    pf.save()
    frappe.db.commit()
    print("\nAlignment fix applied")
