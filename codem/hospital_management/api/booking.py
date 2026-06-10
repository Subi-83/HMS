"""
Booking & Slot Management API - With proper status calculation
"""
import frappe
from frappe.utils import getdate, add_days, today, nowdate
from datetime import datetime, timedelta


# Configuration
SLOTS_PER_SESSION = 10
MORNING_START = "09:00"
MORNING_END = "13:00"
AFTERNOON_START = "14:00"
AFTERNOON_END = "18:00"


def generate_time_slots(start_time, end_time, count):
    """Generate evenly distributed time slots"""
    start = datetime.strptime(start_time, "%H:%M")
    end = datetime.strptime(end_time, "%H:%M")
    total_minutes = (end - start).total_seconds() / 60
    interval = total_minutes / count
    
    slots = []
    for i in range(count):
        slot_time = start + timedelta(minutes=interval * i)
        slots.append(slot_time.strftime("%H:%M:%S"))
    return slots


@frappe.whitelist(allow_guest=True)
def get_doctor_calendar(doctor, from_date=None, to_date=None):
    """Get availability calendar for a doctor"""
    try:
        from_date = from_date or today()
        to_date = to_date or add_days(today(), 30)
        
        TOTAL_SLOTS = SLOTS_PER_SESSION * 2  # 20 slots per day
        
        # Get FRESH appointment counts from DB
        appointments = frappe.db.sql("""
            SELECT 
                DATE(appointment_date) as appt_date,
                COUNT(*) as booked_count
            FROM `tabAppointment`
            WHERE doctor = %s
            AND appointment_date BETWEEN %s AND %s
            AND status != 'Cancelled'
            GROUP BY DATE(appointment_date)
        """, (doctor, from_date, to_date), as_dict=True)
        
        # Build booking map
        booking_map = {}
        for a in appointments:
            date_key = str(a.appt_date)
            booking_map[date_key] = int(a.booked_count or 0)
        
        # Log for debugging
        frappe.logger().info(f"Calendar for {doctor}: {booking_map}")
        
        # Generate calendar
        calendar = []
        current = getdate(from_date)
        end = getdate(to_date)
        today_date = getdate(today())
        
        while current <= end:
            date_str = str(current)
            booked = booking_map.get(date_str, 0)
            
            # Cap booked at total
            if booked > TOTAL_SLOTS:
                booked = TOTAL_SLOTS
            
            available = TOTAL_SLOTS - booked
            
            # Calculate percent
            if TOTAL_SLOTS > 0:
                percent = (booked / TOTAL_SLOTS) * 100
            else:
                percent = 0
            
            # Determine status
            if booked >= TOTAL_SLOTS:
                status = "full"
            elif percent >= 50:
                status = "half"
            else:
                status = "free"
            
            # For today: reduce available by expired slots
            if current == today_date:
                from frappe.utils import now_datetime
                current_time = now_datetime().strftime("%H:%M:%S")
                
                # Count how many slots have already passed
                from datetime import datetime as dt, timedelta as td
                morning_start = dt.strptime("09:00", "%H:%M")
                morning_end = dt.strptime("13:00", "%H:%M")
                afternoon_start = dt.strptime("14:00", "%H:%M")
                afternoon_end = dt.strptime("18:00", "%H:%M")
                now = dt.strptime(current_time[:5], "%H:%M")
                
                expired_count = 0
                # Count expired morning slots
                morning_interval = (morning_end - morning_start).total_seconds() / 60 / 10
                for i in range(10):
                    slot_time = morning_start + td(minutes=morning_interval * i)
                    if now > slot_time:
                        expired_count += 1
                
                # Count expired afternoon slots
                afternoon_interval = (afternoon_end - afternoon_start).total_seconds() / 60 / 10
                for i in range(10):
                    slot_time = afternoon_start + td(minutes=afternoon_interval * i)
                    if now > slot_time:
                        expired_count += 1
                
                # Reduce available by expired (that aren't already booked)
                expired_and_free = max(0, expired_count - booked)
                available = max(0, available - expired_and_free)
                percent = ((booked + expired_count) / TOTAL_SLOTS) * 100 if TOTAL_SLOTS > 0 else 0
                
                if available == 0:
                    status = "full"
                elif percent >= 50:
                    status = "half"
            
            calendar.append({
                "date": date_str,
                "booked": booked,
                "total": TOTAL_SLOTS,
                "available": available,
                "status": status,
                "percent": round(percent, 1),
                "is_past": current < today_date,
                "is_today": current == today_date,
            })
            current = add_days(current, 1)
        
        return {
            "success": True,
            "data": calendar,
            "total_slots_per_day": TOTAL_SLOTS,
            "slots_per_session": SLOTS_PER_SESSION,
            "debug_booking_map": booking_map,  # For debugging
        }
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Get Doctor Calendar Error")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_available_slots(doctor, date):
    """Get available time slots for a specific doctor on a specific date"""
    try:
        morning_slots = generate_time_slots(MORNING_START, MORNING_END, SLOTS_PER_SESSION)
        afternoon_slots = generate_time_slots(AFTERNOON_START, AFTERNOON_END, SLOTS_PER_SESSION)
        
        # Get booked slots - check multiple time formats
        booked = frappe.db.sql("""
            SELECT 
                TIME_FORMAT(appointment_time, '%%H:%%i:%%s') as time_full,
                TIME_FORMAT(appointment_time, '%%H:%%i') as time_short,
                appointment_time,
                patient_name, 
                name
            FROM `tabAppointment`
            WHERE doctor = %s
            AND appointment_date = %s
            AND status != 'Cancelled'
        """, (doctor, date), as_dict=True)
        
        # Build set of booked times
        booked_times_set = set()
        booked_details = {}
        
        for b in booked:
            for t in [str(b.get("time_full", "")), str(b.get("time_short", "")), str(b.get("appointment_time", ""))]:
                if t:
                    booked_times_set.add(t)
                    parts = t.split(":")
                    if len(parts) >= 2:
                        booked_times_set.add(f"{parts[0].zfill(2)}:{parts[1].zfill(2)}:00")
                        booked_times_set.add(f"{parts[0].zfill(2)}:{parts[1].zfill(2)}")
            if b.get("time_full"):
                booked_details[str(b["time_full"])] = b
        
        def normalize_time(time_str):
            parts = time_str.split(":")
            if len(parts) == 2:
                return f"{parts[0].zfill(2)}:{parts[1].zfill(2)}:00"
            return time_str
        
        # Check if this is today
        from frappe.utils import now_datetime
        is_today = str(date) == str(today())
        current_time = now_datetime().strftime("%H:%M:%S") if is_today else "00:00:00"
        
        def build_slot(time_str, session):
            normalized = normalize_time(time_str)
            time_short = time_str[:5] if len(time_str) > 5 else time_str
            is_booked = (
                normalized in booked_times_set or
                time_str in booked_times_set or
                time_short in booked_times_set
            )
            
            # Check if slot time has passed (for today only)
            is_expired = False
            if is_today:
                is_expired = normalized <= current_time
            
            details = booked_details.get(normalized, {})
            return {
                "time": time_str,
                "display_time": format_time_display(time_str),
                "session": session,
                "is_booked": is_booked,
                "is_expired": is_expired,
                "patient": details.get("patient_name") if is_booked else None,
                "appointment_id": details.get("name") if is_booked else None,
            }
        
        morning_data = [build_slot(t, "Morning") for t in morning_slots]
        afternoon_data = [build_slot(t, "Afternoon") for t in afternoon_slots]
        
        # Available = not booked AND not expired
        all_slots = morning_data + afternoon_data
        available = sum(1 for s in all_slots if not s["is_booked"] and not s.get("is_expired"))
        booked = sum(1 for s in all_slots if s["is_booked"])
        expired = sum(1 for s in all_slots if s.get("is_expired") and not s["is_booked"])
        
        return {
            "success": True,
            "data": {
                "morning": morning_data,
                "afternoon": afternoon_data,
                "total_slots": SLOTS_PER_SESSION * 2,
                "available_count": available,
                "booked_count": booked,
                "expired_count": expired,
                "is_today": is_today,
            }
        }
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Get Available Slots Error")
        return {"success": False, "error": str(e)}


def format_time_display(time_str):
    """Convert 24h time to 12h display format"""
    try:
        t = datetime.strptime(time_str.split(":")[0] + ":" + time_str.split(":")[1], "%H:%M")
        return t.strftime("%I:%M %p")
    except:
        return time_str


@frappe.whitelist(allow_guest=True)
def book_appointment_slot(doctor, appointment_date, appointment_time, patient=None, 
                          new_patient=None, reason=None):
    """Book an appointment slot"""
    try:
        # Normalize time format
        if appointment_time and len(appointment_time.split(":")) == 2:
            appointment_time = appointment_time + ":00"
        
        # Check if slot is already booked
        existing = frappe.db.sql("""
            SELECT name FROM `tabAppointment`
            WHERE doctor = %s
            AND appointment_date = %s
            AND (
                appointment_time = %s 
                OR appointment_time = %s
                OR TIME_FORMAT(appointment_time, '%%H:%%i:%%s') = %s
                OR TIME_FORMAT(appointment_time, '%%H:%%i') = %s
            )
            AND status != 'Cancelled'
            LIMIT 1
        """, (doctor, appointment_date, appointment_time, appointment_time[:5], appointment_time, appointment_time[:5]))
        
        if existing:
            return {
                "success": False, 
                "error": f"This slot ({appointment_time}) is already booked."
            }
        
        # Get or create patient
        patient_id = patient
        patient_data = None
        
        if not patient_id and new_patient:
            if isinstance(new_patient, str):
                import json
                new_patient = json.loads(new_patient)
            
            existing_patient = frappe.db.exists("Patient", {"phone": new_patient.get("phone")})
            if existing_patient:
                patient_id = existing_patient
                patient_data = frappe.get_doc("Patient", patient_id).as_dict()
            else:
                p_doc = frappe.new_doc("Patient")
                p_doc.patient_name = new_patient.get("patient_name")
                p_doc.age = new_patient.get("age")
                p_doc.gender = new_patient.get("gender")
                p_doc.phone = new_patient.get("phone")
                p_doc.email = new_patient.get("email")
                p_doc.blood_group = new_patient.get("blood_group")
                p_doc.address = new_patient.get("address")
                p_doc.emergency_contact = new_patient.get("emergency_contact")
                p_doc.emergency_phone = new_patient.get("emergency_phone")
                p_doc.status = "Active"
                p_doc.insert(ignore_permissions=True)
                patient_id = p_doc.name
                patient_data = p_doc.as_dict()
        
        if not patient_id:
            return {"success": False, "error": "Patient information required"}
        
        doctor_doc = frappe.get_doc("Doctor", doctor)
        
        # Create appointment
        appt = frappe.new_doc("Appointment")
        appt.patient = patient_id
        appt.doctor = doctor
        appt.department = doctor_doc.department
        appt.appointment_date = appointment_date
        appt.appointment_time = appointment_time
        appt.reason = reason
        appt.status = "Scheduled"
        appt.insert(ignore_permissions=True)
        
        # Auto-create encounter
        try:
            enc = frappe.new_doc("Encounter")
            enc.patient = patient_id
            enc.appointment = appt.name
            enc.doctor = doctor
            enc.encounter_date = appointment_date
            enc.status = "Open"
            enc.insert(ignore_permissions=True)
            frappe.db.set_value("Appointment", appt.name, "encounter", enc.name)
        except Exception as e:
            frappe.log_error(str(e), "Encounter creation failed")
        
        frappe.db.commit()
        
        return {
            "success": True,
            "data": {
                "appointment_id": appt.name,
                "patient_id": patient_id,
                "doctor": doctor,
                "doctor_name": doctor_doc.doctor_name,
                "date": appointment_date,
                "time": appointment_time,
                "patient_data": patient_data,
            },
            "message": "Appointment booked successfully!"
        }
    except Exception as e:
        frappe.db.rollback()
        frappe.log_error(frappe.get_traceback(), "Book Appointment Slot Error")
        return {"success": False, "error": str(e)}


def _normalize_phone(raw):
    """
    Strip everything except digits, then drop common prefixes so that
    '09003024407', '9003024407', '+91 9003024407', '+91-90030 24407',
    '919003024407' all normalize to '9003024407'.
    """
    if raw is None:
        return ""
    digits = "".join(ch for ch in str(raw) if ch.isdigit())
    if not digits:
        return ""
    # Drop a leading single 0 (Indian local-dial prefix)
    if len(digits) > 10 and digits.startswith("0"):
        digits = digits.lstrip("0")
    # Drop leading country code 91 if present and length is 12 (91 + 10)
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    return digits


@frappe.whitelist(allow_guest=True)
def search_patient_by_phone(phone):
    """
    Search patients by PRIMARY phone only (not emergency_phone).
    Match is performed on a normalized digits-only form so leading
    zeros, country codes and formatting characters don't matter.
    """
    try:
        if not phone:
            return {"success": False, "error": "Phone number required"}

        normalized = _normalize_phone(phone)
        if not normalized:
            return {"success": True, "data": [], "exists": False, "count": 0}

        # Strip non-digits from tabPatient.phone at query time so we compare
        # like-for-like. Also LIKE-suffix-match to catch numbers stored with
        # a country code (e.g. '+919003024407' stored, '9003024407' typed).
        patients = frappe.db.sql("""
            SELECT
                name,
                patient_name,
                age,
                gender,
                phone,
                email,
                blood_group,
                address,
                emergency_contact,
                emergency_phone,
                status
            FROM `tabPatient`
            WHERE REGEXP_REPLACE(COALESCE(phone, ''), '[^0-9]', '') = %s
               OR REGEXP_REPLACE(COALESCE(phone, ''), '[^0-9]', '') LIKE %s
            ORDER BY creation DESC
        """, (normalized, "%" + normalized), as_dict=True)

        frappe.logger().info(
            f"Phone search (primary-only) for '{phone}' -> normalized '{normalized}' "
            f"found {len(patients)} patient(s)"
        )

        if patients:
            return {
                "success": True,
                "data": patients,
                "exists": True,
                "count": len(patients),
            }

        return {"success": True, "data": [], "exists": False, "count": 0}
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Search Patient By Phone Error")
        return {"success": False, "error": str(e)}


