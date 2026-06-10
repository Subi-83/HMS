"""
AI Assistant API — Natural Language → SQL → Results
═══════════════════════════════════════════════════════════════════
Architecture:
  • LLM:         Ollama gemma4:31b-cloud
  • Engine:      Pure Wren semantic layer
  • Cache L1:    Frappe Redis (Question→SQL, 30 days, encrypted)
  • Cache L2:    Frappe Redis (SQL→Results, smart TTL, encrypted)
  • Cache L3:    ChromaDB (Semantic search of past questions)
  • Security:    AES-256 encryption, PII masking, audit logs
  • Quality:     Proper date/time formatting, doctor_name not ID
"""

import re
import time
import json
import hashlib
import subprocess
import datetime as _dt
from pathlib import Path

import frappe
import requests

# ═══ CONFIGURATION ═════════════════════════════════════════════════
OLLAMA_URL        = "http://localhost:11434/api/generate"
OLLAMA_MODEL      = "gemma4:31b-cloud"
OLLAMA_TIMEOUT    = 120
WREN_TIMEOUT      = 45
DAILY_QUOTA       = 200
ADMIN_ROLES       = {"System Manager", "Hospital Admin", "Administrator"}
PROJECT_DIR       = "/home/rohit/frappe-bench/apps/hospital_management"
WREN_SCRIPT       = f"{PROJECT_DIR}/.wren/hospital-wren.sh"
VECTOR_DB_DIR     = f"{PROJECT_DIR}/.wren/vector_db"
ENCRYPTION_KEY_FILE = f"{PROJECT_DIR}/.wren/.encryption_key"
RICH_SCHEMA_FILE  = f"{PROJECT_DIR}/.wren/rich_schema.txt"

# Cache TTL configuration (seconds)
DEFAULT_RESULT_TTL = 300
STRUCTURAL_TTL     = 3600
REAL_TIME_TTL      = 30
AGGREGATE_TTL      = 600

# Globals
_SCHEMA_CACHE = None
_SCHEMA_LOADED_AT = 0
_SCHEMA_TTL = 3600
_RICH_SCHEMA = None
_CIPHER = None
_CHROMA_CLIENT = None
_COLLECTIONS = {}

# ═══ TAB PREFIX CLEANUP (legacy safety) ═══════════════════════════
TAB_PREFIX_CLEANUP = {
    r"`?tabDoctor`?":               "doctors",
    r"`?tabPatient`?":              "patients",
    r"`?tabAppointment`?":          "appointments",
    r"`?tabBilling`?":              "billings",
    r"`?tabDepartment`?":           "departments",
    r"`?tabEncounter`?":            "encounters",
    r"`?tabLab Test Master`?":      "lab_test_master",
    r"`?tabLab Test`?":             "lab_tests",
    r"`?tabMedicine Master`?":      "medicine_master",
    r"`?tabPrescription Item`?":    "prescription_items",
    r"`?tabPrescription`?":         "prescriptions",
    r"`?tabPayment History`?":      "payment_history",
}

# ═══ SCHEMA LOADERS ═══════════════════════════════════════════════
def _load_wren_schema(force=False):
    global _SCHEMA_CACHE, _SCHEMA_LOADED_AT
    now = time.time()
    if not force and _SCHEMA_CACHE and (now - _SCHEMA_LOADED_AT) < _SCHEMA_TTL:
        return _SCHEMA_CACHE
    try:
        result = subprocess.run(
            [WREN_SCRIPT, "context", "show"],
            capture_output=True, text=True, timeout=30, cwd=PROJECT_DIR
        )
        if result.returncode == 0:
            _SCHEMA_CACHE = result.stdout.strip()
            _SCHEMA_LOADED_AT = now
            return _SCHEMA_CACHE
    except Exception as e:
        frappe.log_error(f"Wren schema load failed: {e}", "AI Assistant")
    return _SCHEMA_CACHE or ""

def _load_rich_schema():
    global _RICH_SCHEMA
    if _RICH_SCHEMA is None:
        try:
            with open(RICH_SCHEMA_FILE) as f:
                _RICH_SCHEMA = f.read()
        except Exception:
            _RICH_SCHEMA = ""
    return _RICH_SCHEMA

# ═══ AUTH & QUOTA ══════════════════════════════════════════════════
def _is_admin(user):
    if not user or user == "Guest":
        return False
    return bool(ADMIN_ROLES & set(frappe.get_roles(user)))

def _quota_key(user):
    return f"ai_assistant_quota::{user}::{_dt.date.today().isoformat()}"

def _get_quota(user):
    try:
        return int(frappe.cache().get_value(_quota_key(user)) or 0)
    except (ValueError, TypeError):
        return 0

def _increment_quota(user):
    used = _get_quota(user) + 1
    frappe.cache().set_value(_quota_key(user), used, expires_in_sec=36 * 3600)
    return used

# ═══ SECURITY: ENCRYPTION ═════════════════════════════════════════
def _get_cipher():
    global _CIPHER
    if _CIPHER is None:
        try:
            from cryptography.fernet import Fernet
            with open(ENCRYPTION_KEY_FILE, 'rb') as f:
                _CIPHER = Fernet(f.read())
        except Exception:
            pass
    return _CIPHER

def _encrypt(text):
    if not text: return text
    cipher = _get_cipher()
    if cipher is None: return text
    try: return cipher.encrypt(str(text).encode()).decode()
    except: return text

def _decrypt(token):
    if not token: return token
    cipher = _get_cipher()
    if cipher is None: return token
    try: return cipher.decrypt(token.encode()).decode()
    except: return token

# ═══ SECURITY: PII MASKING ═════════════════════════════════════════
PII_PATTERNS = [
    (r'\b(P-\d{4,})\b', lambda m: f"P-***{m.group(1)[-3:]}"),
    (r'\b(\d{10})\b', lambda m: f"***-***-{m.group(1)[-4:]}"),
    (r'\b([a-zA-Z0-9_.+-]+)@([a-zA-Z0-9-.]+)\b', lambda m: f"***@{m.group(2)}"),
]

def _mask_pii(text):
    if not text: return text
    masked = str(text)
    for pattern, replacer in PII_PATTERNS:
        masked = re.sub(pattern, replacer, masked)
    return masked

# ═══ AUDIT LOG ═════════════════════════════════════════════════════
def _audit_log(action, user, details):
    try:
        frappe.log_error(
            message=f"User: {user} | Action: {action} | {_mask_pii(str(details))[:500]}",
            title=f"AI Audit: {action}"
        )
    except: pass

# ═══ CACHE: SMART KEYS & TTL ═══════════════════════════════════════
def _normalize_question(q):
    return re.sub(r'\s+', ' ', q.lower().strip()).rstrip('?.!,;')

def _question_cache_key(q):
    digest = hashlib.sha256(_mask_pii(_normalize_question(q)).encode()).hexdigest()[:16]
    return f"ai_q::{digest}"

def _sql_cache_key(sql):
    digest = hashlib.sha256(re.sub(r'\s+', ' ', sql.lower().strip()).encode()).hexdigest()[:16]
    return f"ai_sql::{digest}"

def _detect_cache_ttl(question, sql):
    q_lower = question.lower()
    sql_lower = sql.lower()
    if re.search(r'\bp-\d{4,}\b', q_lower) or 'patient_name' in sql_lower:
        return REAL_TIME_TTL
    if any(kw in q_lower for kw in ['today', 'now', 'current', 'pending', 'waiting', 'live']):
        return REAL_TIME_TTL
    if any(kw in q_lower for kw in ['list all', 'how many departments', 'all medicines', 'all departments']):
        return STRUCTURAL_TTL
    if any(kw in sql_lower for kw in ['count(', 'sum(', 'avg(', 'min(', 'max(']):
        return AGGREGATE_TTL
    return DEFAULT_RESULT_TTL

# ═══ CACHE OPERATIONS ══════════════════════════════════════════════
def _get_cached_sql(question):
    cached = frappe.cache().get_value(_question_cache_key(question))
    return _decrypt(cached) if cached else None

def _save_sql_cache(question, sql):
    frappe.cache().set_value(_question_cache_key(question), _encrypt(sql), expires_in_sec=86400 * 30)

def _get_cached_result(sql):
    cached = frappe.cache().get_value(_sql_cache_key(sql))
    if cached:
        try: return json.loads(_decrypt(cached))
        except: return None
    return None

def _save_result_cache(sql, result_dict, ttl):
    if ttl <= 0: return
    cacheable = {
        "columns": result_dict.get("columns", []),
        "rows": result_dict.get("rows", []),
        "row_count": result_dict.get("row_count", 0),
        "sql": result_dict.get("sql"),
        "engine": result_dict.get("engine"),
    }
    frappe.cache().set_value(_sql_cache_key(sql), _encrypt(json.dumps(cacheable)), expires_in_sec=ttl)

# ═══ VECTOR DB (ChromaDB) ══════════════════════════════════════════
def _get_chroma_client():
    global _CHROMA_CLIENT
    if _CHROMA_CLIENT is None:
        try:
            import chromadb
            from chromadb.config import Settings
            _CHROMA_CLIENT = chromadb.PersistentClient(
                path=VECTOR_DB_DIR,
                settings=Settings(anonymized_telemetry=False, allow_reset=False)
            )
        except Exception as e:
            frappe.log_error(f"ChromaDB init failed: {e}", "Vector DB")
    return _CHROMA_CLIENT

def _get_collection(name):
    if name not in _COLLECTIONS:
        client = _get_chroma_client()
        if client is None: return None
        _COLLECTIONS[name] = client.get_or_create_collection(
            name=name, metadata={"hnsw:space": "cosine"}
        )
    return _COLLECTIONS[name]

def _semantic_search_questions(question, n_results=3, threshold=0.7):
    collection = _get_collection("questions")
    if collection is None: return []
    try:
        results = collection.query(query_texts=[question], n_results=n_results)
        matches = []
        if results and results.get('documents'):
            for i, doc in enumerate(results['documents'][0]):
                distance = results['distances'][0][i] if results.get('distances') else 1.0
                if distance < (1.0 - threshold):
                    matches.append({
                        "question": doc,
                        "sql": results['metadatas'][0][i].get('sql', ''),
                        "similarity": round(1.0 - distance, 3)
                    })
        return matches
    except Exception as e:
        frappe.log_error(f"Semantic search failed: {e}", "Vector DB")
        return []

def _index_question(question, sql):
    collection = _get_collection("questions")
    if collection is None: return False
    try:
        collection.upsert(
            ids=[_question_cache_key(question)],
            documents=[_normalize_question(question)],
            metadatas=[{
                "sql": sql,
                "indexed_at": time.time(),
                "user_hash": hashlib.sha256(frappe.session.user.encode()).hexdigest()[:8]
            }]
        )
        return True
    except Exception as e:
        frappe.log_error(f"Index question failed: {e}", "Vector DB")
        return False

# ═══ SMART VALUE FORMATTER (THE FIX!) ══════════════════════════════
def _format_value(key, value):
    """Format MySQL values — handles datetime, timedelta, decimal, and Wren's raw millisecond timestamps"""
    if value is None: return None
    
    # Native datetime types (when Wren returns them properly)
    if isinstance(value, _dt.datetime):
        return value.strftime('%Y-%m-%d %H:%M:%S')
    if isinstance(value, _dt.date):
        return value.strftime('%Y-%m-%d')
    if isinstance(value, _dt.time):
        return value.strftime('%H:%M:%S')
    if isinstance(value, _dt.timedelta):
        total = int(value.total_seconds())
        h, rem = divmod(abs(total), 3600)
        m, s = divmod(rem, 60)
        return f"{'-' if total < 0 else ''}{h:02d}:{m:02d}:{s:02d}"
    
    # Decimal
    if hasattr(value, '__class__') and value.__class__.__name__ == 'Decimal':
        return float(value)
    
    # Bytes
    if isinstance(value, bytes):
        try: return value.decode('utf-8')
        except: return str(value)
    
    # ═══ WREN RETURNS DATES AS RAW MILLISECONDS (THE REAL ISSUE!) ═══
    key_lower = str(key).lower()
    is_date_col = any(kw in key_lower for kw in [
        'creation', 'modified', '_date', '_time', '_at', 
        'created_on', 'updated_on', 'birth', 'admission', 'discharge'
    ])
    is_time_only_col = key_lower.endswith('_time')
    
    if isinstance(value, (int, float)):
        # TIME-only column (microseconds since midnight, < 24 hours)
        if is_time_only_col and 0 <= value < 86_400_000_000:
            seconds = value / 1_000_000
            h = int(seconds // 3600)
            m = int((seconds % 3600) // 60)
            s = int(seconds % 60)
            return f"{h:02d}:{m:02d}:{s:02d}"
        
        # DATETIME column (Wren returns milliseconds since epoch)
        if is_date_col and value > 1_000_000_000:
            try:
                v = int(value)
                # Detect unit by magnitude
                if v > 1_000_000_000_000_000_000:  # nanoseconds (19+ digits)
                    dt = _dt.datetime.fromtimestamp(v / 1_000_000_000)
                elif v > 1_000_000_000_000_000:  # microseconds (16+ digits)
                    dt = _dt.datetime.fromtimestamp(v / 1_000_000)
                elif v > 100_000_000_000:  # milliseconds (12+ digits)  ← WREN'S FORMAT!
                    dt = _dt.datetime.fromtimestamp(v / 1000)
                else:  # seconds (10-11 digits)
                    dt = _dt.datetime.fromtimestamp(v)
                
                # Return based on column type
                if key_lower in ('appointment_date',) or '_date' in key_lower and 'time' not in key_lower:
                    return dt.strftime('%Y-%m-%d')
                return dt.strftime('%Y-%m-%d %H:%M:%S')
            except (ValueError, OSError, OverflowError):
                pass
    
    # JSON-native types pass through
    if isinstance(value, (int, float, bool, str)):
        return value
    
    return str(value)
    
    # JSON-native pass through (this is key — don't break ints/floats!)
    if isinstance(value, (int, float, bool, str)):
        return value
    
    return str(value)

def _serialize_rows(rows):
    return [{k: _format_value(k, v) for k, v in row.items()} for row in rows]

# ═══ OLLAMA CLIENT ═════════════════════════════════════════════════
def _ask_ollama(prompt):
    resp = requests.post(OLLAMA_URL, json={
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1, "num_predict": 512,
            "stop": ["```", "\nExplanation:", "\nNote:"],
        },
    }, timeout=OLLAMA_TIMEOUT)
    resp.raise_for_status()
    return (resp.json().get("response") or "").strip()

# ═══ SQL CLEANUP ═══════════════════════════════════════════════════
def _clean_sql(raw):
    text = raw
    text = re.sub(r"```sql", "", text, flags=re.IGNORECASE)
    text = re.sub(r"```", "", text)
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    text = re.sub(r"Thinking\.\.\..*?\.\.\.done thinking\.", "", text, flags=re.DOTALL | re.IGNORECASE)
    lines = text.splitlines()
    sql_lines, found = [], False
    for line in lines:
        if not found and re.match(r"^\s*(SELECT|WITH)\b", line, re.IGNORECASE):
            found = True
        if found:
            sql_lines.append(line)
    text = " ".join(sql_lines)
    text = re.sub(r"^SQL:\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", " ", text).strip()
    text = text.replace("= =", "=")
    text = re.sub(r"\bDESC\s+DESC\b", "DESC", text, flags=re.IGNORECASE)
    text = re.sub(r"\bASC\s+ASC\b", "ASC", text, flags=re.IGNORECASE)
    for pattern, replacement in TAB_PREFIX_CLEANUP.items():
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
    return text.rstrip(";").strip()

# ═══ SAFETY VALIDATION ═════════════════════════════════════════════
FORBIDDEN = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|TRUNCATE|ALTER|CREATE|REPLACE|GRANT|REVOKE)\b",
    re.IGNORECASE
)

def _validate(sql):
    if not sql: return False, "Empty SQL"
    if not re.match(r"^\s*(SELECT|WITH)\b", sql, re.IGNORECASE):
        return False, "Only SELECT/WITH queries allowed"
    if ";" in sql: return False, "Statement chaining not allowed"
    if FORBIDDEN.search(sql): return False, "Forbidden SQL keyword"
    return True, None

# ═══ WREN EXECUTOR ═════════════════════════════════════════════════
def _execute_sql(sql):
    """Execute SQL via Wren CLI (pure Wren mode)"""
    result = subprocess.run(
        [WREN_SCRIPT, "--sql", sql, "-o", "json", "-q"],
        capture_output=True, text=True, timeout=WREN_TIMEOUT, cwd=PROJECT_DIR
    )
    stdout = result.stdout.strip()
    stderr = result.stderr.strip()
    if result.returncode != 0 or stdout.lower().startswith("error"):
        raise Exception(f"Wren execution failed: {stderr or stdout or 'Unknown error'}")
    if not stdout:
        return [], [], "wren"
    
    # Parse output (array, object, or NDJSON)
    rows = []
    try:
        data = json.loads(stdout)
        if isinstance(data, list): rows = data
        elif isinstance(data, dict): rows = [data]
    except json.JSONDecodeError:
        for line in stdout.splitlines():
            line = line.strip()
            if line and not line.startswith('#'):
                try: rows.append(json.loads(line))
                except: pass
    
    columns = list(rows[0].keys()) if rows else []
    serialized = _serialize_rows(rows)
    return columns, serialized, "wren"

# ═══ PROMPT BUILDERS ═══════════════════════════════════════════════
def _build_prompt(question, schema):
    return f"""You are an expert MySQL analyst for a Frappe hospital management system using the Wren semantic layer.

{schema}

═══ CRITICAL FIELD MAPPING ═══

⚠️ The `name` column is the PRIMARY KEY ID (like "DOC-2026-0010"), NOT a person's name!
⚠️ ALWAYS use the DISPLAY name column instead:

  Table              | ID Column | DISPLAY NAME Column (USE THIS!)
  -------------------|-----------|--------------------------------
  doctors            | name      | doctor_name        ⭐
  patients           | name      | patient_name       ⭐
  departments        | name      | department_name    ⭐
  medicine_master    | name      | medicine_name      ⭐
  lab_test_master    | name      | test_name          ⭐

WRONG: SELECT d.name FROM doctors d        → "DOC-2026-0010"
RIGHT: SELECT d.doctor_name FROM doctors d → "Dr. Rajesh Kumar"

For JOINs: use `.name` for the LINK, but SELECT the display name:
SELECT d.doctor_name, COUNT(e.name) AS encounters
FROM doctors d JOIN encounters e ON e.doctor = d.name
GROUP BY d.name, d.doctor_name

═══ STRICT RULES ═══

1. Use lowercase Wren names: patients, doctors, appointments, billings,
   departments, encounters, lab_tests, lab_test_master, medicine_master,
   prescriptions, prescription_items, payment_history
2. DO NOT prefix tables with 'tab'
3. DO NOT use backticks around table names
4. ALWAYS prefer display names (doctor_name, patient_name, department_name) over ID column (name)
5. SKIP system fields unless explicitly asked: docstatus, idx, _user_tags, owner
6. Output SINGLE LINE — no semicolon, no markdown, no explanation
7. JOIN syntax: appointments.patient = patients.name
8. For "top N": ORDER BY ... DESC LIMIT N

═══ DATE/TIME FORMATTING (CRITICAL!) ═══

⚠️ ALWAYS wrap date columns with DATE_FORMAT to make them readable:
   - DATETIME columns (creation, modified): 
     DATE_FORMAT(col, '%Y-%m-%d %H:%i:%s') AS readable_col
   - DATE columns (appointment_date, date_of_birth):
     DATE_FORMAT(col, '%Y-%m-%d') AS readable_col
   - TIME columns (appointment_time):
     TIME_FORMAT(col, '%H:%i:%s') AS readable_col

WRONG: SELECT creation FROM doctors
RIGHT: SELECT DATE_FORMAT(creation, '%Y-%m-%d %H:%i:%s') AS created_on FROM doctors

═══ ACTUAL DATA VALUES (USE THESE!) ═══

⚠️ payment_status in billings table: ONLY 'Paid' exists currently
   (No 'Unpaid' or 'Pending' records yet — be careful with WHERE clauses)
⚠️ status in appointments: 'Scheduled', 'Completed', 'Cancelled', 'No Show'
⚠️ status in lab_tests: 'Ordered', 'Sample Collected', 'Completed', 'Cancelled'
⚠️ status in departments: 'Active', 'Inactive'

═══ EXAMPLES ═══

Q: Which doctor has the most encounters?
SQL: SELECT d.doctor_name, COUNT(e.name) AS encounter_count FROM doctors d JOIN encounters e ON e.doctor = d.name GROUP BY d.name, d.doctor_name ORDER BY encounter_count DESC LIMIT 1

Q: Show recent appointments with patient name
SQL: SELECT p.patient_name, a.appointment_date, a.appointment_time, a.status FROM appointments a JOIN patients p ON a.patient = p.name ORDER BY a.appointment_date DESC LIMIT 20

Q: Top 5 most prescribed medicines
SQL: SELECT m.medicine_name, COUNT(pi.name) AS times_prescribed FROM prescription_items pi JOIN medicine_master m ON pi.medicine = m.name GROUP BY m.name, m.medicine_name ORDER BY times_prescribed DESC LIMIT 5

═══ USER QUESTION ═══
{question}

Output ONLY the MySQL SELECT (single line, no semicolon, no markdown):
SQL:"""

def _build_fix_prompt(question, failed_sql, error, schema):
    return f"""The previous SQL failed. Fix it.

QUESTION: {question}
FAILED SQL: {failed_sql}
ERROR: {error}

SCHEMA:
{schema}

CRITICAL: Use doctor_name (not name) for doctors, patient_name for patients, etc.

Output ONLY the corrected single-line MySQL SELECT, no semicolon, no markdown.
SQL:"""

# ═══ MAIN ENDPOINTS ═══════════════════════════════════════════════════

@frappe.whitelist()
def ask(question=None):
    """Main AI Assistant endpoint with full caching + quality"""
    started = time.time()
    user = frappe.session.user

    if not _is_admin(user):
        return {"success": False, "error": "Access denied. AI Assistant is admin-only."}

    question = (question or "").strip()
    if not question:
        return {"success": False, "error": "Question is required."}
    if len(question) > 1000:
        return {"success": False, "error": "Question too long."}

    _audit_log("ASK", user, _mask_pii(question)[:200])

    # Try rich schema first, fallback to Wren context
    schema = _load_rich_schema() or _load_wren_schema()
    if not schema:
        return {"success": False, "error": "Schema unavailable."}

    used = _get_quota(user)
    if used >= DAILY_QUOTA:
        return {"success": False, "error": f"Daily quota of {DAILY_QUOTA} reached.",
                "quota_used": used, "quota_limit": DAILY_QUOTA}

    cache_hits = []
    sql = None
    llm_ms = 0

    # Layer 1: Exact SQL cache
    sql = _get_cached_sql(question)
    if sql: cache_hits.append("sql_exact")
    
    # Layer 2: Semantic search
    semantic_matches = []
    if not sql:
        semantic_matches = _semantic_search_questions(question, n_results=3, threshold=0.88)
        if semantic_matches and semantic_matches[0]['similarity'] >= 0.95:
            sql = semantic_matches[0]['sql']
            cache_hits.append(f"semantic_{semantic_matches[0]['similarity']}")

    # Layer 3: LLM generation
    if not sql:
        try:
            t0 = time.time()
            raw = _ask_ollama(_build_prompt(question, schema))
            llm_ms = int((time.time() - t0) * 1000)
        except requests.Timeout:
            return {"success": False, "error": f"Ollama timed out after {OLLAMA_TIMEOUT}s."}
        except requests.ConnectionError:
            return {"success": False, "error": "Cannot reach Ollama."}
        except Exception as e:
            frappe.log_error(frappe.get_traceback(), "AI Assistant Ollama Error")
            return {"success": False, "error": f"LLM error: {e}"}

        sql = _clean_sql(raw)

    # Safety check
    ok, err = _validate(sql)
    if not ok:
        return {"success": False, "error": f"Safety check failed: {err}", "sql": sql}

    # Result cache check
    ttl = _detect_cache_ttl(question, sql)
    cached_result = _get_cached_result(sql) if ttl > 0 else None
    
    if cached_result:
        cache_hits.append("result")
        _increment_quota(user)
        return {
            **cached_result,
            "success": True,
            "question": question,
            "cache_hits": cache_hits,
            "from_cache": True,
            "model": OLLAMA_MODEL,
            "engine": "wren",
            "timing_ms": {"llm": llm_ms, "sql_exec": 0, "total": int((time.time() - started) * 1000)},
            "quota_used": used + 1,
            "quota_limit": DAILY_QUOTA,
        }

    # Execute via Wren with auto-retry
    exec_ms = 0
    engine = "wren"
    for attempt in range(2):
        try:
            t0 = time.time()
            columns, rows, engine = _execute_sql(sql)
            exec_ms = int((time.time() - t0) * 1000)
            break
        except Exception as e:
            if attempt == 0:
                try:
                    raw = _ask_ollama(_build_fix_prompt(question, sql, str(e), schema))
                    sql = _clean_sql(raw)
                    ok, err = _validate(sql)
                    if not ok:
                        return {"success": False, "error": f"Fixed SQL failed: {err}", "sql": sql}
                except Exception as fix_err:
                    return {"success": False, "error": f"Fix failed: {fix_err}", "sql": sql}
            else:
                frappe.log_error(frappe.get_traceback(), "AI Assistant Wren Error")
                return {"success": False, "error": f"Execution failed: {e}", "sql": sql}

    _increment_quota(user)

    result = {
        "success": True,
        "question": question,
        "sql": sql,
        "columns": columns,
        "rows": rows,
        "row_count": len(rows),
        "model": OLLAMA_MODEL,
        "engine": engine,
        "cache_hits": cache_hits,
        "from_cache": False,
        "semantic_matches": len(semantic_matches),
        "timing_ms": {"llm": llm_ms, "sql_exec": exec_ms, "total": int((time.time() - started) * 1000)},
        "quota_used": used + 1,
        "quota_limit": DAILY_QUOTA,
    }

    if "sql_exact" not in cache_hits:
        _save_sql_cache(question, sql)
    _save_result_cache(sql, result, ttl)
    _index_question(question, sql)
    
    return result

# Aliases for backward compatibility
@frappe.whitelist()
def ask_v2(question=None): return ask(question)

@frappe.whitelist()
def ask_v3(question=None): return ask(question)

@frappe.whitelist()
def ask_v4(question=None): return ask(question)

# ═══ MANAGEMENT ENDPOINTS ══════════════════════════════════════════

@frappe.whitelist()
def health():
    if not _is_admin(frappe.session.user):
        return {"success": False, "error": "Admin only."}
    status = {"success": True, "engine": "wren", "model": OLLAMA_MODEL, "version": "clean_v1"}
    try:
        r = requests.get("http://localhost:11434/api/tags", timeout=5)
        models = [m.get("name") for m in r.json().get("models", [])]
        status["ollama_reachable"] = True
        status["model_available"] = OLLAMA_MODEL in models
    except Exception as e:
        status["ollama_reachable"] = False
        status["ollama_error"] = str(e)
    try:
        r = subprocess.run([WREN_SCRIPT, "context", "show"],
                          capture_output=True, text=True, timeout=10, cwd=PROJECT_DIR)
        status["wren_reachable"] = r.returncode == 0
    except Exception as e:
        status["wren_reachable"] = False
        status["wren_error"] = str(e)
    schema = _load_wren_schema()
    status["schema_loaded"] = bool(schema)
    status["rich_schema_loaded"] = bool(_load_rich_schema())
    status["encryption_enabled"] = _get_cipher() is not None
    return status

@frappe.whitelist()
def cache_stats():
    if not _is_admin(frappe.session.user):
        return {"success": False, "error": "Admin only."}
    sql_keys = frappe.cache().get_keys("ai_q::*") or []
    result_keys = frappe.cache().get_keys("ai_sql::*") or []
    vector_count = 0
    try:
        collection = _get_collection("questions")
        if collection: vector_count = collection.count()
    except: pass
    return {
        "success": True,
        "sql_cache_count": len(sql_keys),
        "result_cache_count": len(result_keys),
        "vector_db_count": vector_count,
        "encryption_enabled": _get_cipher() is not None,
        "vector_db_path": VECTOR_DB_DIR,
    }

@frappe.whitelist()
def cache_clear(scope="all"):
    if not _is_admin(frappe.session.user):
        return {"success": False, "error": "Admin only."}
    cleared = {"sql": 0, "result": 0, "vector": 0}
    if scope in ("sql", "all"):
        for key in frappe.cache().get_keys("ai_q::*") or []:
            frappe.cache().delete_value(key)
            cleared["sql"] += 1
    if scope in ("result", "all"):
        for key in frappe.cache().get_keys("ai_sql::*") or []:
            frappe.cache().delete_value(key)
            cleared["result"] += 1
    if scope in ("vector", "all"):
        try:
            client = _get_chroma_client()
            if client:
                client.delete_collection("questions")
                _COLLECTIONS.clear()
                cleared["vector"] = 1
        except: pass
    _audit_log("CACHE_CLEAR", frappe.session.user, f"Scope: {scope}")
    return {"success": True, "cleared": cleared}

@frappe.whitelist()
def semantic_search(query=None, limit=5):
    if not _is_admin(frappe.session.user):
        return {"success": False, "error": "Admin only."}
    if not query:
        return {"success": False, "error": "Query required"}
    matches = _semantic_search_questions(query, n_results=int(limit), threshold=0.5)
    return {"success": True, "query": query, "matches": matches, "count": len(matches)}

@frappe.whitelist()
def refresh_schema():
    if not _is_admin(frappe.session.user):
        return {"success": False, "error": "Admin only."}
    global _RICH_SCHEMA
    _RICH_SCHEMA = None
    schema = _load_wren_schema(force=True)
    return {
        "success": bool(schema),
        "schema_chars": len(schema),
        "rich_schema_loaded": bool(_load_rich_schema()),
    }


# ═══════════════════════════════════════════════════════════════════
# 🎯 PRODUCTION-GRADE FORMATTING & UNDERSTANDING
# ═══════════════════════════════════════════════════════════════════

# ─── HOSPITAL DOMAIN VOCABULARY (Synonyms & Keywords) ────────────
DOMAIN_SYNONYMS = {
    # People
    'doctor': ['physician', 'dr', 'doc', 'specialist', 'consultant', 'medic', 'practitioner'],
    'patient': ['patients', 'people', 'visitor', 'client', 'admittee', 'admitee'],
    'staff': ['employee', 'worker', 'personnel', 'team'],
    
    # Visits
    'appointment': ['appointments', 'appoinment', 'visit', 'booking', 'consultation', 'schedule', 'slot'],
    'encounter': ['encounters', 'consultation', 'visit', 'session', 'meeting', 'examination'],
    
    # Financial
    'bill': ['bills', 'billing', 'billings', 'invoice', 'invoices', 'charge', 'charges', 'fee', 'fees'],
    'revenue': ['income', 'earnings', 'sales', 'collection', 'turnover', 'profit'],
    'payment': ['payments', 'pay', 'paid', 'collected', 'transaction'],
    'pending': ['unpaid', 'outstanding', 'due', 'owing', 'balance', 'pendng'],
    
    # Medical
    'medicine': ['medicines', 'medication', 'drug', 'drugs', 'pharma', 'pharmacy', 'tablet', 'tablets'],
    'prescription': ['prescriptions', 'rx', 'script', 'medication order'],
    'lab_test': ['lab', 'labs', 'test', 'tests', 'investigation', 'diagnostic', 'pathology', 'scan'],
    
    # Departments  
    'department': ['departments', 'dept', 'specialty', 'unit', 'ward', 'wing'],
    
    # Time references
    'today': ['todays', 'current day', 'now', 'this day'],
    'yesterday': ['previous day', 'last day'],
    'this week': ['current week', 'this week', 'past 7 days'],
    'this month': ['current month', 'this month', 'past 30 days'],
    'last month': ['previous month', 'past month'],
    'this year': ['current year', '2026'],
}

# ─── INDIAN NUMERIC FORMATTING ────────────────────────────────────
def _format_indian_currency(value, with_symbol=True, decimals=2):
    """Format number as Indian currency: ₹1,23,456.78"""
    if value is None: return None
    try:
        num = float(value)
    except (TypeError, ValueError):
        return value
    
    # Round to specified decimals
    formatted = f"{num:.{decimals}f}"
    
    # Split integer and decimal parts
    if '.' in formatted:
        integer_part, decimal_part = formatted.split('.')
    else:
        integer_part, decimal_part = formatted, ''
    
    # Handle negative
    negative = integer_part.startswith('-')
    if negative:
        integer_part = integer_part[1:]
    
    # Indian comma format: last 3 digits, then every 2 digits
    if len(integer_part) > 3:
        last_three = integer_part[-3:]
        rest = integer_part[:-3]
        # Add commas every 2 digits from right
        formatted_rest = ''
        for i, char in enumerate(reversed(rest)):
            if i > 0 and i % 2 == 0:
                formatted_rest = ',' + formatted_rest
            formatted_rest = char + formatted_rest
        result = f"{formatted_rest},{last_three}"
    else:
        result = integer_part
    
    if decimal_part:
        result = f"{result}.{decimal_part}"
    
    if negative:
        result = f"-{result}"
    
    if with_symbol:
        return f"₹{result}"
    return result


def _format_indian_number(value, decimals=0):
    """Format plain number with Indian commas (no ₹ symbol)"""
    return _format_indian_currency(value, with_symbol=False, decimals=decimals)


def _format_friendly_date(value):
    """Format date as '9 June 2026' or '9 Jun 2026 2:30 PM'"""
    if value is None: return None
    
    import datetime as dt
    
    # Already datetime
    if isinstance(value, dt.datetime):
        return value.strftime('%d %b %Y, %I:%M %p').lstrip('0')
    if isinstance(value, dt.date):
        return value.strftime('%d %b %Y').lstrip('0')
    if isinstance(value, dt.time):
        return value.strftime('%I:%M %p').lstrip('0')
    if isinstance(value, dt.timedelta):
        total = int(value.total_seconds())
        h, rem = divmod(abs(total), 3600)
        m = rem // 60
        if h > 0:
            return f"{h}:{m:02d} {'AM' if h < 12 else 'PM'}"
        return f"{m} mins"
    
    # Try to parse string as date
    if isinstance(value, str):
        for fmt in ['%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M', '%Y-%m-%d', '%H:%M:%S']:
            try:
                if ':' in value and '-' not in value:  # Time only
                    parsed = dt.datetime.strptime(value, '%H:%M:%S')
                    return parsed.strftime('%I:%M %p').lstrip('0')
                parsed = dt.datetime.strptime(value, fmt)
                if fmt == '%Y-%m-%d':
                    return parsed.strftime('%d %b %Y').lstrip('0')
                return parsed.strftime('%d %b %Y, %I:%M %p').lstrip('0')
            except ValueError:
                continue
    
    # Integer timestamps from Wren (milliseconds)
    if isinstance(value, (int, float)) and value > 1_000_000_000:
        try:
            v = int(value)
            if v > 1_000_000_000_000_000:  # microseconds
                d = dt.datetime.fromtimestamp(v / 1_000_000)
            elif v > 100_000_000_000:  # milliseconds
                d = dt.datetime.fromtimestamp(v / 1000)
            else:  # seconds
                d = dt.datetime.fromtimestamp(v)
            return d.strftime('%d %b %Y, %I:%M %p').lstrip('0')
        except: pass
    
    return str(value)


# ─── COLUMN-AWARE FORMATTER ──────────────────────────────────────
MONEY_KEYWORDS = ['amount', 'fee', 'fees', 'charge', 'charges', 'price', 'cost',
                  'revenue', 'income', 'paid', 'pending', 'discount', 'total',
                  'subtotal', 'tax', 'balance', 'collected', 'outstanding']

DATE_KEYWORDS = ['date', '_date', 'created_on', 'updated_on', 'creation', 'modified',
                 'birth', 'admission', 'discharge']

TIME_KEYWORDS = ['_time', 'duration']

COUNT_KEYWORDS = ['count', 'total', 'number', 'qty', 'quantity', 'stock']

def _smart_format(key, value):
    """Production formatter — handles money/strings/dates/counts properly"""
    if value is None:
        return None
    
    import datetime as dt
    
    key_lower = str(key).lower()
    
    # Native datetime types
    if isinstance(value, (dt.datetime, dt.date, dt.time, dt.timedelta)):
        return _format_friendly_date(value)
    
    # Decimal type
    if hasattr(value, '__class__') and value.__class__.__name__ == 'Decimal':
        try:
            value = float(value)
        except:
            pass
    
    # Bytes
    if isinstance(value, bytes):
        try:
            return value.decode('utf-8')
        except:
            return str(value)
    
    # Try to parse strings as numbers (Wren returns money as strings!)
    parsed_num = None
    if isinstance(value, str):
        try:
            cleaned = value.strip().replace(',', '')
            if cleaned and cleaned not in ('-', 'NULL', 'None'):
                parsed_num = float(cleaned)
        except (ValueError, TypeError):
            pass
    elif isinstance(value, (int, float)) and not isinstance(value, bool):
        parsed_num = float(value)
    
    # Strict count detection
    count_keywords = ['_count', 'count_', 'total_count', 'number_of', 'num_',
                      'qty', 'quantity', 'stock_quantity', 'reorder']
    is_strict_count = (
        any(kw in key_lower for kw in count_keywords) or
        key_lower in ('count', 'cnt', 'n')
    )
    
    if is_strict_count and parsed_num is not None:
        if parsed_num == int(parsed_num):
            return _format_indian_number(int(parsed_num), decimals=0)
        return parsed_num
    
    # Money columns
    money_keywords = ['amount', 'fee', 'fees', 'charge', 'charges', 'price', 'cost',
                      'revenue', 'income', 'sales', 'earnings', 'collection',
                      'paid', 'pending', 'discount', 'subtotal', 'balance',
                      'outstanding', 'consultation', 'lab_charges',
                      'medicine_charges', 'other_charges', 'grand_total']
    
    is_money = False
    if not is_strict_count and parsed_num is not None:
        for kw in money_keywords:
            if kw in key_lower:
                is_money = True
                break
        if key_lower == 'total' or key_lower.endswith('_amount') or key_lower.endswith('_revenue') or key_lower.endswith('_earnings'):
            is_money = True
    
    if is_money and parsed_num is not None:
        return _format_indian_currency(parsed_num, with_symbol=True, decimals=2)
    
    # Date columns with raw timestamps
    date_keywords = ['creation', 'modified', '_date', '_time', '_at',
                     'created_on', 'updated_on', 'birth', 'admission', 'discharge']
    is_date = any(kw in key_lower for kw in date_keywords)
    
    if is_date and parsed_num is not None and parsed_num > 1_000_000_000:
        return _format_friendly_date(int(parsed_num))
    
    # Plain numbers
    if parsed_num is not None and isinstance(value, (int, float)) and not isinstance(value, bool):
        if parsed_num == int(parsed_num):
            return int(parsed_num)
        return round(parsed_num, 2)
    
    return value



def _serialize_rows(rows):
    """Smart serialization with money, date, time, and count formatting"""
    return [{k: _smart_format(k, v) for k, v in row.items()} for row in rows]


# ─── QUESTION PREPROCESSOR (Handles synonyms, misspellings) ────
def _preprocess_question(question):
    """Clean up and normalize user question for better AI understanding"""
    if not question: return question
    
    q = question.strip()
    
    # Common typo corrections
    typos = {
        r'\bappoinment\b': 'appointment',
        r'\bappointmet\b': 'appointment',
        r'\bappointmnt\b': 'appointment',
        r'\bdoctos\b': 'doctors',
        r'\bpatiens\b': 'patients',
        r'\bbillng\b': 'billing',
        r'\bmedcine\b': 'medicine',
        r'\bpendng\b': 'pending',
        r'\bunpaied\b': 'unpaid',
        r'\bproftability\b': 'profitability',
        r'\brevenu\b': 'revenue',
        r'\bcollectin\b': 'collection',
        r'\bdepartmnt\b': 'department',
    }
    for pattern, replacement in typos.items():
        q = re.sub(pattern, replacement, q, flags=re.IGNORECASE)
    
    # Expand abbreviations
    abbrevs = {
        r'\bdr\.?\s+': 'Dr. ',
        r'\bpt\.?\s+': 'patient ',
        r'\bappt\.?\b': 'appointment',
        r'\brx\b': 'prescription',
        r'\bdept\.?\b': 'department',
        r'\bopd\b': 'outpatient department',
        r'\bipd\b': 'inpatient department',
    }
    for pattern, replacement in abbrevs.items():
        q = re.sub(pattern, replacement, q, flags=re.IGNORECASE)
    
    return q


# ─── NATURAL LANGUAGE ANSWER GENERATOR ───────────────────────────
def _generate_answer(question, sql, rows, columns):
    """Generate human-friendly answer (production grade)"""
    if not rows:
        return "No data found matching your query."
    
    n = len(rows)
    q_lower = question.lower()
    
    entity_map = {
        'patient': 'patients', 'patients': 'patients',
        'doctor': 'doctors', 'doctors': 'doctors', 'physician': 'doctors',
        'appointment': 'appointments', 'appointments': 'appointments',
        'bill': 'bills', 'bills': 'bills', 'billing': 'bills',
        'medicine': 'medicines', 'medicines': 'medicines',
        'department': 'departments', 'departments': 'departments',
        'encounter': 'encounters', 'encounters': 'encounters',
        'prescription': 'prescriptions', 'prescriptions': 'prescriptions',
        'lab test': 'lab tests', 'lab tests': 'lab tests',
    }
    entity = ''
    for word, label in entity_map.items():
        if word in q_lower:
            entity = label
            break
    
    # Single value result
    if n == 1 and len(columns) == 1:
        col = columns[0]
        val = rows[0][col]
        col_lower = col.lower()
        formatted = val if val is not None else 'N/A'
        
        is_count_question = (
            'how many' in q_lower or 'count' in q_lower or
            'number of' in q_lower or 'total number' in q_lower
        )
        is_count_column = (
            'count' in col_lower or col_lower in ('total', 'cnt', 'n') or
            col_lower.endswith('_count')
        )
        
        is_money_question = any(kw in q_lower for kw in
            ['revenue', 'income', 'sales', 'earnings', 'how much',
             'collection', 'paid', 'outstanding', 'amount', 'money',
             'rupees', 'rs', 'inr'])
        is_money_column = any(kw in col_lower for kw in
            ['amount', 'revenue', 'income', 'sales',
             'paid', 'pending', 'cost', 'fee', 'charge', 'earnings'])
        
        # COUNT takes priority
        if is_count_question and is_count_column:
            if entity:
                return f"There are **{formatted}** {entity}."
            return f"Total count: **{formatted}**."
        
        if is_count_question:
            return f"Count: **{formatted}**."
        
        if is_money_question or is_money_column:
            label = 'Total'
            if 'paid' in col_lower or 'collected' in q_lower:
                label = 'Collected'
            elif 'pending' in col_lower or 'outstanding' in q_lower:
                label = 'Outstanding'
            elif 'average' in q_lower or 'avg' in col_lower:
                label = 'Average'
            return f"{label}: **{formatted}**"
        
        label = col.replace('_', ' ').title()
        return f"{label}: **{formatted}**"
    
    # Single row, multiple columns
    if n == 1 and len(columns) > 1:
        parts = []
        for col in columns:
            val = rows[0][col]
            display = val if val is not None else 'N/A'
            label = col.replace('_', ' ').title()
            parts.append(f"**{label}**: {display}")
        return "Summary:" + chr(10) + "• " + (chr(10) + "• ").join(parts)
    
    # Multiple rows
    if n <= 5:
        if entity:
            return f"Found **{n}** {entity}:"
        return f"Found **{n}** records:"
    elif n <= 50:
        if entity:
            return f"Showing all **{n}** {entity}."
        return f"Found **{n}** records."
    else:
        return f"Found **{_format_indian_number(n)}** records (showing first 100)."



def _build_production_prompt(question, schema):
    """Production-grade prompt with hospital domain knowledge"""
    return f"""You are a senior healthcare data analyst for an Indian hospital management system.
Your job is to convert user questions into MySQL SELECT queries that work with our Wren semantic layer.

{schema}

═══ 🚨 CRITICAL DATA RELATIONSHIPS ═══

billings.appointment is ALWAYS NULL — DO NOT JOIN ON IT!

For billing → appointment queries, ALWAYS go through encounters:
    FROM billings b
    JOIN encounters e ON b.encounter = e.name
    JOIN appointments a ON e.appointment = a.name

For billing → doctor:
    JOIN encounters e ON b.encounter = e.name
    JOIN doctors d ON e.doctor = d.name

For billing → department:
    JOIN encounters e ON b.encounter = e.name
    JOIN doctors d ON e.doctor = d.name
    JOIN departments dep ON d.department = dep.name

═══ 💰 MONEY FORMATTING (CRITICAL!) ═══

Always use ROUND() for monetary values:
    ROUND(SUM(total_amount), 2) AS total_revenue
    ROUND(AVG(consultation_fee), 2) AS avg_consultation

NOT: SUM(total_amount)  (returns 130.000000000)
USE: ROUND(SUM(total_amount), 2)  (returns 130.00)

═══ 📅 DATE/TIME FORMATTING ═══

Always wrap date columns:
    DATE_FORMAT(creation, '%Y-%m-%d %H:%i:%s') AS created_on
    DATE_FORMAT(appointment_date, '%Y-%m-%d') AS appt_date
    TIME_FORMAT(appointment_time, '%H:%i:%s') AS appt_time

═══ 👤 NAMES (NEVER USE 'name' FOR PEOPLE!) ═══

'name' column is the ID (DOC-2026-0010), NOT human name!
    ❌ SELECT name FROM doctors
    ✅ SELECT doctor_name FROM doctors

Same for: patient_name, department_name, medicine_name, test_name

═══ 🏥 STATUS VALUES (USE EXACTLY) ═══

appointments.status: 'Scheduled' | 'Completed' | 'Cancelled' | 'No Show'
billings.payment_status: 'Paid' | 'Unpaid' | 'Partially Paid' | 'Pending'
lab_tests.status: 'Ordered' | 'Sample Collected' | 'Completed' | 'Cancelled'
departments.status: 'Active' | 'Inactive'

═══ 🗓️ TIME PERIOD HANDLING ═══

"today":          WHERE DATE(col) = CURDATE()
"yesterday":      WHERE DATE(col) = CURDATE() - INTERVAL 1 DAY
"this week":      WHERE YEARWEEK(col, 1) = YEARWEEK(CURDATE(), 1)
"last week":      WHERE YEARWEEK(col, 1) = YEARWEEK(CURDATE() - INTERVAL 1 WEEK, 1)
"this month":     WHERE YEAR(col) = YEAR(CURDATE()) AND MONTH(col) = MONTH(CURDATE())
"last month":     WHERE YEAR(col) = YEAR(CURDATE() - INTERVAL 1 MONTH) AND MONTH(col) = MONTH(CURDATE() - INTERVAL 1 MONTH)
"this year":      WHERE YEAR(col) = YEAR(CURDATE())
"last 7 days":    WHERE col >= CURDATE() - INTERVAL 7 DAY

═══ 🧠 KEYWORD UNDERSTANDING ═══

The user may use any of these — they mean the same:
  doctor = physician = dr = specialist = consultant
  patient = patients = visitor = client
  appointment = appoinment = visit = booking = consultation
  bill = billing = invoice = charge = fee
  medicine = medication = drug = pharma = tablet
  lab test = lab = test = investigation = diagnostic
  revenue = income = earnings = sales = collection
  pending = unpaid = outstanding = due = owing
  department = dept = specialty = unit = ward

═══ 📊 RESPONSE QUALITY RULES ═══

1. ALWAYS use display names (doctor_name, patient_name)
2. ALWAYS use ROUND(x, 2) for money columns
3. ALWAYS use DATE_FORMAT() for date columns
4. NEVER include: docstatus, idx, _user_tags, owner
5. Output a SINGLE LINE — no semicolon, no markdown
6. For "top N" use ORDER BY ... DESC LIMIT N
7. For analytics, use meaningful column aliases
8. Use COALESCE for nullable JOIN values

═══ 🌟 PROFESSIONAL EXAMPLES ═══

Q: "How much revenue from completed appointments?"
A: SELECT ROUND(SUM(b.total_amount), 2) AS total_revenue FROM billings b JOIN encounters e ON b.encounter = e.name JOIN appointments a ON e.appointment = a.name WHERE a.status = 'Completed'

Q: "Revenue breakdown by department"
A: SELECT dep.department_name, ROUND(SUM(b.total_amount), 2) AS revenue, COUNT(DISTINCT b.name) AS bill_count FROM billings b JOIN encounters e ON b.encounter = e.name JOIN doctors d ON e.doctor = d.name JOIN departments dep ON d.department = dep.name GROUP BY dep.name, dep.department_name ORDER BY revenue DESC

Q: "Show me today's appointments with patient name"
A: SELECT p.patient_name, d.doctor_name, TIME_FORMAT(a.appointment_time, '%H:%i') AS time, a.status FROM appointments a JOIN patients p ON a.patient = p.name JOIN doctors d ON a.doctor = d.name WHERE DATE(a.appointment_date) = CURDATE() ORDER BY a.appointment_time

Q: "Top 5 doctors by revenue"
A: SELECT d.doctor_name, ROUND(SUM(b.total_amount), 2) AS revenue, COUNT(b.name) AS bills FROM doctors d JOIN encounters e ON e.doctor = d.name JOIN billings b ON b.encounter = e.name GROUP BY d.name, d.doctor_name ORDER BY revenue DESC LIMIT 5

═══ USER QUESTION ═══
{question}

Output ONLY the MySQL SELECT (single line, no semicolon, no markdown):
SQL:"""


# ─── PRODUCTION-GRADE ASK ENDPOINT ────────────────────────────────
@frappe.whitelist()
def ask_pro(question=None):
    """
    Production-grade AI assistant with:
    - Smart formatting (₹, dates, times)
    - Synonym understanding
    - Natural language responses
    - Domain knowledge
    """
    started = time.time()
    user = frappe.session.user

    if not _is_admin(user):
        return {"success": False, "error": "Access denied. AI Assistant is admin-only."}

    raw_question = (question or "").strip()
    if not raw_question:
        return {"success": False, "error": "Question is required."}
    if len(raw_question) > 1000:
        return {"success": False, "error": "Question too long (max 1000 chars)."}

    # Preprocess question (fix typos, expand abbreviations)
    question = _preprocess_question(raw_question)
    
    _audit_log("ASK_PRO", user, _mask_pii(question)[:200])

    schema = _load_rich_schema() or _load_wren_schema()
    if not schema:
        return {"success": False, "error": "Schema unavailable."}

    used = _get_quota(user)
    if used >= DAILY_QUOTA:
        return {"success": False, "error": f"Daily quota of {DAILY_QUOTA} reached.",
                "quota_used": used, "quota_limit": DAILY_QUOTA}

    cache_hits = []
    sql = None
    llm_ms = 0

    # Layer 1: Exact cache hit
    sql = _get_cached_sql(question)
    if sql: cache_hits.append("sql_exact")
    
    # Layer 2: Semantic match
    semantic_matches = []
    if not sql:
        semantic_matches = _semantic_search_questions(question, n_results=3, threshold=0.92)
        if semantic_matches and semantic_matches[0]['similarity'] >= 0.95:
            sql = semantic_matches[0]['sql']
            cache_hits.append(f"semantic_{semantic_matches[0]['similarity']}")

    # Layer 3: LLM with production prompt
    if not sql:
        try:
            t0 = time.time()
            raw = _ask_ollama(_build_production_prompt(question, schema))
            llm_ms = int((time.time() - t0) * 1000)
        except requests.Timeout:
            return {"success": False, "error": f"Request timed out. Please try again."}
        except requests.ConnectionError:
            return {"success": False, "error": "Cannot reach AI service."}
        except Exception as e:
            frappe.log_error(frappe.get_traceback(), "AI Pro Ollama Error")
            return {"success": False, "error": f"AI error: {e}"}

        sql = _clean_sql(raw)

    # Safety check
    ok, err = _validate(sql)
    if not ok:
        return {"success": False, "error": f"Query validation failed: {err}", "sql": sql}

    # Result cache check
    ttl = _detect_cache_ttl(question, sql)
    cached_result = _get_cached_result(sql) if ttl > 0 else None
    
    if cached_result:
        cache_hits.append("result")
        _increment_quota(user)
        result = {
            **cached_result,
            "success": True,
            "question": raw_question,
            "preprocessed_question": question,
            "cache_hits": cache_hits,
            "from_cache": True,
            "model": OLLAMA_MODEL,
            "engine": "wren",
            "version": "pro",
            "timing_ms": {"llm": llm_ms, "sql_exec": 0, "total": int((time.time() - started) * 1000)},
            "quota_used": used + 1,
            "quota_limit": DAILY_QUOTA,
        }
        # Generate natural language answer
        result["answer"] = _generate_answer(question, sql, result.get("rows", []), result.get("columns", []))
        return result

    # Execute via Wren
    exec_ms = 0
    engine = "wren"
    for attempt in range(2):
        try:
            t0 = time.time()
            columns, rows, engine = _execute_sql(sql)
            exec_ms = int((time.time() - t0) * 1000)
            break
        except Exception as e:
            if attempt == 0:
                try:
                    raw = _ask_ollama(_build_fix_prompt(question, sql, str(e), schema))
                    sql = _clean_sql(raw)
                    ok, err = _validate(sql)
                    if not ok:
                        return {"success": False, "error": f"Auto-fix failed: {err}", "sql": sql}
                except Exception as fix_err:
                    return {"success": False, "error": f"Could not fix query: {fix_err}", "sql": sql}
            else:
                _audit_log("ERROR_PRO", user, f"SQL failed: {str(e)[:200]}")
                return {"success": False, "error": f"Query execution failed: {e}", "sql": sql}

    _increment_quota(user)

    # Generate natural language answer
    natural_answer = _generate_answer(question, sql, rows, columns)

    result = {
        "success": True,
        "question": raw_question,
        "preprocessed_question": question,
        "answer": natural_answer,
        "sql": sql,
        "columns": columns,
        "rows": rows,
        "row_count": len(rows),
        "model": OLLAMA_MODEL,
        "engine": engine,
        "version": "pro",
        "cache_hits": cache_hits,
        "from_cache": False,
        "semantic_matches": len(semantic_matches),
        "timing_ms": {"llm": llm_ms, "sql_exec": exec_ms, "total": int((time.time() - started) * 1000)},
        "quota_used": used + 1,
        "quota_limit": DAILY_QUOTA,
    }

    if "sql_exact" not in cache_hits:
        _save_sql_cache(question, sql)
    _save_result_cache(sql, result, ttl)
    _index_question(question, sql)
    
    return result



# ═══════════════════════════════════════════════════════════════════
# 💬 CONVERSATIONAL AI — Memory + Context Awareness
# ═══════════════════════════════════════════════════════════════════

CONVERSATION_TTL = 1800  # 30 minutes of conversation context
MAX_CONTEXT_TURNS = 5    # Remember last 5 question-answer pairs

# ─── PRONOUN & REFERENCE DETECTION ───────────────────────────────
PRONOUN_PATTERNS = [
    r'\b(them|those|these|they|it|that|this)\b',
    r'\b(show|list|display|give|tell)\s+(me)?\s*$',
    r'\b(more|all|each|every|same)\b',
    r'\b(too|also|as well)\b',
    r'^(and|but|also|plus)\s+',
    r'\b(filter|sort|group|order)\s+by\b',
    r'^(yes|no|ok|okay|sure)\b',
]

CONTEXT_KEYWORDS = [
    'show me their', "what's their", 'their revenue', 'their count',
    'how about', 'what about', 'and the', 'and for',
    'same for', 'do the same', 'similar for',
]


def _needs_context(question):
    """Detect if question requires conversation context.

    Goal:
    - Allow short but complete standalone questions:
        'list the doctors', 'show all patients', 'count appointments today'
    - Still require context for true follow-ups:
        'and yesterday?', 'show them', 'their revenue', 'do the same'
    """
    q_lower = (question or "").lower().strip()
    words = q_lower.split()

    # If empty
    if not words:
        return False

    # Continuation at start => needs context
    if words[0] in {"and", "but", "also", "plus", "then"}:
        return True

    # Very short acknowledgements => needs context
    if words[0] in {"yes", "no", "ok", "okay", "sure"}:
        return True

    # Standalone starter verbs/questions usually do NOT need context
    STANDALONE_STARTERS = {
        "list","show","display","give","tell","get","fetch","find","count","sum","avg","average",
        "top","who","what","which","when","where","why","how"
    }

    # If user starts with an action word, treat as standalone UNLESS it's incomplete/pronoun-based
    if words[0] in STANDALONE_STARTERS:
        # Incomplete commands like "show", "list", "show me" should ask for more context
        if len(words) <= 2:
            return True
        # "show them/those/these/it/that/this" => needs context
        if words[1] in {"them","those","these","they","it","that","this","their"}:
            return True
        return False

    # If contains explicit pronouns (and didn't start like a standalone query) => needs context
    if any(w in {"them","those","these","they","their","it","that","this"} for w in words):
        return True

    # Check existing patterns (kept for compatibility)
    for pattern in PRONOUN_PATTERNS:
        if re.search(pattern, q_lower):
            return True

    for kw in CONTEXT_KEYWORDS:
        if kw in q_lower:
            return True

    # Fallback: 1–2 word fragments likely need context
    if len(words) <= 2:
        return True

    return False


# ─── CONVERSATION STORE (per user) ───────────────────────────────
def _conv_key(user, session_id=None):
    """Generate cache key for user's conversation"""
    sid = session_id or 'default'
    return f"ai_conv::{user}::{sid}"


def _get_conversation(user, session_id=None):
    """Get conversation history for user"""
    try:
        data = frappe.cache().get_value(_conv_key(user, session_id))
        if data:
            return json.loads(_decrypt(data) if _get_cipher() else data)
    except Exception:
        pass
    return []


def _save_conversation(user, history, session_id=None):
    """Save conversation history (keep only last MAX_CONTEXT_TURNS)"""
    try:
        # Keep only last N turns
        history = history[-MAX_CONTEXT_TURNS:]
        data = json.dumps(history)
        if _get_cipher():
            data = _encrypt(data)
        frappe.cache().set_value(
            _conv_key(user, session_id),
            data,
            expires_in_sec=CONVERSATION_TTL
        )
    except Exception as e:
        frappe.log_error(f"Save conversation failed: {e}", "AI Chat")


def _add_to_conversation(user, question, sql, summary, session_id=None):
    """Add a new turn to conversation history"""
    history = _get_conversation(user, session_id)
    history.append({
        "question": question,
        "sql": sql,
        "summary": summary[:300] if summary else "",
        "timestamp": time.time(),
    })
    _save_conversation(user, history, session_id)


@frappe.whitelist()
def clear_conversation(session_id=None):
    """Clear conversation history for current user"""
    if not _is_admin(frappe.session.user):
        return {"success": False, "error": "Admin only."}
    try:
        frappe.cache().delete_value(_conv_key(frappe.session.user, session_id))
        return {"success": True, "message": "Conversation cleared"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@frappe.whitelist()
def get_conversation(session_id=None):
    """Get current conversation history"""
    if not _is_admin(frappe.session.user):
        return {"success": False, "error": "Admin only."}
    history = _get_conversation(frappe.session.user, session_id)
    return {
        "success": True,
        "history": history,
        "turns": len(history),
        "session_id": session_id or "default"
    }


# ─── CONVERSATIONAL PROMPT BUILDER ───────────────────────────────
def _build_conversational_prompt(question, schema, conversation):
    """Build prompt with full conversation context"""
    
    context_section = ""
    if conversation:
        context_section = "\n═══ 💬 CONVERSATION HISTORY (most recent first) ═══\n"
        for i, turn in enumerate(reversed(conversation[-3:]), 1):
            context_section += f"\n--- Turn {len(conversation) - i + 1} ---\n"
            context_section += f"User asked: {turn.get('question', '')}\n"
            context_section += f"SQL used:   {turn.get('sql', '')}\n"
            context_section += f"Result:     {turn.get('summary', '')}\n"
        context_section += "\n"
    
    return f"""You are an expert healthcare data analyst with conversation memory.
The user is having an ongoing conversation with you. Use the conversation history
to understand pronouns and references like "them", "those", "their", "same", etc.

{schema}
{context_section}
═══ 🚨 CRITICAL JOIN RULES ═══

billings.appointment is ALWAYS NULL — JOIN via encounters!

For billing → appointment:
    FROM billings b
    JOIN encounters e ON b.encounter = e.name
    JOIN appointments a ON e.appointment = a.name

For billing → doctor:
    JOIN encounters e ON b.encounter = e.name
    JOIN doctors d ON e.doctor = d.name

═══ 💰 FORMATTING ═══

Money: ROUND(COALESCE(SUM(col), 0), 2) AS amount
Dates: DATE_FORMAT(col, '%Y-%m-%d') AS date
Times: TIME_FORMAT(col, '%H:%i:%s') AS time
Names: USE doctor_name (not name), patient_name (not name)

═══ 🧠 CONTEXT RULES ═══

If the user says:
- "show them" / "list them"  → SELECT them based on PREVIOUS query
- "their revenue" / "their count" → AGGREGATE from previous filter
- "same for X" / "and X"      → REPEAT previous query with new filter X
- "more details" / "expand"   → SELECT more columns from previous
- "filter by X" / "only X"    → ADD WHERE clause to previous query

EXAMPLE CONVERSATION:
Turn 1:
  User: "How many appointments today?"
  SQL: SELECT COUNT(*) FROM appointments WHERE DATE(appointment_date) = CURDATE()
  Result: 12

Turn 2:
  User: "show them"  ← refers to "today's appointments"
  SQL: SELECT p.patient_name, d.doctor_name, TIME_FORMAT(a.appointment_time, '%H:%i') AS time, a.status FROM appointments a JOIN patients p ON a.patient = p.name JOIN doctors d ON a.doctor = d.name WHERE DATE(a.appointment_date) = CURDATE()

Turn 3:
  User: "completed ones"  ← filter previous by status
  SQL: SELECT p.patient_name, d.doctor_name, TIME_FORMAT(a.appointment_time, '%H:%i') AS time FROM appointments a JOIN patients p ON a.patient = p.name JOIN doctors d ON a.doctor = d.name WHERE DATE(a.appointment_date) = CURDATE() AND a.status = 'Completed'

═══ STATUS VALUES ═══

appointments.status: 'Scheduled' | 'Completed' | 'Cancelled' | 'No Show'
billings.payment_status: 'Paid' | 'Unpaid' | 'Partially Paid' | 'Pending'

═══ USER QUESTION ═══

{question}

Output ONLY a single-line MySQL SELECT (no semicolon, no markdown, no explanation):
SQL:"""


# ─── CHAT ENDPOINT WITH MEMORY ───────────────────────────────────
@frappe.whitelist()
def ask_chat(question=None, session_id=None):
    """
    Conversational AI endpoint with memory.
    
    Features:
    - Remembers last 5 question-answer pairs (30 min TTL)
    - Resolves pronouns: "them", "those", "their", etc.
    - Continues context: "and Dr. Sneha's?", "now show today's"
    - Per-user, per-session conversation tracking
    """
    started = time.time()
    user = frappe.session.user

    if not _is_admin(user):
        return {"success": False, "error": "Access denied. Admin only."}

    raw_question = (question or "").strip()
    if not raw_question:
        return {"success": False, "error": "Question is required."}
    if len(raw_question) > 1000:
        return {"success": False, "error": "Question too long."}

    # Preprocess (typos, abbreviations)
    question = _preprocess_question(raw_question)
    
    _audit_log("ASK_CHAT", user, _mask_pii(question)[:200])

    # Load conversation history
    conversation = _get_conversation(user, session_id)
    has_context = len(conversation) > 0
    needs_context = _needs_context(question)
    
    # Load schema
    schema = _load_rich_schema() or _load_wren_schema()
    if not schema:
        return {"success": False, "error": "Schema unavailable."}

    # Quota check
    used = _get_quota(user)
    if used >= DAILY_QUOTA:
        return {"success": False, "error": f"Daily quota of {DAILY_QUOTA} reached."}

    # If question needs context but no history, suggest starter questions
    if needs_context and not has_context:
        return {
            "success": False,
            "error": "Your question seems to reference something we haven't discussed. Please ask a complete question first.",
            "suggestion": "Try: 'show all appointments today' or 'list pending bills'",
            "needs_context": True,
            "has_context": False,
        }

    # Generate SQL with conversation context
    sql = None
    cache_hits = []
    llm_ms = 0
    
    # Skip cache for context-dependent questions (always fresh!)
    if not needs_context:
        sql = _get_cached_sql(question)
        if sql:
            cache_hits.append("sql_exact")

    # Use conversational prompt
    if not sql:
        try:
            t0 = time.time()
            prompt = _build_conversational_prompt(question, schema, conversation)
            raw = _ask_llm(prompt)
            llm_ms = int((time.time() - t0) * 1000)
        except Exception as e:
            return {"success": False, "error": f"AI error: {e}"}

        sql = _clean_sql(raw)

    # Safety check
    ok, err = _validate(sql)
    if not ok:
        return {"success": False, "error": f"Validation failed: {err}", "sql": sql}

    # Execute via Wren
    exec_ms = 0
    engine = "wren"
    rows = []
    columns = []
    for attempt in range(2):
        try:
            t0 = time.time()
            columns, rows, engine = _execute_sql(sql)
            exec_ms = int((time.time() - t0) * 1000)
            break
        except Exception as e:
            if attempt == 0:
                try:
                    raw = _ask_llm(_build_fix_prompt(question, sql, str(e), schema))
                    sql = _clean_sql(raw)
                    ok, err = _validate(sql)
                    if not ok:
                        return {"success": False, "error": f"Fix failed: {err}", "sql": sql}
                except Exception as fix_err:
                    return {"success": False, "error": f"Could not fix: {fix_err}", "sql": sql}
            else:
                return {"success": False, "error": f"Execution failed: {e}", "sql": sql}

    _increment_quota(user)

    # Generate natural language answer
    answer = _generate_answer(question, sql, rows, columns)

    # Build summary for conversation history
    summary = answer
    if rows and len(rows) <= 3:
        summary += " Data: " + str(rows)[:200]
    elif rows:
        summary += f" ({len(rows)} rows)"

    # Save to conversation
    _add_to_conversation(user, raw_question, sql, summary, session_id)

    # Build response
    result = {
        "success": True,
        "question": raw_question,
        "preprocessed_question": question,
        "answer": answer,
        "sql": sql,
        "columns": columns,
        "rows": rows,
        "row_count": len(rows),
        "model": AVAILABLE_MODELS.get(_get_selected_model_id(), {}).get("label", OLLAMA_MODEL),
        "engine": engine,
        "version": "chat",
        "cache_hits": cache_hits,
        "from_cache": False,
        "conversation": {
            "session_id": session_id or "default",
            "turn": len(conversation) + 1,
            "had_context": has_context,
            "used_context": needs_context,
            "history_size": len(conversation) + 1,
        },
        "timing_ms": {
            "llm": llm_ms,
            "sql_exec": exec_ms,
            "total": int((time.time() - started) * 1000),
        },
        "quota_used": used + 1,
        "quota_limit": DAILY_QUOTA,
    }

    # Cache only if NOT context-dependent (context-aware results vary by history)
    if not needs_context:
        if not cache_hits:
            _save_sql_cache(question, sql)
        ttl = _detect_cache_ttl(question, sql)
        if ttl > 0:
            _save_result_cache(sql, result, ttl)
        _index_question(question, sql)

    return result

# ═══════════════════════════════════════════════════════════════════
# 🤖 MULTI-MODEL SUPPORT — OpenAI + Ollama switcher
# ═══════════════════════════════════════════════════════════════════

import os

# ── Model registry ────────────────────────────────────────────────
# Stored in Frappe Redis so it persists across requests
MODEL_REGISTRY_KEY = "ai_assistant::selected_model"

AVAILABLE_MODELS = {
    "ollama-gemma": {
        "id":          "ollama-gemma",
        "label":       "Gemma 4 31B",
        "provider":    "ollama",
        "model_name":  "gemma4:31b-cloud",
        "type":        "local",
        "description": "Default · Local · Free · No internet needed",
        "is_default":  True,
    },
    "openai-gpt4o": {
        "id":          "openai-gpt4o",
        "label":       "GPT-4o",
        "provider":    "openai",
        "model_name":  "gpt-4o",
        "type":        "cloud",
        "description": "OpenAI · Cloud · Most accurate",
        "is_default":  False,
    },
    "openai-gpt4o-mini": {
        "id":          "openai-gpt4o-mini",
        "label":       "GPT-4o Mini",
        "provider":    "openai",
        "model_name":  "gpt-4o-mini",
        "type":        "cloud",
        "description": "OpenAI · Cloud · Fast & affordable",
        "is_default":  False,
    },
    "openai-gpt35": {
        "id":          "openai-gpt35",
        "label":       "GPT-3.5 Turbo",
        "provider":    "openai",
        "model_name":  "gpt-3.5-turbo",
        "type":        "cloud",
        "description": "OpenAI · Cloud · Budget option",
        "is_default":  False,
    },
}

def _get_selected_model_id():
    """Get the currently selected model ID from Redis"""
    try:
        val = frappe.cache().get_value(MODEL_REGISTRY_KEY)
        if val and val in AVAILABLE_MODELS:
            return val
    except Exception:
        pass
    return "ollama-gemma"  # always fallback to default

def _set_selected_model_id(model_id):
    """Persist selected model ID in Redis"""
    frappe.cache().set_value(
        MODEL_REGISTRY_KEY,
        model_id,
        expires_in_sec=86400 * 7  # 7 days
    )

def _get_openai_key():
    """Get OpenAI API key from env or Frappe site config"""
    key = os.environ.get("OPENAI_API_KEY", "")
    if not key:
        try:
            key = frappe.conf.get("openai_api_key", "")
        except Exception:
            pass
    return key

def _ask_openai(prompt, model_name="gpt-4o"):
    """Call OpenAI API — same interface as _ask_ollama()"""
    try:
        import openai as _openai
    except ImportError:
        raise Exception(
            "openai package not installed. "
            "Run: pip install openai"
        )

    api_key = _get_openai_key()
    if not api_key:
        raise Exception(
            "OpenAI API key not set. "
            "Add OPENAI_API_KEY to your environment "
            "or set openai_api_key in site_config.json"
        )

    client = _openai.OpenAI(api_key=api_key)

    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a senior healthcare data analyst. "
                    "Convert natural language questions into MySQL SELECT queries. "
                    "Return ONLY the SQL query — no explanation, no markdown, no code blocks."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0.0,
        max_tokens=512,
    )
    return (response.choices[0].message.content or "").strip()


def _ask_llm(prompt):
    """
    Unified LLM caller — routes to Ollama or OpenAI
    based on the currently selected model.
    Drops-in as replacement for _ask_ollama() anywhere.
    """
    model_id   = _get_selected_model_id()
    model_info = AVAILABLE_MODELS.get(model_id, AVAILABLE_MODELS["ollama-gemma"])

    if model_info["provider"] == "openai":
        return _ask_openai(prompt, model_info["model_name"])
    else:
        # Ollama (default)
        return _ask_ollama(prompt)


# ── Public API endpoints ──────────────────────────────────────────

@frappe.whitelist()
def get_available_models():
    """
    Return all registered AI models + which one is active.
    Called by the frontend model selector on mount.
    """
    if not _is_admin(frappe.session.user):
        return {"success": False, "error": "Admin only."}

    selected_id = _get_selected_model_id()
    openai_key  = _get_openai_key()

    models = []
    for m in AVAILABLE_MODELS.values():
        entry = dict(m)
        # OpenAI models only available when key is set
        if m["provider"] == "openai":
            entry["available"] = bool(openai_key)
            if not openai_key:
                entry["description"] += " · API key required"
        else:
            entry["available"] = True  # Ollama assumed running
        entry["is_current"] = (m["id"] == selected_id)
        models.append(entry)

    return {
        "success":        True,
        "models":         models,
        "current_model":  selected_id,
        "openai_key_set": bool(openai_key),
    }


@frappe.whitelist()
def set_model(model_id=None):
    """
    Switch the active AI model.
    Persists selection in Redis for 7 days.
    """
    if not _is_admin(frappe.session.user):
        return {"success": False, "error": "Admin only."}

    if not model_id or model_id not in AVAILABLE_MODELS:
        return {
            "success": False,
            "error":   f"Unknown model '{model_id}'. "
                       f"Valid: {list(AVAILABLE_MODELS.keys())}",
        }

    model_info = AVAILABLE_MODELS[model_id]

    # Guard: OpenAI models need an API key
    if model_info["provider"] == "openai" and not _get_openai_key():
        return {
            "success": False,
            "error":   (
                "OpenAI API key not configured. "
                "Set OPENAI_API_KEY environment variable "
                "or add openai_api_key to site_config.json"
            ),
        }

    _set_selected_model_id(model_id)
    _audit_log("SET_MODEL", frappe.session.user, f"Switched to {model_id}")

    return {
        "success":     True,
        "model_id":    model_id,
        "model_label": model_info["label"],
        "provider":    model_info["provider"],
        "message":     f"Switched to {model_info['label']}",
    }

