from __future__ import annotations

import json
import subprocess
from pathlib import Path

import yaml
from wren.type_mapping import parse_type


ROOT = Path("/home/rohit/frappe-bench/apps/hospital_management")
BENCH = Path("/home/rohit/frappe-bench")
SITE_CONFIG = BENCH / "sites" / "hospital.local" / "site_config.json"
PROJECT_DIR = ROOT / ".wren" / "hospital-wren"
MODELS_DIR = PROJECT_DIR / "models"

TABLE_MAP = {
    "patients": "tabPatient",
    "departments": "tabDepartment",
    "doctors": "tabDoctor",
    "appointments": "tabAppointment",
    "encounters": "tabEncounter",
    "billings": "tabBilling",
    "payment_history": "tabPayment History",
    "prescriptions": "tabPrescription",
    "prescription_items": "tabPrescription Item",
    "lab_tests": "tabLab Test",
    "lab_test_master": "tabLab Test Master",
    "medicine_master": "tabMedicine Master",
}

DESCRIPTIONS = {
    "patients": "Registered patients and their core demographic and emergency-contact details.",
    "departments": "Hospital departments such as cardiology or orthopedics.",
    "doctors": "Doctors, their specialization, status, consultation fee, and department.",
    "appointments": "Scheduled patient appointments with doctors and departments.",
    "encounters": "Clinical encounters that link a patient visit to diagnosis, billing, and prescription outcomes.",
    "billings": "Billing records with charge breakdowns and payment balances.",
    "payment_history": "Child payment records captured against a billing document.",
    "prescriptions": "Prescription headers issued during encounters.",
    "prescription_items": "Line items within a prescription, including medicine and dosage details.",
    "lab_tests": "Ordered lab tests, charges, payment status, and results.",
    "lab_test_master": "Lab test catalog with standard charges and status.",
    "medicine_master": "Medicine catalog with pricing, stock, and manufacturer details.",
}

RELATIONSHIPS = [
    ("doctors_departments", ["doctors", "departments"], "MANY_TO_ONE", "doctors.department = departments.name"),
    ("appointments_patients", ["appointments", "patients"], "MANY_TO_ONE", "appointments.patient = patients.name"),
    ("appointments_doctors", ["appointments", "doctors"], "MANY_TO_ONE", "appointments.doctor = doctors.name"),
    ("appointments_departments", ["appointments", "departments"], "MANY_TO_ONE", "appointments.department = departments.name"),
    ("appointments_encounters", ["appointments", "encounters"], "ONE_TO_ONE", "appointments.encounter = encounters.name"),
    ("encounters_patients", ["encounters", "patients"], "MANY_TO_ONE", "encounters.patient = patients.name"),
    ("encounters_doctors", ["encounters", "doctors"], "MANY_TO_ONE", "encounters.doctor = doctors.name"),
    ("encounters_appointments", ["encounters", "appointments"], "MANY_TO_ONE", "encounters.appointment = appointments.name"),
    ("encounters_prescriptions", ["encounters", "prescriptions"], "ONE_TO_ONE", "encounters.prescription = prescriptions.name"),
    ("encounters_billings", ["encounters", "billings"], "ONE_TO_ONE", "encounters.billing = billings.name"),
    ("billings_patients", ["billings", "patients"], "MANY_TO_ONE", "billings.patient = patients.name"),
    ("billings_encounters", ["billings", "encounters"], "MANY_TO_ONE", "billings.encounter = encounters.name"),
    ("billings_appointments", ["billings", "appointments"], "MANY_TO_ONE", "billings.appointment = appointments.name"),
    ("payment_history_billings", ["payment_history", "billings"], "MANY_TO_ONE", "payment_history.parent = billings.name"),
    ("prescriptions_patients", ["prescriptions", "patients"], "MANY_TO_ONE", "prescriptions.patient = patients.name"),
    ("prescriptions_doctors", ["prescriptions", "doctors"], "MANY_TO_ONE", "prescriptions.doctor = doctors.name"),
    ("prescriptions_encounters", ["prescriptions", "encounters"], "MANY_TO_ONE", "prescriptions.encounter = encounters.name"),
    ("prescription_items_prescriptions", ["prescription_items", "prescriptions"], "MANY_TO_ONE", "prescription_items.parent = prescriptions.name"),
    ("prescription_items_medicines", ["prescription_items", "medicine_master"], "MANY_TO_ONE", "prescription_items.medicine = medicine_master.name"),
    ("lab_tests_patients", ["lab_tests", "patients"], "MANY_TO_ONE", "lab_tests.patient = patients.name"),
    ("lab_tests_doctors", ["lab_tests", "doctors"], "MANY_TO_ONE", "lab_tests.doctor = doctors.name"),
    ("lab_tests_encounters", ["lab_tests", "encounters"], "MANY_TO_ONE", "lab_tests.encounter = encounters.name"),
    ("lab_tests_catalog", ["lab_tests", "lab_test_master"], "MANY_TO_ONE", "lab_tests.test_name = lab_test_master.name"),
]


def load_site_config() -> dict:
    return json.loads(SITE_CONFIG.read_text())


def mysql_to_wren_type(raw_type: str) -> str:
    return parse_type(raw_type, "mysql")


def fetch_columns(site: dict, table_name: str) -> list[dict]:
    cmd = [
        "mysql",
        "-h",
        "127.0.0.1",
        "-P",
        "3306",
        "-u",
        site["db_name"],
        f"-p{site['db_password']}",
        "-D",
        site["db_name"],
        "-Nse",
        f"DESCRIBE `{table_name}`",
    ]
    result = subprocess.run(cmd, check=True, capture_output=True, text=True)
    rows = [line.split("\t") for line in result.stdout.splitlines() if line.strip()]
    columns = []
    for field, raw_type, nullable, key, default, _extra in rows:
        not_null = nullable == "NO"
        columns.append(
            {
                "name": field,
                "type": mysql_to_wren_type(raw_type),
                "is_calculated": False,
                "not_null": not_null,
                "is_primary_key": field == "name",
                "properties": {},
            }
        )
    return columns


def write_yaml(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=False))


def main() -> None:
    site = load_site_config()
    for model_name, table_name in TABLE_MAP.items():
        model = {
            "name": model_name,
            "table_reference": {
                "catalog": "",
                "schema": site["db_name"],
                "table": table_name,
            },
            "columns": fetch_columns(site, table_name),
            "primary_key": "name",
            "cached": False,
            "properties": {"description": DESCRIPTIONS[model_name]},
        }
        write_yaml(MODELS_DIR / model_name / "metadata.yml", model)

    relationships = {
        "relationships": [
            {
                "name": name,
                "models": models,
                "join_type": join_type,
                "condition": condition,
            }
            for name, models, join_type, condition in RELATIONSHIPS
        ]
    }
    write_yaml(PROJECT_DIR / "relationships.yml", relationships)


if __name__ == "__main__":
    main()
