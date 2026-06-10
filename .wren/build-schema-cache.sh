#!/usr/bin/env bash
# Run ONCE — builds schema-cache.txt used by ask-ollama.sh
set -euo pipefail

CACHE="/home/rohit/frappe-bench/apps/hospital_management/.wren/schema-cache.txt"

cat > "$CACHE" << 'SCHEMAEOF'
═══ COLUMN REFERENCE (use ONLY these columns) ═══

`tabDoctor`           → name(PK), doctor_name, specialization, department,
                        phone, email, consultation_fee, status,
                        qualification, experience_years

`tabPatient`          → name(PK), patient_name, age, gender, phone, email,
                        blood_group, status, address,
                        emergency_contact, emergency_phone

`tabAppointment`      → name(PK), patient, patient_name, doctor, department,
                        appointment_date, appointment_time, status,
                        reason, encounter, notes

`tabEncounter`        → name(PK), patient, doctor, appointment, prescription,
                        billing, status, notes, diagnosis

`tabBilling`          → name(PK), patient, encounter, appointment,
                        total_amount, payment_status, billing_date

`tabPayment History`  → name(PK), parent(FK→tabBilling.name), amount,
                        payment_date, payment_method

`tabPrescription`     → name(PK), patient, doctor, encounter,
                        prescription_date, notes

`tabPrescription Item`→ name(PK), parent(FK→tabPrescription.name), medicine,
                        dosage, frequency, duration

`tabLab Test`         → name(PK), patient, doctor, encounter, test_name,
                        status, result, test_date

`tabLab Test Master`  → name(PK), test_name, normal_range, unit, description

`tabMedicine Master`  → name(PK), medicine_name, category, unit, description

`tabDepartment`       → name(PK), department_name, head_doctor, phone

═══ JOIN RELATIONSHIPS ═══
`tabDoctor`.department          = `tabDepartment`.name
`tabAppointment`.patient        = `tabPatient`.name
`tabAppointment`.doctor         = `tabDoctor`.name
`tabAppointment`.department     = `tabDepartment`.name
`tabAppointment`.encounter      = `tabEncounter`.name
`tabEncounter`.patient          = `tabPatient`.name
`tabEncounter`.doctor           = `tabDoctor`.name
`tabEncounter`.appointment      = `tabAppointment`.name
`tabEncounter`.prescription     = `tabPrescription`.name
`tabEncounter`.billing          = `tabBilling`.name
`tabBilling`.patient            = `tabPatient`.name
`tabBilling`.encounter          = `tabEncounter`.name
`tabBilling`.appointment        = `tabAppointment`.name
`tabPayment History`.parent     = `tabBilling`.name
`tabPrescription`.patient       = `tabPatient`.name
`tabPrescription`.doctor        = `tabDoctor`.name
`tabPrescription`.encounter     = `tabEncounter`.name
`tabPrescription Item`.parent   = `tabPrescription`.name
`tabPrescription Item`.medicine = `tabMedicine Master`.name
`tabLab Test`.patient           = `tabPatient`.name
`tabLab Test`.doctor            = `tabDoctor`.name
`tabLab Test`.encounter         = `tabEncounter`.name
`tabLab Test`.test_name         = `tabLab Test Master`.name

═══ STATUS ENUM VALUES ═══
`tabAppointment`.status     : 'Scheduled' | 'Completed' | 'Cancelled' | 'No Show'
`tabEncounter`.status       : 'Open' | 'Completed'
`tabBilling`.payment_status : 'Paid' | 'Partial Payment' | 'Unpaid'
`tabLab Test`.status        : 'Pending' | 'Completed' | 'Cancelled'
`tabDoctor`.status          : 'Active' | 'Inactive'
`tabPatient`.status         : 'Active' | 'Inactive'
SCHEMAEOF

echo "✅ Schema cache written → $CACHE"
echo "   $(wc -l < "$CACHE") lines."
