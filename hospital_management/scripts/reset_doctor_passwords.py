import frappe
import re
from frappe.utils.password import update_password

SKIP_EMAILS = {"lemestarkid@gmail.com"}  # personal email — leave untouched
PASSWORD_SUFFIX = "@123"


def derive_first_name(doctor_name: str) -> str:
    """
    Derive a clean lowercase first-name token from doctor_name.
    Examples:
      'Dr. Rajesh Kumar' -> 'rajesh'
      'Dr.Arjun Reddy'   -> 'arjun'
      'Mariselvam'       -> 'mariselvam'
      'Ram Kumar'        -> 'ram'
      'Asanth'           -> 'asanth'
    """
    if not doctor_name:
        return "user"
    # Remove "Dr." / "Dr" prefix (with or without dot/space)
    cleaned = re.sub(r"^\s*Dr\.?\s*", "", doctor_name, flags=re.IGNORECASE)
    # Take first whitespace-separated token
    first = cleaned.strip().split()[0] if cleaned.strip() else "user"
    # Keep only letters
    first = re.sub(r"[^A-Za-z]", "", first).lower()
    return first or "user"


def run():
    print("\n" + "=" * 70)
    print("🔐 RESETTING DOCTOR PASSWORDS")
    print("=" * 70 + "\n")

    # Get all doctors with emails
    doctors = frappe.db.sql("""
        SELECT name AS doctor_id, doctor_name, email
        FROM `tabDoctor`
        WHERE email IS NOT NULL AND email != ''
        ORDER BY doctor_name
    """, as_dict=True)

    results = []
    skipped = []
    failed = []

    for d in doctors:
        email = d.email.strip()

        if email in SKIP_EMAILS:
            skipped.append((d.doctor_id, d.doctor_name, email, "SKIPPED (personal email)"))
            continue

        # Confirm Frappe User actually exists for this email
        if not frappe.db.exists("User", email):
            skipped.append((d.doctor_id, d.doctor_name, email, "SKIPPED (no User record)"))
            continue

        first_name = derive_first_name(d.doctor_name)
        new_password = f"{first_name}{PASSWORD_SUFFIX}"

        try:
            update_password(email, new_password)
            results.append((d.doctor_id, d.doctor_name, email, new_password))
        except Exception as e:
            failed.append((d.doctor_id, d.doctor_name, email, str(e)))

    frappe.db.commit()

    # ---------- Pretty print results ----------
    if results:
        print("✅ PASSWORDS RESET SUCCESSFULLY:\n")
        print(f"  {'Doctor ID':<22} {'Name':<22} {'Email':<32} {'Password':<22}")
        print(f"  {'-'*22} {'-'*22} {'-'*32} {'-'*22}")
        for r in results:
            print(f"  {r[0]:<22} {r[1]:<22} {r[2]:<32} {r[3]:<22}")

    if skipped:
        print("\n⏭️  SKIPPED:\n")
        for s in skipped:
            print(f"  {s[0]:<22} {s[1]:<22} {s[2]:<32} {s[3]}")

    if failed:
        print("\n❌ FAILED:\n")
        for f_ in failed:
            print(f"  {f_[0]:<22} {f_[1]:<22} {f_[2]:<32} {f_[3]}")

    # ---------- Save to file (machine + human readable) ----------
    out_path = "/home/rohit/doctor_credentials.txt"
    try:
        with open(out_path, "w") as f:
            f.write("HOSPITAL MANAGEMENT — DOCTOR LOGIN CREDENTIALS\n")
            f.write("=" * 70 + "\n\n")
            f.write("Pattern: <first_name_lowercase>@123\n")
            f.write(f"Generated: {frappe.utils.now()}\n\n")

            f.write("ACTIVE LOGINS:\n")
            f.write("-" * 70 + "\n")
            f.write(f"{'Doctor ID':<22} {'Name':<22} {'Email':<32} {'Password':<22}\n")
            for r in results:
                f.write(f"{r[0]:<22} {r[1]:<22} {r[2]:<32} {r[3]:<22}\n")

            if skipped:
                f.write("\nSKIPPED:\n")
                f.write("-" * 70 + "\n")
                for s in skipped:
                    f.write(f"{s[0]:<22} {s[1]:<22} {s[2]:<32} {s[3]}\n")

            if failed:
                f.write("\nFAILED:\n")
                f.write("-" * 70 + "\n")
                for f_ in failed:
                    f.write(f"{f_[0]:<22} {f_[1]:<22} {f_[2]:<32} {f_[3]}\n")

        print(f"\n💾 Credentials also saved to: {out_path}")
        print("   (chmod 600 recommended)")
    except Exception as e:
        print(f"\n⚠️  Could not write credentials file: {e}")

    print("\n" + "=" * 70)
    print(f"📊 SUMMARY: {len(results)} reset | {len(skipped)} skipped | {len(failed)} failed")
    print("=" * 70 + "\n")
