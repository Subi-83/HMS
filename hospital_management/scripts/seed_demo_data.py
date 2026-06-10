"""
Demo data seeder for Hospital Management.

Run:   bench --site hospital.local execute hospital_management.scripts.seed_demo_data.run

Safe to re-run — it skips patients with already-existing phones and
respects appointment slot uniqueness.
"""

import random
from datetime import datetime, timedelta, time

import frappe
from frappe.utils import getdate, today, nowdate, add_days


# ─────────────────────────────────────────────────────────────────────
# Config (defaults: 50 patients, ~10 appts/doctor, ±14 days, medium realism)
# ─────────────────────────────────────────────────────────────────────
NUM_PATIENTS = 50
APPTS_PER_DOCTOR = 10
DAYS_BACK = 14
DAYS_FORWARD = 14
MAX_DAILY_SLOTS = 20         # 10 morning + 10 afternoon
RANDOM_SEED = 42             # deterministic for reproducibility


# ─────────────────────────────────────────────────────────────────────
# Indian-name fixtures
# ─────────────────────────────────────────────────────────────────────
FIRST_NAMES_M = [
    "Aarav", "Aditya", "Arjun", "Ayaan", "Dhruv", "Ishaan", "Karthik",
    "Krishna", "Manoj", "Mohammed", "Nikhil", "Pranav", "Ravi", "Rohan",
    "Sai", "Siddharth", "Suresh", "Tarun", "Varun", "Vikram", "Vishal",
    "Yash", "Anil", "Deepak", "Harish", "Naveen", "Rakesh", "Sandeep",
]
FIRST_NAMES_F = [
    "Aanya", "Aditi", "Ananya", "Anjali", "Bhavna", "Deepika", "Divya",
    "Gauri", "Ishita", "Kavya", "Lakshmi", "Meera", "Neha", "Pooja",
    "Priya", "Radhika", "Riya", "Sangeetha", "Shreya", "Sneha", "Sunita",
    "Tanvi", "Vandana", "Yamini", "Aishwarya", "Bhavya", "Chitra", "Lalitha",
]
LAST_NAMES = [
    "Sharma", "Verma", "Iyer", "Nair", "Reddy", "Rao", "Singh", "Kumar",
    "Patel", "Shah", "Mehta", "Joshi", "Desai", "Pillai", "Menon",
    "Gupta", "Mishra", "Khan", "Pandey", "Naidu", "Krishnan", "Bose",
    "Chatterjee", "Sengupta", "Banerjee",
]
BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
ADDRESSES = [
    "12, MG Road, Bangalore", "45/A, Anna Nagar, Chennai",
    "78, Park Street, Kolkata", "23, Linking Road, Mumbai",
    "9, Connaught Place, New Delhi", "67, Jubilee Hills, Hyderabad",
    "34, FC Road, Pune", "56, Vastrapur, Ahmedabad",
    "11, Salt Lake, Kolkata", "89, Whitefield, Bangalore",
    "21, Bandra West, Mumbai", "5, Banjara Hills, Hyderabad",
    "44, Adyar, Chennai", "17, Civil Lines, Lucknow",
]
COMPLAINTS = [
    "Fever and body ache for 3 days", "Persistent headache", "Chest pain on exertion",
    "Cough with sputum", "Lower back pain", "Recurrent stomach pain",
    "Joint pain in knees", "Skin rash on arms", "Difficulty sleeping",
    "High blood pressure follow-up", "Dizziness on standing",
    "Sore throat and runny nose", "Knee swelling after injury",
    "Routine check-up", "Acid reflux symptoms",
]
DIAGNOSES = [
    "Viral fever — symptomatic treatment advised",
    "Migraine — prescribed analgesics",
    "Hypertension Stage 1 — lifestyle modification",
    "Upper respiratory tract infection",
    "Mechanical lower back pain",
    "Acute gastritis",
    "Osteoarthritis (mild)",
    "Allergic contact dermatitis",
    "Insomnia — sleep hygiene counselled",
    "Essential hypertension — controlled",
    "Postural hypotension",
    "Acute pharyngitis",
    "Soft tissue injury — RICE protocol",
    "Healthy — routine review",
    "GERD — PPI prescribed",
]

# Time slots — must match your generate_time_slots() in booking.py
def _slots(start_h, end_h, count):
    start_min = start_h * 60
    end_min = end_h * 60
    interval = (end_min - start_min) / count
    return [
        f"{int((start_min + interval * i) // 60):02d}:{int((start_min + interval * i) % 60):02d}:00"
        for i in range(count)
    ]

MORNING_SLOTS = _slots(9, 13, 10)    # 09:00 → 13:00, 10 slots
AFTERNOON_SLOTS = _slots(14, 18, 10) # 14:00 → 18:00, 10 slots
ALL_SLOTS = MORNING_SLOTS + AFTERNOON_SLOTS


# ─────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────
def _make_phone(used_phones):
    """Return a new unique 10-digit Indian-style mobile (starts 6-9)."""
    for _ in range(500):
        head = random.choice("6789")
        rest = "".join(random.choices("0123456789", k=9))
        ph = head + rest
        if ph not in used_phones:
            used_phones.add(ph)
            return ph
    raise RuntimeError("Could not generate a unique phone after 500 tries")


def _generate_patient_payload(used_phones):
    gender = random.choice(["Male", "Female"])
    first = random.choice(FIRST_NAMES_M if gender == "Male" else FIRST_NAMES_F)
    last = random.choice(LAST_NAMES)
    name = f"{first} {last}"

    # Age bucket: 15% kids, 70% adults, 15% seniors
    r = random.random()
    if r < 0.15:
        age = random.randint(1, 17)
    elif r < 0.85:
        age = random.randint(18, 59)
    else:
        age = random.randint(60, 85)

    emergency_first = random.choice(FIRST_NAMES_M + FIRST_NAMES_F)

    return {
        "patient_name": name,
        "age": age,
        "gender": gender,
        "phone": _make_phone(used_phones),
        "email": f"{first.lower()}.{last.lower()}{random.randint(10, 999)}@example.com",
        "blood_group": random.choice(BLOOD_GROUPS),
        "address": random.choice(ADDRESSES),
        "emergency_contact": f"{emergency_first} {last}",
        "emergency_phone": _make_phone(used_phones),
    }


def _insert_patient(payload):
    """Mirror api.patient.create_patient — never goes through HTTP."""
    doc = frappe.new_doc("Patient")
    for k, v in payload.items():
        setattr(doc, k, v)
    doc.status = "Active"
    doc.insert(ignore_permissions=True)
    return doc.name


def _existing_slot_map():
    """
    Returns: { (doctor_id, 'YYYY-MM-DD'): set_of_times_already_booked }
    Used to skip any (doctor, date, time) that already has a non-cancelled appt.
    """
    rows = frappe.db.sql("""
        SELECT doctor, appointment_date, appointment_time
        FROM `tabAppointment`
        WHERE status != 'Cancelled'
    """, as_dict=True)
    booked = {}
    for r in rows:
        key = (r["doctor"], str(r["appointment_date"]))
        booked.setdefault(key, set()).add(str(r["appointment_time"]))
    return booked


def _pick_status_for_date(d):
    """Past = mostly Completed; today = mixed; future = Scheduled."""
    today_d = getdate(today())
    if d < today_d:
        r = random.random()
        if r < 0.80:
            return "Completed"
        elif r < 0.90:
            return "Cancelled"
        else:
            return "No Show"
    elif d == today_d:
        return random.choice(["Completed", "Scheduled", "Scheduled"])
    else:
        return "Scheduled"


def _insert_appointment(patient_id, doctor_id, dept, date_str, time_str, status):
    """
    Mirror api.appointment.create_appointment — including the auto-encounter
    creation and the appointment.encounter back-link.
    """
    apt = frappe.new_doc("Appointment")
    apt.patient = patient_id
    apt.doctor = doctor_id
    apt.appointment_date = date_str
    apt.appointment_time = time_str
    apt.department = dept
    apt.reason = random.choice(COMPLAINTS)
    apt.status = status
    apt.insert(ignore_permissions=True)

    # Auto-create encounter (mirrors create_appointment behaviour)
    enc = frappe.new_doc("Encounter")
    enc.patient = patient_id
    enc.appointment = apt.name
    enc.doctor = doctor_id
    enc.encounter_date = date_str

    if status == "Completed":
        # Medium-realism: fill clinical fields, mark Completed
        enc.chief_complaint = apt.reason
        enc.diagnosis = random.choice(DIAGNOSES)
        enc.notes = "Patient advised follow-up if symptoms persist."
        enc.status = "Completed"
    else:
        enc.status = "Open"

    enc.insert(ignore_permissions=True)

    # Link encounter back to appointment (same as the API does)
    frappe.db.set_value("Appointment", apt.name, "encounter", enc.name)

    return apt.name, enc.name


# ─────────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────────
def run():
    random.seed(RANDOM_SEED)

    print("\n" + "=" * 64)
    print("🏥  HOSPITAL DEMO DATA SEEDER")
    print("=" * 64)

    # Pre-load used phones (so re-running stays idempotent)
    used_phones = set()
    for ph in frappe.db.sql_list("SELECT phone FROM `tabPatient` WHERE phone IS NOT NULL"):
        used_phones.add(str(ph))
    for ph in frappe.db.sql_list(
        "SELECT emergency_phone FROM `tabPatient` WHERE emergency_phone IS NOT NULL"
    ):
        used_phones.add(str(ph))

    # ── PATIENTS ────────────────────────────────────────────────────
    print(f"\n📋 Creating {NUM_PATIENTS} patients…")
    created_patient_ids = []
    skipped = 0
    for i in range(NUM_PATIENTS):
        payload = _generate_patient_payload(used_phones)
        try:
            pid = _insert_patient(payload)
            created_patient_ids.append(pid)
            if (i + 1) % 10 == 0:
                print(f"   …{i + 1}/{NUM_PATIENTS}")
        except Exception as e:
            skipped += 1
            frappe.log_error(str(e), "Seed Patient Failed")

    frappe.db.commit()
    print(f"   ✅ Created {len(created_patient_ids)} patients ({skipped} failed)")

    # Pool = all Active patients (so appointments can use existing patients too)
    patient_pool = frappe.db.sql_list(
        "SELECT name FROM `tabPatient` WHERE status='Active'"
    )
    if not patient_pool:
        print("⚠️  No patients in DB — aborting appointment seed.")
        return

    # ── DOCTORS ─────────────────────────────────────────────────────
    doctors = frappe.db.sql("""
        SELECT name, doctor_name, department
        FROM `tabDoctor`
        WHERE status='Active'
        ORDER BY doctor_name
    """, as_dict=True)
    if not doctors:
        print("⚠️  No active doctors — aborting appointment seed.")
        return
    print(f"\n👨‍⚕️ Found {len(doctors)} active doctors")

    # ── APPOINTMENTS ────────────────────────────────────────────────
    booked = _existing_slot_map()
    total_appts = 0
    total_encs = 0
    status_counter = {"Completed": 0, "Scheduled": 0, "Cancelled": 0, "No Show": 0}
    today_d = getdate(today())
    date_range = [
        add_days(today_d, offset)
        for offset in range(-DAYS_BACK, DAYS_FORWARD + 1)
    ]

    print(f"\n📅 Booking up to {APPTS_PER_DOCTOR} appointments per doctor "
          f"across {len(date_range)} days…")

    for doc in doctors:
        did = doc["name"]
        dept = doc["department"]
        booked_for_doc = 0
        attempts = 0
        max_attempts = APPTS_PER_DOCTOR * 6  # cushion for slot collisions

        while booked_for_doc < APPTS_PER_DOCTOR and attempts < max_attempts:
            attempts += 1
            d = random.choice(date_range)
            d_str = str(d)
            key = (did, d_str)

            # Respect 20-slot daily cap
            already = booked.get(key, set())
            if len(already) >= MAX_DAILY_SLOTS:
                continue

            # Pick an unused time slot
            free = [s for s in ALL_SLOTS if s not in already]
            if not free:
                continue
            t = random.choice(free)

            status = _pick_status_for_date(d)
            patient_id = random.choice(patient_pool)

            try:
                apt_name, enc_name = _insert_appointment(
                    patient_id, did, dept, d_str, t, status
                )
                booked.setdefault(key, set()).add(t)
                booked_for_doc += 1
                total_appts += 1
                total_encs += 1
                status_counter[status] = status_counter.get(status, 0) + 1
            except Exception as e:
                # Most likely a race with validate_duplicate — just retry
                frappe.log_error(str(e), f"Seed Appt Failed ({did} {d_str} {t})")

        print(f"   • {doc['doctor_name']:<22} → {booked_for_doc} appts "
              f"({attempts} attempts)")

    frappe.db.commit()

    # ── SUMMARY ─────────────────────────────────────────────────────
    print("\n" + "=" * 64)
    print("✅ DONE")
    print("=" * 64)
    print(f"   Patients created     : {len(created_patient_ids)}")
    print(f"   Appointments created : {total_appts}")
    print(f"   Encounters created   : {total_encs}")
    print(f"   Status breakdown     : {status_counter}")
    total_now = frappe.db.count("Patient")
    appt_now = frappe.db.count("Appointment")
    enc_now = frappe.db.count("Encounter")
    print(f"\n   📊 DB totals now: {total_now} patients, {appt_now} appointments, "
          f"{enc_now} encounters")
    print("\n   Tip: refresh /encounters and /consultation to see them live.\n")
