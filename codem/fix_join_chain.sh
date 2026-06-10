cat > ~/fix_join_chain.sh << 'BASHEOF'
#!/bin/bash
# ═══════════════════════════════════════════════════════════════
# COMPLETE FIX: Use Frappe venv Python + Fix Join Chain
# ═══════════════════════════════════════════════════════════════

set -e

echo "╔════════════════════════════════════════════════╗"
echo "║   🎯 FIX BILLING JOIN CHAIN                    ║"
echo "╚════════════════════════════════════════════════╝"

AI_FILE="/home/rohit/frappe-bench/apps/hospital_management/hospital_management/api/ai_assistant.py"
TS=$(date +%Y%m%d-%H%M%S)
cp "$AI_FILE" "$AI_FILE.PRE-JOINFIX-$TS"
echo "✅ Backup: $AI_FILE.PRE-JOINFIX-$TS"

# Use FRAPPE's python (which has pymysql) instead of system python
FRAPPE_PY=~/frappe-bench/env/bin/python3

echo ""
echo "📚 [1/2] Rebuilding rich schema with REAL data..."

$FRAPPE_PY << 'PYEOF'
import pymysql

conn = pymysql.connect(
    host='127.0.0.1', port=3306,
    user='_c771564eb43df39d',
    password='gCcU41eFd2Sya7MA',
    database='_c771564eb43df39d',
    cursorclass=pymysql.cursors.DictCursor
)

TABLES = {
    'patients':           'tabPatient',
    'doctors':            'tabDoctor',
    'departments':        'tabDepartment',
    'appointments':       'tabAppointment',
    'encounters':         'tabEncounter',
    'billings':           'tabBilling',
    'lab_tests':          'tabLab Test',
    'lab_test_master':    'tabLab Test Master',
    'medicine_master':    'tabMedicine Master',
    'prescriptions':      'tabPrescription',
    'prescription_items': 'tabPrescription Item',
    'payment_history':    'tabPayment History',
}

SKIP = {'docstatus', 'idx', '_user_tags', '_comments', '_assign', '_liked_by',
        'parent', 'parenttype', 'parentfield', 'lft', 'rgt', '_seen', '_app',
        'owner', 'modified_by'}

output = []
output.append("# HOSPITAL DATABASE SCHEMA (LIVE)")
output.append("=" * 70)

with conn.cursor() as cursor:
    for wren_name, tab_name in TABLES.items():
        try:
            cursor.execute(f"DESCRIBE `{tab_name}`")
            cols = cursor.fetchall()
            cursor.execute(f"SELECT COUNT(*) AS c FROM `{tab_name}`")
            count = cursor.fetchone()['c']
            
            output.append(f"\n## TABLE: {wren_name}  (real: {tab_name}, {count} rows)")
            
            for c in cols:
                name = c['Field']
                if name in SKIP: continue
                ctype = c['Type']
                
                marker = ""
                if name == 'name':
                    marker = " [PK-ID]"
                elif name in ('patient_name', 'doctor_name', 'department_name', 'medicine_name', 'test_name'):
                    marker = " [USE-THIS-NAME]"
                elif name in ('status', 'payment_status', 'gender'):
                    marker = " [ENUM]"
                elif any(k in name.lower() for k in ['amount', 'fee', 'charge', 'price', 'discount', 'paid']):
                    marker = " [MONEY]"
                elif name.endswith('_date') or name.endswith('_time') or name in ('creation', 'modified'):
                    marker = " [DATE-WRAP-WITH-DATE_FORMAT]"
                elif name in ('appointment', 'encounter', 'patient', 'doctor', 'department', 'medicine', 'lab_test_master'):
                    marker = " [FK]"
                
                output.append(f"    - {name}: {ctype}{marker}")
        except Exception as e:
            output.append(f"\n## {wren_name} ERROR: {e}")

conn.close()

# CRITICAL business rules from your diagnostic
output.extend([
    "",
    "=" * 70,
    "",
    "## CRITICAL DATA RELATIONSHIPS (FROM YOUR ACTUAL DB):",
    "",
    "### BILLING JOIN CHAIN (MOST IMPORTANT!):",
    "",
    "  WARNING: billings.appointment is ALWAYS NULL in this database!",
    "  DO NOT JOIN on billings.appointment - it will return 0 rows!",
    "",
    "  CORRECT chain: billings -> encounters -> appointments",
    "      FROM billings b",
    "      JOIN encounters e ON b.encounter = e.name",
    "      JOIN appointments a ON e.appointment = a.name",
    "      WHERE a.status = 'Completed'",
    "",
    "  WRONG (returns 0 rows!):",
    "      FROM billings b JOIN appointments a ON b.appointment = a.name",
    "",
    "### AVAILABLE FK IN billings (always populated):",
    "    - billings.encounter -> encounters.name  (USE THIS)",
    "    - billings.patient -> patients.name      (USE THIS)",
    "    - billings.appointment -> NULL           (NEVER USE)",
    "",
    "### BILLING CHARGE COLUMNS (all populated):",
    "    - consultation_fee (e.g., 800, 1000, 2000)",
    "    - lab_charges      (e.g., 0, 600)",
    "    - medicine_charges (e.g., 0, 27, 300, 950)",
    "    - other_charges    (mostly 0)",
    "    - discount         (mostly 0)",
    "    - total_amount     (e.g., 800, 1300, 2950)",
    "    - amount_paid",
    "    - pending_amount",
    "    - payment_status   ('Paid' | 'Unpaid' | 'Partially Paid' | 'Pending')",
    "",
    "### REVENUE QUERY TEMPLATES:",
    "",
    "  Q: Total revenue from completed appointments?",
    "  A: SELECT SUM(b.total_amount) AS revenue",
    "     FROM billings b",
    "     JOIN encounters e ON b.encounter = e.name",
    "     JOIN appointments a ON e.appointment = a.name",
    "     WHERE a.status = 'Completed'",
    "",
    "  Q: Revenue breakdown by service?",
    "  A: SELECT SUM(consultation_fee) AS consultation,",
    "            SUM(lab_charges) AS labs,",
    "            SUM(medicine_charges) AS medicines,",
    "            SUM(total_amount) AS grand_total",
    "     FROM billings",
    "",
    "  Q: Revenue per doctor?",
    "  A: SELECT d.doctor_name, SUM(b.total_amount) AS revenue",
    "     FROM billings b",
    "     JOIN encounters e ON b.encounter = e.name",
    "     JOIN doctors d ON e.doctor = d.name",
    "     GROUP BY d.name, d.doctor_name",
    "     ORDER BY revenue DESC",
    "",
    "  Q: Revenue per department?",
    "  A: SELECT dep.department_name, SUM(b.total_amount) AS revenue",
    "     FROM billings b",
    "     JOIN encounters e ON b.encounter = e.name",
    "     JOIN doctors d ON e.doctor = d.name",
    "     JOIN departments dep ON d.department = dep.name",
    "     GROUP BY dep.name, dep.department_name",
    "     ORDER BY revenue DESC",
    "",
    "### DATE FORMATTING (ALWAYS):",
    "",
    "    DATE_FORMAT(creation, '%Y-%m-%d %H:%i:%s') AS created_on",
    "    DATE_FORMAT(appointment_date, '%Y-%m-%d') AS appt_date",
    "    TIME_FORMAT(appointment_time, '%H:%i:%s') AS appt_time",
    "",
    "### STATUS VALUES:",
    "",
    "  appointments.status: 'Scheduled' | 'Completed' | 'Cancelled' | 'No Show'",
    "  billings.payment_status: 'Paid' | 'Unpaid' | 'Partially Paid' | 'Pending'",
    "  lab_tests.status: 'Ordered' | 'Sample Collected' | 'Completed' | 'Cancelled'",
    "  departments.status: 'Active' | 'Inactive'",
    "",
    "### DISPLAY NAMES (CRITICAL):",
    "",
    "  Always use display names, NOT 'name' (which is ID):",
    "    WRONG: SELECT name FROM doctors      -> 'DOC-2026-0010'",
    "    RIGHT: SELECT doctor_name FROM doctors -> 'Dr. Rajesh Kumar'",
    "",
    "  Same for: patient_name, department_name, medicine_name, test_name",
])

schema_path = '/home/rohit/frappe-bench/apps/hospital_management/.wren/rich_schema.txt'
with open(schema_path, 'w') as f:
    f.write('\n'.join(output))

print(f"  Schema written: {len(output)} lines")
print(f"  Path: {schema_path}")
PYEOF

echo ""
echo "🔧 [2/2] Updating prompt with JOIN rules..."

$FRAPPE_PY << 'PYEOF'
ai_file = "/home/rohit/frappe-bench/apps/hospital_management/hospital_management/api/ai_assistant.py"
with open(ai_file, 'r') as f:
    content = f.read()

old_marker = "═══ EXAMPLES ═══"

new_section = """═══ CRITICAL JOIN RULES (READ FIRST!) ═══

WARNING: billings.appointment is ALWAYS NULL — DO NOT JOIN ON IT!

For billing → appointment queries, ALWAYS go through encounters:

WRONG (returns 0 rows!):
   FROM billings b JOIN appointments a ON b.appointment = a.name

RIGHT (use encounter as bridge):
   FROM billings b
   JOIN encounters e ON b.encounter = e.name
   JOIN appointments a ON e.appointment = a.name
   WHERE a.status = 'Completed'

For billing → doctor:
   FROM billings b JOIN encounters e ON b.encounter = e.name JOIN doctors d ON e.doctor = d.name

For billing → department:
   FROM billings b JOIN encounters e ON b.encounter = e.name JOIN doctors d ON e.doctor = d.name JOIN departments dep ON d.department = dep.name

═══ EXAMPLES ═══"""

if old_marker in content and "billings.appointment is ALWAYS NULL" not in content:
    content = content.replace(old_marker, new_section)
    print("  Added JOIN rules to prompt")
else:
    print("  JOIN rules already present (or marker not found)")

with open(ai_file, 'w') as f:
    f.write(content)
PYEOF

# Verify syntax
echo ""
echo "🔍 Verifying syntax..."
if $FRAPPE_PY -m py_compile "$AI_FILE" 2>&1; then
    echo "  ✅ Python syntax OK"
else
    echo "  ❌ Syntax error! Restoring backup..."
    cp "$AI_FILE.PRE-JOINFIX-$TS" "$AI_FILE"
    exit 1
fi

echo ""
echo "╔════════════════════════════════════════════════╗"
echo "║   ✅ JOIN CHAIN FIX COMPLETE!                  ║"
echo "╚════════════════════════════════════════════════╝"
echo ""
echo "📌 NEXT STEPS:"
echo ""
echo "1. Check if bench is running:"
echo "   sudo ss -tlnp | grep ':8001' || echo 'BENCH IS DOWN!'"
echo ""
echo "2. If bench is DOWN, start it in NEW terminal:"
echo "   cd ~/frappe-bench && bench start"
echo ""
echo "3. Wait 15 seconds for full startup"
echo ""
echo "4. Then run cache clear + test (see commands below)"
BASHEOF

chmod +x ~/fix_join_chain.sh
echo "✅ Script saved at: ~/fix_join_chain.sh"
echo ""
echo "Now run: bash ~/fix_join_chain.sh"