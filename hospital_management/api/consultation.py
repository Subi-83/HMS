"""
Consultation API - Doctor's complete workflow with FIXED quantity calculation
"""
import frappe
from hospital_management.api.auth import is_current_user_doctor, get_current_doctor_id
import json
import math
from frappe.utils import today, add_days, getdate


@frappe.whitelist(allow_guest=True)
def get_doctor_appointments(doctor, status="Scheduled", date=None):
    try:
        # [DOCTOR SCOPE] Doctors may only query their own appointments
        if is_current_user_doctor():
            did = get_current_doctor_id()
            if not did or did != doctor:
                return {"success": True, "data": [], "count": 0}

        filters = {"doctor": doctor}
        if status and status != "all":
            filters["status"] = status
        if date:
            filters["appointment_date"] = date
        
        appointments = frappe.get_all(
            "Appointment",
            filters=filters,
            fields=["name", "patient", "patient_name", "appointment_date",
                    "appointment_time", "status", "reason", "encounter", "department"],
            order_by="appointment_date asc, appointment_time asc"
        )
        
        for apt in appointments:
            if apt.get("patient"):
                patient = frappe.db.get_value(
                    "Patient", apt["patient"],
                    ["age", "gender", "phone", "blood_group"],
                    as_dict=True
                )
                if patient:
                    apt.update(patient)
                apt["total_visits"] = frappe.db.count("Encounter", {"patient": apt["patient"]})
        
        return {"success": True, "data": appointments, "count": len(appointments)}
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Get Doctor Appointments Error")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_consultation_data(appointment):
    try:
        apt = frappe.get_doc("Appointment", appointment).as_dict()
        # [DOCTOR SCOPE] Block opening an appointment that does not belong to this doctor
        if is_current_user_doctor():
            did = get_current_doctor_id()
            if not did or apt.get("doctor") != did:
                return {"success": False, "error": "You are not authorised to view this consultation."}
        patient = frappe.get_doc("Patient", apt["patient"]).as_dict()
        
        encounters = frappe.get_all(
            "Encounter",
            filters={"patient": apt["patient"]},
            fields=["name", "encounter_date", "doctor", "chief_complaint",
                    "diagnosis", "notes", "prescription", "billing", "status"],
            order_by="encounter_date desc",
            limit=10
        )
        
        for enc in encounters:
            if enc.get("doctor"):
                enc["doctor_name"] = frappe.db.get_value("Doctor", enc["doctor"], "doctor_name")
            
            if enc.get("prescription"):
                try:
                    prescription = frappe.get_doc("Prescription", enc["prescription"]).as_dict()
                    enc["prescription_data"] = {
                        "name": prescription["name"],
                        "total_amount": prescription.get("total_amount", 0),
                        "medicines": prescription.get("medicines", []),
                        "notes": prescription.get("notes"),
                    }
                except:
                    enc["prescription_data"] = None
        
        lab_tests = frappe.get_all(
            "Lab Test",
            filters={"patient": apt["patient"]},
            fields=["name", "test_name", "test_date", "result", "status",
                    "charges", "payment_status", "doctor"],
            order_by="test_date desc",
            limit=20
        )
        
        prescriptions = frappe.get_all(
            "Prescription",
            filters={"patient": apt["patient"]},
            fields=["name", "prescription_date", "doctor", "total_amount", "status"],
            order_by="prescription_date desc",
            limit=10
        )
        for p in prescriptions:
            if p.get("doctor"):
                p["doctor_name"] = frappe.db.get_value("Doctor", p["doctor"], "doctor_name")
            p["medicines"] = frappe.get_all(
                "Prescription Item",
                filters={"parent": p["name"]},
                fields=["medicine", "dosage", "frequency", "duration_days", "quantity", "amount", "timing", "unit_price"]
            )
        
        return {
            "success": True,
            "data": {
                "appointment": apt,
                "patient": patient,
                "encounters": encounters,
                "lab_tests": lab_tests,
                "prescriptions": prescriptions,
                "summary": {
                    "total_visits": len(encounters),
                    "total_prescriptions": len(prescriptions),
                    "total_lab_tests": len(lab_tests),
                }
            }
        }
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Get Consultation Data Error")
        return {"success": False, "error": str(e)}


def safe_int(value, default=0):
    if value is None or value == '':
        return default
    try:
        return int(float(value))
    except (ValueError, TypeError):
        return default


def safe_float(value, default=0.0):
    if value is None or value == '':
        return default
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def calculate_quantity(dosage_amount, frequency, duration_days):
    """
    EXACT SAME LOGIC AS FRONTEND:
    Quantity = ceil(dosage_amount × doses_per_day × days)
    """
    dosage = safe_float(dosage_amount, 1.0)
    days = safe_int(duration_days, 1)
    freq = str(frequency or "").strip()
    
    if not freq or days <= 0 or dosage <= 0:
        return 0
    
    if freq == "SOS":
        return int(math.ceil(dosage * days))
    
    parts = freq.split("-")
    doses_per_day = sum(1 for p in parts if p.strip() == "1")
    
    if doses_per_day == 0:
        return 0
    
    return int(math.ceil(dosage * doses_per_day * days))


@frappe.whitelist(allow_guest=True)
def complete_consultation(appointment, chief_complaint=None, diagnosis=None,
                          notes=None, prescription_data=None, lab_tests=None,
                          next_visit_date=None):
    try:
        if isinstance(prescription_data, str):
            prescription_data = json.loads(prescription_data) if prescription_data else None
        if isinstance(lab_tests, str):
            lab_tests = json.loads(lab_tests) if lab_tests else []
        
        apt = frappe.get_doc("Appointment", appointment)
        
        # ========== ENCOUNTER ==========
        if apt.encounter:
            encounter = frappe.get_doc("Encounter", apt.encounter)
            encounter.chief_complaint = chief_complaint
            encounter.diagnosis = diagnosis
            encounter.notes = notes
            encounter.status = "Completed"
            encounter.save(ignore_permissions=True)
        else:
            encounter = frappe.new_doc("Encounter")
            encounter.patient = apt.patient
            encounter.doctor = apt.doctor
            encounter.appointment = apt.name
            encounter.encounter_date = apt.appointment_date
            encounter.chief_complaint = chief_complaint
            encounter.diagnosis = diagnosis
            encounter.notes = notes
            encounter.status = "Completed"
            encounter.insert(ignore_permissions=True)
            apt.encounter = encounter.name
        
        # ========== PRESCRIPTION - FIXED QUANTITY LOGIC ==========
        prescription_id = None
        if prescription_data and prescription_data.get("medicines"):
            
            # Create prescription header first
            pres = frappe.new_doc("Prescription")
            pres.patient = apt.patient
            pres.doctor = apt.doctor
            pres.encounter = encounter.name
            pres.prescription_date = apt.appointment_date
            pres.notes = prescription_data.get("notes")
            pres.status = "Active"
            pres.total_amount = 0
            pres.flags.ignore_validate = True
            pres.flags.ignore_mandatory = True
            pres.insert(ignore_permissions=True)
            prescription_id = pres.name
            
            total_amount = 0.0
            valid_medicines = []
            
            # Process each medicine
            for med in prescription_data.get("medicines", []):
                medicine_name = med.get("medicine")
                if not medicine_name:
                    continue
                
                # Get FRESH unit price from database
                unit_price = safe_float(
                    frappe.db.get_value("Medicine Master", medicine_name, "unit_price"),
                    0
                )
                
                # ============================================================
                # CRITICAL: Calculate quantity using SAME formula as frontend
                # ============================================================
                dosage_amount = safe_float(med.get("dosage_amount", 1), 1.0)
                frequency = str(med.get("frequency", "")).strip()
                duration_days = safe_int(med.get("duration_days", 1), 1)
                
                # Try frontend quantity first
                qty = safe_int(med.get("quantity"), 0)
                
                # If invalid, recalculate
                if qty <= 0:
                    qty = calculate_quantity(dosage_amount, frequency, duration_days)
                
                if qty <= 0:
                    frappe.log_error(
                        f"Invalid quantity for {medicine_name}: dose={dosage_amount}, freq={frequency}, days={duration_days}",
                        "Quantity Calculation"
                    )
                    continue
                
                amount = qty * unit_price
                total_amount += amount
                
                # ============================================================
                # CRITICAL FIX: Use frappe.db.sql to INSERT directly
                # This bypasses any DocType field stripping issues
                # ============================================================
                import uuid
                child_name = "new-" + str(uuid.uuid4())[:10].replace("-", "")
                
                frappe.db.sql("""
                    INSERT INTO `tabPrescription Item` 
                    (name, parent, parenttype, parentfield, 
                     medicine, dosage, frequency, duration_days, timing,
                     quantity, unit_price, amount, idx, creation, modified, owner, modified_by, docstatus)
                    VALUES 
                    (%(name)s, %(parent)s, 'Prescription', 'medicines',
                     %(medicine)s, %(dosage)s, %(frequency)s, %(duration_days)s, %(timing)s,
                     %(quantity)s, %(unit_price)s, %(amount)s, %(idx)s, NOW(), NOW(), 'Administrator', 'Administrator', 0)
                """, {
                    "name": child_name,
                    "parent": pres.name,
                    "medicine": medicine_name,
                    "dosage": str(med.get("dosage", "")),
                    "frequency": frequency,
                    "duration_days": duration_days,
                    "timing": str(med.get("timing", "")),
                    "quantity": qty,           # FORCED quantity
                    "unit_price": unit_price,  # FORCED unit price
                    "amount": amount,          # FORCED amount
                    "idx": len(valid_medicines) + 1,
                })
                
                valid_medicines.append({
                    "medicine": medicine_name,
                    "quantity": qty,
                })
                
                frappe.logger().info(
                    f"Prescription Item inserted: {medicine_name} "
                    f"qty={qty} unit_price={unit_price} amount={amount}"
                )
            
            # Update prescription total
            frappe.db.set_value("Prescription", pres.name, "total_amount", total_amount)
            frappe.db.commit()
            
            # ============================================================
            # STOCK DEDUCTION
            # ============================================================
            for vm in valid_medicines:
                try:
                    med_doc = frappe.get_doc("Medicine Master", vm["medicine"])
                    old_stock = med_doc.stock_quantity
                    deduct_qty = vm["quantity"]
                    
                    if old_stock >= deduct_qty:
                        new_stock = old_stock - deduct_qty
                        frappe.db.set_value(
                            "Medicine Master", 
                            vm["medicine"], 
                            "stock_quantity", 
                            new_stock
                        )
                        frappe.logger().info(
                            f"Stock: {vm['medicine']} | {old_stock} - {deduct_qty} = {new_stock}"
                        )
                    else:
                        frappe.db.set_value(
                            "Medicine Master", 
                            vm["medicine"], 
                            "stock_quantity", 
                            0
                        )
                        frappe.log_error(
                            f"Low stock: {vm['medicine']} - had {old_stock}, needed {deduct_qty}",
                            "Stock Warning"
                        )
                except Exception as stock_err:
                    frappe.log_error(str(stock_err), f"Stock deduction failed: {vm['medicine']}")
            
            # Link prescription to encounter
            encounter.prescription = pres.name
            encounter.save(ignore_permissions=True)
        
        # ========== LAB TESTS ==========
        lab_test_ids = []
        for test in (lab_tests or []):
            if not test.get("test_name"):
                continue
            
            charges = safe_float(test.get("charges"), 0)
            if charges == 0:
                charges = safe_float(
                    frappe.db.get_value("Lab Test Master", test["test_name"], "standard_charges"),
                    0
                )
            
            try:
                lt = frappe.new_doc("Lab Test")
                lt.patient = apt.patient
                lt.doctor = apt.doctor
                lt.encounter = encounter.name
                lt.test_name = test["test_name"]
                lt.test_date = apt.appointment_date
                lt.charges = charges
                lt.status = "Pending"
                lt.payment_status = "Unpaid"
                lt.amount_paid = 0
                lt.notes = test.get("notes")
                lt.insert(ignore_permissions=True)
                lab_test_ids.append(lt.name)
            except Exception as e:
                frappe.log_error(str(e), f"Lab test creation failed: {test.get('test_name')}")
        
        # ========== UPDATE APPOINTMENT ==========
        apt.status = "Completed"
        apt.save(ignore_permissions=True)
        
        # ========== NEXT VISIT ==========
        next_appointment_id = None
        if next_visit_date:
            try:
                existing = frappe.db.exists("Appointment", {
                    "doctor": apt.doctor,
                    "patient": apt.patient,
                    "appointment_date": next_visit_date,
                    "appointment_time": "10:00:00",
                    "status": ["!=", "Cancelled"]
                })
                
                if not existing:
                    next_apt = frappe.new_doc("Appointment")
                    next_apt.patient = apt.patient
                    next_apt.doctor = apt.doctor
                    next_apt.department = apt.department
                    next_apt.appointment_date = next_visit_date
                    next_apt.appointment_time = "10:00:00"
                    next_apt.reason = f"Follow-up visit (from {apt.name})"
                    next_apt.status = "Scheduled"
                    next_apt.insert(ignore_permissions=True)
                    next_appointment_id = next_apt.name
                    
                    try:
                        next_enc = frappe.new_doc("Encounter")
                        next_enc.patient = apt.patient
                        next_enc.doctor = apt.doctor
                        next_enc.appointment = next_apt.name
                        next_enc.encounter_date = next_visit_date
                        next_enc.status = "Open"
                        next_enc.insert(ignore_permissions=True)
                        frappe.db.set_value("Appointment", next_apt.name, "encounter", next_enc.name)
                    except Exception as e:
                        frappe.log_error(str(e), "Next visit encounter failed")
            except Exception as e:
                frappe.log_error(str(e), "Next visit appointment failed")
        
        frappe.db.commit()
        
        return {
            "success": True,
            "data": {
                "encounter_id": encounter.name,
                "prescription_id": prescription_id,
                "lab_test_ids": lab_test_ids,
                "next_appointment_id": next_appointment_id,
                "appointment_status": "Completed",
            },
            "message": "Consultation completed successfully!"
        }
    except Exception as e:
        frappe.db.rollback()
        frappe.log_error(frappe.get_traceback(), "Complete Consultation Error")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_doctors_for_consultation():
    """Get list of doctors with correct appointment counts"""
    try:
        # [DOCTOR SCOPE] Doctors can only see themselves in the consultation list
        _doctor_filters = {"status": "Active"}
        if is_current_user_doctor():
            did = get_current_doctor_id()
            if not did:
                return {"success": True, "data": []}
            _doctor_filters["name"] = did

        doctors = frappe.get_all(
            "Doctor",
            filters=_doctor_filters,
            fields=["name", "doctor_name", "specialization", "department",
                    "phone", "email", "consultation_fee", "experience_years"],
            order_by="doctor_name asc"
        )
        
        for doc in doctors:
            # Pending = Scheduled appointments (any date)
            doc["pending_count"] = frappe.db.sql("""
                SELECT COUNT(*) FROM `tabAppointment`
                WHERE doctor = %s AND status = 'Scheduled'
            """, doc["name"])[0][0]
            
            # Today = ALL appointments for today (scheduled + completed)
            doc["today_count"] = frappe.db.sql("""
                SELECT COUNT(*) FROM `tabAppointment`
                WHERE doctor = %s 
                AND appointment_date = CURDATE()
                AND status != 'Cancelled'
            """, doc["name"])[0][0]
            
            # Done = Completed appointments (all time)
            doc["completed_today"] = frappe.db.sql("""
                SELECT COUNT(*) FROM `tabAppointment`
                WHERE doctor = %s AND status = 'Completed'
            """, doc["name"])[0][0]
        
        return {"success": True, "data": doctors}
    except Exception as e:
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def check_slot_availability(doctor, date):
    """Check if a specific date has available slots for a doctor"""
    try:
        TOTAL_SLOTS = 20  # 10 morning + 10 afternoon
        
        booked = frappe.db.sql("""
            SELECT COUNT(*) as cnt
            FROM `tabAppointment`
            WHERE doctor = %s
            AND appointment_date = %s
            AND status != 'Cancelled'
        """, (doctor, date), as_dict=True)
        
        booked_count = booked[0].cnt if booked else 0
        available = TOTAL_SLOTS - booked_count
        
        if available < 0:
            available = 0
        
        # Get next 7 available dates if this one is full
        suggested_dates = []
        if available == 0:
            from frappe.utils import add_days, getdate, today
            check_date = getdate(date)
            for i in range(1, 15):
                next_date = add_days(check_date, i)
                next_date_str = str(next_date)
                
                next_booked = frappe.db.sql("""
                    SELECT COUNT(*) as cnt
                    FROM `tabAppointment`
                    WHERE doctor = %s
                    AND appointment_date = %s
                    AND status != 'Cancelled'
                """, (doctor, next_date_str), as_dict=True)
                
                next_count = next_booked[0].cnt if next_booked else 0
                next_available = TOTAL_SLOTS - next_count
                
                if next_available > 0:
                    suggested_dates.append({
                        "date": next_date_str,
                        "available": next_available,
                        "total": TOTAL_SLOTS,
                    })
                    if len(suggested_dates) >= 5:
                        break
        
        return {
            "success": True,
            "data": {
                "date": date,
                "booked": booked_count,
                "available": available,
                "total": TOTAL_SLOTS,
                "is_full": available == 0,
                "suggested_dates": suggested_dates,
            }
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def check_followup_fee_waiver(patient, doctor, visit_date):
    """
    Check if consultation fee should be waived (3-day follow-up rule).
    Returns: (should_waive: bool, previous_visit_date: str or None)
    """
    from frappe.utils import getdate, add_days
    
    visit = getdate(visit_date)
    three_days_ago = add_days(visit, -3)
    
    recent = frappe.db.sql("""
        SELECT e.encounter_date, b.name as bill_name
        FROM `tabEncounter` e
        INNER JOIN `tabBilling` b ON b.encounter = e.name
        WHERE e.patient = %s
        AND e.doctor = %s
        AND e.encounter_date >= %s
        AND e.encounter_date < %s
        AND e.status = 'Completed'
        AND b.consultation_fee > 0
        ORDER BY e.encounter_date DESC
        LIMIT 1
    """, (patient, doctor, three_days_ago, visit), as_dict=True)
    
    if recent:
        return True, str(recent[0].encounter_date)
    return False, None


@frappe.whitelist(allow_guest=True)
def check_followup_status(patient, doctor, visit_date):
    """API to check follow-up status from frontend"""
    try:
        is_followup, prev_date = check_followup_fee_waiver(patient, doctor, visit_date)
        
        standard_fee = float(
            frappe.db.get_value("Doctor", doctor, "consultation_fee") or 0
        )
        
        return {
            "success": True,
            "data": {
                "is_followup": is_followup,
                "previous_visit_date": prev_date,
                "standard_fee": standard_fee,
                "applicable_fee": 0 if is_followup else standard_fee,
                "fee_waived": is_followup,
                "message": f"Follow-up visit (within 3 days of {prev_date}). Consultation fee waived!" if is_followup else "Standard consultation fee applies."
            }
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

