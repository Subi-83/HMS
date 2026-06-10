cat > ~/frappe-bench/apps/hospital_management/README.md << 'READMEEOF'
<div align="center">

# 🏥 Star Hospital — Hospital Management System

### Smart hospital management for modern healthcare

[![Frappe](https://img.shields.io/badge/Frappe-v15-blue?logo=python&logoColor=white)](https://frappeframework.com)
[![Vue](https://img.shields.io/badge/Vue.js-3.x-4FC08D?logo=vue.js&logoColor=white)](https://vuejs.org)
[![Tailwind](https://img.shields.io/badge/Tailwind-3.x-38B2AC?logo=tailwindcss&logoColor=white)](https://tailwindcss.com)
[![Ollama](https://img.shields.io/badge/Ollama-AI_Powered-FF6B6B?logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI+PHBhdGggZD0iTTEyIDJhMTAgMTAgMCAxMDAgMjAgMTAgMTAgMCAwMDAtMjB6IiBmaWxsPSJ3aGl0ZSIvPjwvc3ZnPg==)](https://ollama.com)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> A full-stack, AI-powered hospital management system built with **Frappe Framework**, **Vue 3**, and **Wren AI** — featuring natural language SQL querying, role-based access control, real-time dashboards, and comprehensive clinical + financial workflow management.

[Features](#-features) · [Architecture](#-architecture) · [Installation](#-installation) · [Demo](#-demo-accounts) · [AI Assistant](#-ai-assistant) · [API Reference](#-api-reference)

---

</div>

## 📸 Screenshots

| Dashboard | AI Assistant | Billing |
|-----------|-------------|---------|
| Revenue analytics, appointment status, department stats | ChatGPT-style NL→SQL interface with smart charts | Detailed billing with payment tracking |

| Appointments | Doctors | Login |
|-------------|---------|-------|
| Filter by status, overdue/no-show detection | Admin-editable profiles with role badges | Split-screen clinical calm design |

---

## ✨ Features

### 🏥 Clinical Modules
| Module | Capabilities |
|--------|-------------|
| **Patient Management** | CRUD, medical history, demographics, search |
| **Doctor Management** | Profiles, specializations, department assignment, admin-editable name/phone |
| **Department Management** | Active/inactive toggle, doctor assignment, stats |
| **Appointments** | Scheduling, status tracking (Scheduled/Completed/Cancelled/No-Show), overdue detection |
| **Encounters** | Clinical consultations, diagnosis recording, linked to appointments |
| **Prescriptions** | Medication ordering, linked to encounters, prescription items |
| **Lab Tests** | Test ordering, sample tracking, results (Ordered → Sample Collected → Completed) |
| **Medicines** | Inventory management, stock tracking, low-stock alerts, restock/deduct |

### 💰 Financial
| Module | Capabilities |
|--------|-------------|
| **Billing** | Auto-generated from encounters, consultation + lab + medicine charges |
| **Payments** | Cash/Card/Online/Cheque/Insurance tracking, payment history |
| **Revenue Analytics** | Monthly trends, collection rates, doctor-wise revenue |

### 🤖 AI Assistant (Flagship Feature)
| Capability | Description |
|-----------|-------------|
| **Natural Language → SQL** | Ask questions in plain English, get SQL + results |
| **ChatGPT-style UI** | Sidebar with chat history, collapsible SQL, auto-charts |
| **Multi-turn Conversations** | Pronoun resolution ("show them", "and yesterday?") |
| **Smart Caching** | 3-layer cache: exact → semantic (ChromaDB) → result |
| **Auto-visualization** | Detects stats queries → renders bar/pie/line charts automatically |
| **Self-healing SQL** | If query fails, AI auto-fixes and retries |
| **Domain Knowledge** | Understands hospital vocabulary, synonyms, abbreviations |

### 🛡️ Security & Administration
| Feature | Description |
|---------|-------------|
| **Role-Based Access (RBAC)** | 6 roles with granular module permissions |
| **Admin Doctor Edit** | Admin can update doctor name/phone via modal |
| **Quota Management** | 200 AI queries/day per user |
| **Audit Logging** | Every AI query and admin action logged with PII masking |
| **Encrypted Cache** | AES-256 Fernet encryption for cached SQL & conversations |
| **SQL Safety** | Only SELECT/WITH allowed; DROP/UPDATE/DELETE blocked |

### 🎨 UI/UX
| Feature | Description |
|---------|-------------|
| **Dark/Light Mode** | Full theme support across all pages |
| **Responsive Design** | Mobile-first, works on tablets and desktops |
| **Professional Login** | Split-screen clinical design with collapsible demo panel |
| **Real-time Dashboard** | Revenue charts, appointment donut, department stats |
| **Toast Notifications** | Success/error/info feedback on every action |
| **Smooth Transitions** | Page transitions, modal animations, loading states |

---

## 🏗️ Architecture
┌─────────────────────────────────────────────────────────────────────┐
│ BROWSER (SPA) │
│ Vue 3 + Vite + Tailwind CSS + Pinia + Vue Router │
│ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────────────────────┐ │
│ │ Views │ │Components│ │ Stores │ │ services/api.js │ │
│ │ 19 pages │ │ 20 comps │ │ 3 files │ │ Axios + 10 API modules│ │
│ └──────────┘ └──────────┘ └──────────┘ └───────────┬────────────┘ │
└─────────────────────────────────────────────────────│───────────────┘
│ /api/method/*
▼
┌─────────────────────────────────────────────────────────────────────┐
│ FRAPPE FRAMEWORK (Python) │
│ ┌──────────────────────────────────────────────────────────────┐ │
│ │ api/ — 15 Python modules │ │
│ │ auth.py │ patient.py │ doctor.py │ appointment.py │ │
│ │ billing.py │ encounter.py │ prescription.py │ lab_test.py │ │
│ │ medicine.py │ department.py │ dashboard.py │ booking.py │ │
│ │ consultation.py │ ai_assistant.py (1800+ lines) │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ ┌──────────────────────────────────────────────────────────────┐ │
│ │ DocTypes: 12 custom (Patient, Doctor, Appointment, ...) │ │
│ └──────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
│ │ │ │
▼ ▼ ▼ ▼
┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐
│ MariaDB │ │ Redis │ │ Ollama │ │ Wren AI │
│ (data) │ │ (cache) │ │ (LLM) │ │ (semantic │
│ │ │ │ │ gemma4 │ │ SQL engine) │
│ 12 tables│ │ 3 cache │ │ :31b │ │ │
│ │ │ layers │ │ │ │ + ChromaDB │
└──────────┘ └──────────┘ └──────────┘ └──────────────┘

text


### AI Assistant Deep Dive
User: "Top 5 doctors by revenue"
│
▼
┌─── Cache L1: Exact match (Redis, SHA-256 key) ───────── HIT → return cached SQL
│ MISS
├─── Cache L2: Semantic search (ChromaDB, cosine ≥0.95) ─ HIT → reuse SQL
│ MISS
├─── Cache L3: LLM Generation ──────────────────────────────────────────┐
│ • Build prompt: schema + conversation history + rules + question │
│ • Call Ollama (gemma4:31b-cloud) → raw SQL │
│ • Clean, validate (SELECT-only, no DROP/UPDATE) │
│ • Execute via Wren AI → MariaDB │
│ • Auto-retry with fix prompt if SQL fails │
│ • Format results (₹ currency, dates, times) │
│ • Generate natural language answer │
│ • Save to all 3 cache layers │
│ • Add to conversation memory (30 min TTL) │
└──────────────────────────────────────────────────────────────────────┘
│
▼
Frontend: ChatGPT-style UI with auto-chart rendering

text


---

## 💻 Tech Stack

### Backend
| Technology | Purpose | Version |
|-----------|---------|---------|
| **Python** | Server-side language | 3.11 |
| **Frappe Framework** | Full-stack web framework (ORM, auth, API routing) | 15.x |
| **MariaDB** | Primary relational database | 10.x |
| **Redis** | Caching (3 layers), job queue, session store | 7.x |
| **Ollama** | Local/cloud LLM inference | Latest |
| **Gemma 4 (31B)** | AI model for NL→SQL generation | Cloud-hosted |
| **Wren AI** | Semantic SQL layer (relationship resolution, query planning) | Latest |
| **ChromaDB** | Vector database for semantic question caching | Latest |
| **Cryptography (Fernet)** | AES-256 encryption for cached data | Latest |

### Frontend
| Technology | Purpose | Version |
|-----------|---------|---------|
| **Vue 3** | Reactive UI framework (Composition API + `<script setup>`) | 3.x |
| **Vite** | Build tool & dev server | 6.x |
| **Tailwind CSS** | Utility-first CSS framework | 3.x |
| **Pinia** | State management | 2.x |
| **Vue Router** | Client-side routing (SPA) | 4.x |
| **Axios** | HTTP client | 1.x |
| **Chart.js + vue-chartjs** | Revenue & appointment charts | 4.x |
| **Lucide Vue Next** | Professional icon library (50+ icons) | Latest |
| **Vue Toastification** | Toast notifications | 2.x |
| **Day.js** | Date formatting & manipulation | 1.x |
| **Headless UI** | Accessible UI primitives | 1.x |

### Infrastructure
| Technology | Purpose |
|-----------|---------|
| **Bench** | Frappe deployment & management tool |
| **Gunicorn** | WSGI HTTP server |
| **Node.js** | Frontend build toolchain (v22) |
| **Honcho** | Process manager for bench services |

---

## 📦 Installation

### Prerequisites

```bash
# System requirements
- Ubuntu 20.04+ / macOS 12+ / Debian 11+
- Python 3.11+
- Node.js 18+ (v22 recommended)
- MariaDB 10.6+
- Redis 7+
- Git
Step 1: Install Frappe Bench
Bash

pip install frappe-bench
bench init frappe-bench --frappe-branch version-15
cd frappe-bench
Step 2: Create Site
Bash

bench new-site hospital.local
bench use hospital.local
Step 3: Get the App
Bash

bench get-app hospital_management https://github.com/YOUR_USERNAME/hospital_management.git
bench --site hospital.local install-app hospital_management
Step 4: Install Ollama (for AI Assistant)
Bash

# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull the model
ollama pull gemma4:31b

# Start Ollama server
ollama serve
Step 5: Setup Wren AI
Bash

cd apps/hospital_management/.wren
chmod +x hospital-wren.sh
# Follow Wren AI setup docs for your database
Step 6: Install Frontend Dependencies
Bash

cd apps/hospital_management/frontend
npm install
Step 7: Seed Demo Data (Optional)
Bash

bench --site hospital.local run-doc-method hospital_management.scripts.seed_demo_data
bench --site hospital.local run-doc-method hospital_management.scripts.seed_demo_users
Step 8: Start Development Server
Bash

# Terminal 1: Frappe backend
cd ~/frappe-bench
bench start

# Terminal 2: Vue frontend
cd ~/frappe-bench/apps/hospital_management/frontend
npm run dev
Step 9: Access
text

Frontend:  http://localhost:5173
Backend:   http://hospital.local:8001
⚙️ Configuration
Environment Variables / Config Files
Config	Location	Purpose
Ollama URL	api/ai_assistant.py line 27	LLM endpoint (http://localhost:11434)
Ollama Model	api/ai_assistant.py line 28	Model name (gemma4:31b-cloud)
Daily Quota	api/ai_assistant.py line 30	Max AI queries/day (default: 200)
Wren Script	api/ai_assistant.py line 32	Path to Wren CLI
Encryption Key	.wren/.encryption_key	AES-256 key for cache encryption
Rich Schema	.wren/rich_schema.txt	Curated schema for better SQL prompts
Vite Proxy	frontend/vite.config.js	API proxy target (hospital.local:8001)
Hosts File
Bash

# Add to /etc/hosts
127.0.0.1 hospital.local
🔐 Authentication & Roles
Role-Based Access Control (RBAC)
Role	Accessible Modules	Special Permissions
Admin	All 12 modules	Edit any doctor, manage users, AI access, full CRUD
Receptionist	Dashboard, Patients, Doctors, Departments, Appointments	Create appointments, register patients
Doctor	Dashboard, Consultation, Appointments, Encounters	Write prescriptions, conduct consultations
Lab Technician	Lab Tests	Update test status, record results
Pharmacist	Prescriptions, Medicines	Dispense medicines, manage stock
Billing Staff	Dashboard, Encounters, Billing	Generate bills, record payments
Authentication Flow
text

Login (email + password)
  → Frappe session cookie
  → authStore.checkSession() on each page load
  → Router guard checks role vs. module access matrix
  → Redirect to role-specific home route if unauthorized
🤖 AI Assistant
Overview
The AI Assistant converts natural language questions into SQL queries, executes them against the hospital database via Wren AI's semantic layer, and presents results with auto-generated charts.

Capabilities
Feature	Example
Simple queries	"How many patients do we have?"
Aggregations	"Total revenue collected this month"
JOINs	"Top 5 doctors by revenue with department names"
Time filters	"Appointments scheduled today"
Multi-turn	"Show appointments" → "And yesterday's?" → "For Dr. Sneha only"
Auto-charts	"Stats of doctors per department" → auto bar chart
Typo tolerance	"appoinment" → "appointment" (auto-corrected)
Domain synonyms	"physician" = "doctor", "billing" = "invoice"
Smart Caching Architecture
Layer	Storage	TTL	Use Case
L1: Exact	Redis (SHA-256 key)	30 days	Identical question → instant SQL reuse
L2: Semantic	ChromaDB (embeddings)	Permanent	Similar question (≥95% cosine) → reuse SQL
L3: Result	Redis (SQL hash)	30s–1hr (smart)	Same SQL → skip execution entirely
Conversation	Redis (per-user-session)	30 min	Multi-turn context (last 5 turns)
Conversation Memory
text

Session scoped: per browser tab (sessionStorage)
Backend scoped: per user + session_id (Redis)
TTL: 30 minutes of inactivity
Max turns: 5 (oldest pruned automatically)
Encryption: AES-256 at rest (if key configured)
Security Guardrails
✅ Only SELECT / WITH queries allowed
✅ DROP, UPDATE, DELETE, INSERT blocked
✅ Statement chaining (;) blocked
✅ PII masked in audit logs
✅ 200 queries/day quota per user
✅ Admin-only access
✅ Passwords never logged
📊 Modules
Dashboard (/)
Revenue KPIs (Total, Collected, Pending) with emerald/amber accent cards
Patient, Doctor, Appointment, Encounter stats
Revenue Analytics bar chart (monthly trends)
Appointment Status donut chart (Scheduled/Completed/Cancelled/No Show)
Department-wise doctor distribution
Time-aware greeting ("Good morning/afternoon/evening, Admin")
System status indicator with animated pulse dot
Patients (/patients)
Grid/list view of all patients
Search + filter
Patient detail view with medical history
Create/edit/delete patients
Doctors (/doctors)
Card grid with avatar, specialization, department, fee
Click card → detail modal (admin: editable name + phone)
Call/Email action buttons
Add Doctor form (admin only)
Departments (/departments, /departments/:id)
List with active/inactive toggle
Detail view with assigned doctors
Department statistics
Consultation (/consultation)
Doctor selection → appointment list → consultation room
Three-step workflow: Select Doctor → Pick Appointment → Conduct Consultation
Appointments (/appointments)
5 filter cards: Today / Total / Scheduled / Completed / Cancelled
Smart "No Show" detection pill (past-dated Scheduled = needs attention)
Search by patient/doctor/reason
Pagination
Status-based color coding
Encounters (/encounters)
Encounter records linked to appointments
Diagnosis, notes, clinical data
Prescriptions (/prescriptions)
Prescription management with item details
Linked to encounters and medicines
Lab Tests (/lab-tests)
Test lifecycle: Ordered → Sample Collected → Completed → Cancelled
Linked to lab test master (test catalog)
Medicines (/medicines)
Inventory with stock levels
Low stock alerts with amber warning
Restock / Deduct buttons
Stock level progress bars (color-coded)
Filter: All / In Stock / Low Stock / Out of Stock
Billing (/billing, /billing/:id)
Auto-generated from encounters
Breakdown: Consultation + Medicine + Lab Test charges
Payment recording (Cash/Card/Online/Cheque/Insurance)
Collection rate progress bar
PDF/print support
Payment history timeline
AI Assistant (/ai-assistant)
ChatGPT-style split layout (sidebar + conversation)
Session management (multiple tabs, date-grouped)
Auto-chart rendering (bar/pie/line)
Collapsible SQL display
Copy SQL to clipboard
Loading animation ("Thinking..." with bouncing dots)
Quota display and model badge
Settings (/settings)
Profile information (read-only)
Change password (with validation)
Appearance (light/dark theme toggle)
Animated slide transitions between sections
📡 API Reference
Authentication
Method	Endpoint	Description
POST	auth.login	Login with email + password
GET	auth.get_current_user	Get current session user
POST	auth.logout	End session
POST	auth.change_password	Change own password
GET	auth.admin_list_users	Admin: list all users
POST	auth.admin_change_user_email	Admin: change user email
POST	auth.admin_change_user_password	Admin: reset user password
POST	auth.admin_toggle_user_status	Admin: enable/disable user
Patients
Method	Endpoint	Description
GET	patient.get_all_patients	List all patients
GET	patient.get_patient_details	Get patient by ID
POST	patient.create_patient	Create new patient
POST	patient.update_patient	Update patient
POST	patient.delete_patient	Delete patient
GET	patient.get_patient_history	Get patient medical history
Doctors
Method	Endpoint	Description
GET	doctor.get_all_doctors	List doctors (filterable by status)
GET	doctor.get_doctor_details	Get doctor by ID
POST	doctor.create_doctor	Create doctor + auto-create user account
POST	doctor.update_doctor	Update doctor (all fields)
POST	doctor.admin_update_doctor_basic	Admin: update name + phone only
GET	doctor.get_doctors_by_department	Filter doctors by department
Appointments
Method	Endpoint	Description
GET	appointment.get_all_appointments	List appointments (with filters)
GET	appointment.get_today_appointments	Today's appointments
GET	appointment.get_appointment_details	Get appointment by ID
POST	appointment.create_appointment	Schedule new appointment
POST	appointment.update_appointment_status	Change status
AI Assistant
Method	Endpoint	Description
POST	ai_assistant.ask_chat	Conversational query (with memory)
POST	ai_assistant.ask	Single query (no memory)
POST	ai_assistant.ask_pro	Production query (full formatting)
GET	ai_assistant.health	System health check
GET	ai_assistant.cache_stats	Cache statistics
POST	ai_assistant.cache_clear	Clear caches
POST	ai_assistant.clear_conversation	Clear chat memory
GET	ai_assistant.get_conversation	Get chat history
GET	ai_assistant.refresh_schema	Reload database schema
Billing, Encounters, Prescriptions, Lab Tests, Medicines, Departments
(Similar CRUD patterns — see api/ directory for full endpoints)

🧪 Demo Accounts
Role	Email	Password	Access
👑 Admin	admin@a2bhospital.com	admin@123	Full system access
📋 Receptionist	reception@a2bhospital.com	reception@123	Patients, Appointments
🩺 Doctor	dr.rajesh@a2bhospital.com	doctor@123	Consultation, Encounters
🧪 Lab Tech	lab@a2bhospital.com	lab@123	Lab Tests only
💊 Pharmacist	pharmacy@a2bhospital.com	pharmacy@123	Prescriptions, Medicines
🧾 Billing	billing@a2bhospital.com	billing@123	Billing, Encounters
💡 On the login page, expand "Demo Accounts" to quick-login with any role.

📁 Project Structure
text

hospital_management/
├── frontend/                          # Vue 3 SPA
│   ├── src/
│   │   ├── views/                     # 19 page components
│   │   │   ├── Login.vue              # Split-screen clinical login
│   │   │   ├── Dashboard.vue          # Analytics dashboard
│   │   │   ├── AIAssistant.vue        # ChatGPT-style AI interface
│   │   │   ├── Settings.vue           # User settings
│   │   │   ├── patients/              # Patient CRUD views
│   │   │   ├── doctors/               # Doctor management
│   │   │   ├── appointments/          # Scheduling
│   │   │   ├── billing/               # Financial
│   │   │   ├── consultation/          # Clinical workflow
│   │   │   ├── encounters/            # Clinical records
│   │   │   ├── prescriptions/         # Medication orders
│   │   │   ├── labtests/              # Lab management
│   │   │   ├── medicines/             # Inventory
│   │   │   └── departments/           # Department management
│   │   ├── components/                # 20 reusable components
│   │   │   ├── ai/                    # AI chat components (5 files)
│   │   │   ├── admin/                 # Admin components (2 files)
│   │   │   ├── charts/                # Revenue & appointment charts
│   │   │   ├── common/                # Modal, Badge, DataTable, etc.
│   │   │   ├── doctors/               # Doctor form & detail modal
│   │   │   ├── patients/              # Patient form
│   │   │   └── booking/               # Appointment booking modal
│   │   ├── stores/                    # Pinia state management
│   │   │   ├── auth.js                # Auth state + RBAC
│   │   │   ├── index.js               # All domain stores
│   │   │   └── theme.js               # Dark/light mode
│   │   ├── services/
│   │   │   └── api.js                 # Axios client + 10 API modules
│   │   ├── router/
│   │   │   └── index.js               # 20 routes with guards
│   │   ├── layouts/
│   │   │   └── MainLayout.vue         # Sidebar + header + content
│   │   └── composables/               # Shared logic
│   ├── vite.config.js                 # Vite + proxy config
│   ├── tailwind.config.js             # Tailwind theme
│   └── package.json                   # Dependencies
│
├── hospital_management/               # Frappe app
│   ├── api/                           # 15 Python API modules
│   │   ├── ai_assistant.py            # 1800+ lines — AI engine
│   │   ├── auth.py                    # Authentication + admin user mgmt
│   │   ├── patient.py                 # Patient CRUD
│   │   ├── doctor.py                  # Doctor CRUD + admin edit
│   │   ├── appointment.py             # Appointment management
│   │   ├── billing.py                 # Billing + payments
│   │   ├── encounter.py               # Clinical encounters
│   │   ├── prescription.py            # Prescriptions
│   │   ├── lab_test.py                # Lab test management
│   │   ├── medicine.py                # Medicine inventory
│   │   ├── department.py              # Department management
│   │   ├── dashboard.py               # Dashboard aggregates
│   │   ├── booking.py                 # Appointment slot management
│   │   └── consultation.py            # Consultation workflow
│   ├── hospital_management/
│   │   └── doctype/                   # 12 Frappe DocTypes
│   │       ├── patient/
│   │       ├── doctor/
│   │       ├── appointment/
│   │       ├── encounter/
│   │       ├── billing/
│   │       ├── prescription/
│   │       ├── prescription_item/
│   │       ├── lab_test/
│   │       ├── lab_test_master/
│   │       ├── medicine_master/
│   │       └── department/
│   ├── scripts/                       # Utility scripts
│   │   ├── seed_demo_data.py          # Seed sample data
│   │   ├── seed_demo_users.py         # Create demo user accounts
│   │   └── reset_doctor_passwords.py  # Reset doctor login passwords
│   └── hooks.py                       # Frappe app hooks
│
├── .wren/                             # Wren AI configuration
│   ├── hospital-wren.sh               # Wren CLI wrapper
│   ├── rich_schema.txt                # Curated schema for AI prompts
│   ├── golden_queries.json            # Reference SQL queries
│   ├── vector_db/                     # ChromaDB persistent storage
│   └── scripts/                       # Wren utility scripts
│
└── README.md                          # This file
🔧 Development
Frontend Development
Bash

cd frontend
npm run dev          # Start Vite dev server (port 5173)
npm run build        # Production build
npm run preview      # Preview production build
Backend Development
Bash

bench start          # Start Frappe + Redis + workers
bench restart        # Restart after Python changes
bench --site hospital.local console   # Python REPL with Frappe context
Useful Commands
Bash

# Clear all AI caches
bench --site hospital.local execute hospital_management.api.ai_assistant.cache_clear

# Reset doctor passwords
bench --site hospital.local execute hospital_management.scripts.reset_doctor_passwords.run

# Seed demo data
bench --site hospital.local execute hospital_management.scripts.seed_demo_data.run

# Check Ollama health
curl http://localhost:11434/api/tags
🚢 Deployment
Production Checklist
 Set DEBUG = False in site config
 Configure SSL/HTTPS
 Set strong ENCRYPTION_KEY in .wren/.encryption_key
 Set appropriate DAILY_QUOTA in ai_assistant.py
 Configure Redis maxmemory policy
 Set up Ollama with GPU acceleration
 Configure Nginx reverse proxy
 Set up automated backups (MariaDB + Redis)
 Enable Frappe background workers
 Remove demo accounts from Login.vue
Docker (Optional)
Bash

# Frappe Docker setup
docker-compose up -d
# Configure site, install app, migrate
🛡️ Security
Layer	Implementation
Authentication	Frappe session cookies (HttpOnly, Secure)
Authorization	Role-based module access matrix (6 roles × 12 modules)
API Security	@frappe.whitelist() + _is_admin() checks
SQL Injection	Parameterized queries via Frappe ORM; Wren semantic layer
AI Safety	SELECT-only validation; no DDL/DML; statement chaining blocked
Data Encryption	AES-256 Fernet for cached SQL & conversation data
PII Protection	Regex-based masking in audit logs (patient IDs, phones, emails)
Quota Limiting	200 AI queries/day/user (configurable)
Audit Trail	Every AI query + admin action logged with timestamps
Password Security	Frappe's built-in hashing (pbkdf2_sha256)
CSRF Protection	Frappe CSRF tokens on all POST requests
🗺️ Roadmap
 PDF export for prescriptions and lab reports
 Patient self-service portal
 Email/SMS appointment reminders
 Document RAG for hospital policies (beyond SQL queries)
 Multi-hospital (tenant) support
 Mobile app (Flutter/React Native)
 Streaming AI responses (real-time token display)
 Insurance claim management
 Bed/ward management
 Telemedicine integration
📄 License
This project is licensed under the MIT License — see the LICENSE file for details.

👤 Author
Rohit — Full-stack Developer

🏗️ Built with Frappe Framework, Vue 3, and Wren AI
🤖 AI-powered SQL generation using Ollama + ChromaDB
🏥 Designed for real hospital workflows
<div align="center">
Built with ❤️ for healthcare

Star Hospital Management System v1.0

</div> READMEEOF
echo "✅ README.md created!"
wc -l ~/frappe-bench/apps/hospital_management/README.md
echo ""
echo "═══ Preview first 30 lines ═══"
head -30 ~/frappe-bench/apps/hospital_management/README.md

text


## Verify

🟢 **RUN THIS:**

```bash
echo "═══ README stats ═══"
README=~/frappe-bench/apps/hospital_management/README.md
echo "Lines: $(wc -l < "$README")"
echo "Words: $(wc -w < "$README")"
echo "Size: $(du -h "$README" | cut -f1)"

echo ""
echo "═══ Sections covered ═══"
grep "^##" "$README" | head -30
You should see:

~700+ lines
~3000+ words
20+ sections
📸 Preview in Browser
To see the formatted README:

Bash

# If you have a GitHub repo:
# git add README.md && git commit -m "Add comprehensive README" && git push

# Or view locally with grip (GitHub README preview):
# pip install grip
# grip ~/frappe-bench/apps/hospital_management/README.md
🎉 What's Covered
Section	✅
Project title + badges + tagline	✅
Screenshots placeholder	✅
Feature matrix (4 categories)	✅
Full architecture diagram (ASCII)	✅
AI Assistant deep dive	✅
Complete tech stack (20+ technologies)	✅
Step-by-step installation (9 steps)	✅
Configuration reference	✅
RBAC matrix (6 roles)	✅
All 12 modules documented	✅
Complete API reference (30+ endpoints)	✅
Demo accounts table	✅
Full project structure tree	✅
Development commands	✅
Deployment checklist	✅
Security layers (11 items)	✅
Roadmap (10 future items)	✅
License + Author	✅
# codem
# codem
# codem
# codem
