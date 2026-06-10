# User Instructions

This project covers the custom Hospital Management doctypes on the `hospital.local` Frappe site.

- Prefer the business models in `models/` over raw `tab*` table names.
- Join patients, doctors, departments, appointments, encounters, billing, prescriptions, and lab tests through the defined relationships.
- `payment_history` and `prescription_items` are child tables and usually need to be aggregated by their parent records.
