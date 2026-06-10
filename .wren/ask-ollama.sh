#!/usr/bin/env bash
# ═══════════════════════════════════════════════════════════════════
# ask-ollama.sh — NL → SQL via Ollama, executed directly on MariaDB
# Schema loaded ONCE from .wren/schema-cache.txt (never re-fetched)
# ═══════════════════════════════════════════════════════════════════
set -euo pipefail

ROOT="/home/rohit/frappe-bench/apps/hospital_management"
CACHE="$ROOT/.wren/schema-cache.txt"
MODEL="${OLLAMA_MODEL:-gemma4:31b-cloud}"
MAX_RETRIES=2
QUESTION="$*"

# MariaDB connection (from site_config.json)
DB_NAME="_c771564eb43df39d"
DB_USER="_c771564eb43df39d"
DB_PASS="gCcU41eFd2Sya7MA"
DB_HOST="127.0.0.1"
DB_PORT="3306"

# ─── INPUT ─────────────────────────────────────────────────────────
if [ -z "$QUESTION" ]; then
    echo "Usage: $0 \"your question\""
    echo "       OLLAMA_MODEL=qwen3.5:397b-cloud $0 \"complex question\""
    exit 1
fi

# ─── LOAD SCHEMA CACHE ─────────────────────────────────────────────
if [ ! -f "$CACHE" ]; then
    echo "⚠️  Cache missing — building now (one-time only)..."
    "$ROOT/.wren/build-schema-cache.sh"
fi
SCHEMA=$(cat "$CACHE")

# ─── CLEAN RAW MODEL OUTPUT → PURE SQL ────────────────────────────
clean_sql() {
    echo "$1" \
        | sed 's/```sql//gi; s/```//g' \
        | sed '/<think>/,/<\/think>/d' \
        | sed '/^Thinking\.\.\./,/^\.\.\.done/d' \
        | grep -iE '^[[:space:]]*(SELECT|WITH)' -A 200 \
        | sed 's/^SQL:[[:space:]]*//' \
        | sed '/^[[:space:]]*$/d' \
        | tr -d '\r' \
        | tr '\n' ' ' \
        | sed 's/[[:space:]]\+/ /g' \
        | sed 's/ = = / = /g' \
        | sed 's/\bDESC[[:space:]]\+DESC\b/DESC/gi' \
        | sed 's/\bASC[[:space:]]\+ASC\b/ASC/gi' \
        | sed 's/[[:space:]]*;[[:space:]]*$//' \
        | sed 's/^[[:space:]]*//; s/[[:space:]]*$//'
}

# ─── EXECUTE SQL DIRECTLY ON MARIADB ──────────────────────────────
run_query() {
    mysql \
        -h "$DB_HOST" \
        -P "$DB_PORT" \
        -u "$DB_USER" \
        "-p${DB_PASS}" \
        "$DB_NAME" \
        --table \
        -e "$1" 2>&1
}

# ─── CHECK IF OUTPUT IS AN ERROR ──────────────────────────────────
is_error() {
    echo "$1" | grep -qiE '(ERROR [0-9]|Access denied|Unknown column|Table.*doesn.t exist|You have an error in your SQL)'
}

# ─── MAIN PROMPT ──────────────────────────────────────────────────
build_prompt() {
cat << PROMPTEOF
You are an expert MySQL analyst for a hospital management system using Frappe ERP.
Generate ONE valid MySQL SELECT statement answering the question below.

$SCHEMA

═══ STRICT RULES ═══
1. Table names MUST use the exact Frappe tab-prefix format with backticks:
   \`tabDoctor\`, \`tabPatient\`, \`tabAppointment\`, \`tabBilling\`,
   \`tabDepartment\`, \`tabEncounter\`, \`tabLab Test\`, \`tabLab Test Master\`,
   \`tabMedicine Master\`, \`tabPrescription\`, \`tabPrescription Item\`,
   \`tabPayment History\`

2. Database is: _c771564eb43df39d
3. ONLY use column names listed in COLUMN REFERENCE above
4. Output a SINGLE LINE — no semicolon, no markdown, no explanation
5. Proper JOIN: JOIN \`tabX\` alias ON alias.col = alias.col
6. For name searches use LIKE '%value%' not exact =
7. Add LIMIT 100 unless query uses COUNT/SUM/AVG/MIN/MAX

═══ GOOD EXAMPLE ═══
SELECT d.doctor_name, COUNT(a.name) AS total FROM \`tabDoctor\` d JOIN \`tabAppointment\` a ON a.doctor = d.name GROUP BY d.name, d.doctor_name ORDER BY total DESC LIMIT 5

═══ QUESTION ═══
$1

SQL:
PROMPTEOF
}

# ─── RETRY PROMPT ─────────────────────────────────────────────────
build_fix_prompt() {
cat << FIXEOF
Fix this broken MySQL SELECT. Output ONLY the corrected SQL — single line, no semicolon, no markdown.

QUESTION: $1
FAILED SQL: $2
ERROR: $3

RULES:
- Table names MUST use backtick tab-prefix: \`tabDoctor\`, \`tabAppointment\`, etc.
- ONLY use columns from this schema:
$SCHEMA

SQL:
FIXEOF
}

# ─── RUN ──────────────────────────────────────────────────────────
echo "🤖 Asking $MODEL..."
RAW=$(ollama run "$MODEL" "$(build_prompt "$QUESTION")" 2>/dev/null)
SQL=$(clean_sql "$RAW")

echo ""
echo "📝 Generated SQL:"
echo "──────────────────────────────────────────────────────────────"
echo "$SQL"
echo "──────────────────────────────────────────────────────────────"
echo ""

if [[ ! "$SQL" =~ ^[[:space:]]*(SELECT|WITH|select|with) ]]; then
    echo "⛔ Not a SELECT — refusing to execute."
    exit 2
fi

echo "▶️  Executing on MariaDB..."
RESULT=$(run_query "$SQL")
echo "$RESULT"

# ─── AUTO-RETRY ───────────────────────────────────────────────────
ATTEMPT=0
while is_error "$RESULT" && [ $ATTEMPT -lt $MAX_RETRIES ]; do
    ATTEMPT=$((ATTEMPT + 1))
    echo ""
    echo "⚠️  Failed. Auto-fixing (attempt $ATTEMPT/$MAX_RETRIES)..."

    RAW=$(ollama run "$MODEL" "$(build_fix_prompt "$QUESTION" "$SQL" "$RESULT")" 2>/dev/null)
    SQL=$(clean_sql "$RAW")

    echo ""
    echo "🔧 Fixed SQL (attempt $ATTEMPT):"
    echo "──────────────────────────────────────────────────────────────"
    echo "$SQL"
    echo "──────────────────────────────────────────────────────────────"
    echo ""

    if [[ ! "$SQL" =~ ^[[:space:]]*(SELECT|WITH|select|with) ]]; then
        echo "⛔ Fixed SQL is not a SELECT — aborting."
        exit 2
    fi

    echo "▶️  Retrying..."
    RESULT=$(run_query "$SQL")
    echo "$RESULT"
done

# ─── FINAL STATUS ─────────────────────────────────────────────────
echo ""
if ! is_error "$RESULT"; then
    echo "✅ Query succeeded!"
else
    echo "❌ Failed after $MAX_RETRIES attempt(s)."
    echo "   Try: OLLAMA_MODEL=qwen3.5:397b-cloud $0 \"$QUESTION\""
    exit 3
fi
