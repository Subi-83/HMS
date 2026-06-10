import axios from 'axios'

const api = axios.create({
  baseURL: '/api/method/',
  headers: {
    'Content-Type': 'application/json',
    'X-Frappe-CSRF-Token': 'None',
  },
  withCredentials: true,
})

api.interceptors.response.use(
  (response) => {
    if (response.data?.message !== undefined) return response.data.message
    return response.data
  },
  (error) => {
    const message = error.response?.data?.message || error.message || 'Request failed'
    console.error('API Error:', message)
    return Promise.reject(new Error(typeof message === 'string' ? message : 'Request failed'))
  }
)

const call = (method, params = {}) => api.post(`hospital_management.api.${method}`, params)
const get = (method, params = {}) => api.get(`hospital_management.api.${method}`, { params })

export const patientAPI = {
  getAll: () => get('patient.get_all_patients'),
  getDetails: (patient) => get('patient.get_patient_details', { patient }),
  create: (data) => call('patient.create_patient', data),
  update: (patient, data) => call('patient.update_patient', { patient, ...data }),
  delete: (patient) => call('patient.delete_patient', { patient }),
  getHistory: (patient) => get('patient.get_patient_history', { patient }),
}

export const doctorAPI = {
  getAll: (status = 'Active') => get('doctor.get_all_doctors', { status }),
  getDetails: (doctor) => get('doctor.get_doctor_details', { doctor }),
  create: (data) => call('doctor.create_doctor', data),
  update: (doctor, data) => call('doctor.update_doctor', { doctor, ...data }),
  byDepartment: (department) => get('doctor.get_doctors_by_department', { department }),
  // Admin-only: restricted update of doctor's name + phone
  adminUpdate: (doctor_id, data) => call('doctor.admin_update_doctor_basic', { doctor_id, ...data }),
}

export const departmentAPI = {
  getAll: (status) => get('department.get_all_departments', status ? { status } : {}),
  getDetails: (department) => get('department.get_department_details', { department }),
  create: (data) => call('department.create_department', data),
  update: (department, data) => call('department.update_department', { department, ...data }),
  toggleStatus: (department) => call('department.toggle_department_status', { department }),
  delete: (department) => call('department.delete_department', { department }),
  getStats: () => get('department.get_department_stats'),
}

export const appointmentAPI = {
  getAll: (filters) => get('appointment.get_all_appointments', filters ? { filters: JSON.stringify(filters) } : {}),
  getToday: () => get('appointment.get_today_appointments'),
  getDetails: (appointment) => get('appointment.get_appointment_details', { appointment }),
  create: (data) => call('appointment.create_appointment', data),
  updateStatus: (appointment, status) => call('appointment.update_appointment_status', { appointment, status }),
}

export const encounterAPI = {
  getAll: (filters) => get('encounter.get_all_encounters', filters ? { filters: JSON.stringify(filters) } : {}),
  getDetails: (encounter) => get('encounter.get_encounter_details', { encounter }),
  create: (data) => call('encounter.create_encounter', data),
  update: (encounter, data) => call('encounter.update_encounter', { encounter, ...data }),
}

export const medicineAPI = {
  getAll: (status = 'Active') => get('medicine.get_all_medicines', { status }),
  getDetails: (medicine) => get('medicine.get_medicine_details', { medicine }),
  create: (data) => call('medicine.create_medicine', data),
  updateStock: (medicine, quantity, operation) => call('medicine.update_medicine_stock', { medicine, quantity, operation }),
  getLowStock: () => get('medicine.get_low_stock_medicines'),
}

export const prescriptionAPI = {
  getAll: (patient) => get('prescription.get_all_prescriptions', patient ? { patient } : {}),
  getDetails: (prescription) => get('prescription.get_prescription_details', { prescription }),
  create: (data) => call('prescription.create_prescription', { ...data, medicines: JSON.stringify(data.medicines) }),
  updatePayment: (prescription, payment_status, amount_paid) => call('prescription.update_prescription_payment', { prescription, payment_status, amount_paid }),
}

export const labTestAPI = {
  getMasters: () => get('lab_test.get_all_lab_test_masters'),
  getAll: (filters = {}) => {
    const params = typeof filters === 'string' ? { patient: filters } : filters
    return get('lab_test.get_all_lab_tests', params)
  },
  getDetails: (lab_test) => get('lab_test.get_lab_test_details', { lab_test }),
  create: (data) => call('lab_test.create_lab_test', data),
  updateStatus: (lab_test, status, payment_status, amount_paid) => call('lab_test.update_lab_test_status', { lab_test, status, payment_status, amount_paid }),
  updatePayment: (data) => call('lab_test.update_lab_test_payment', data),
  getStats: () => get('lab_test.get_lab_stats'),
  getUnpaidByPatient: (patient) => get('lab_test.get_patient_unpaid_lab_tests', { patient }),
  syncToBills: () => call('lab_test.sync_all_completed_labs_to_bills'),
  cancel: (lab_test) => call('lab_test.cancel_lab_test', { lab_test }),
}

export const billingAPI = {
  getAll: (filters) => get('billing.get_all_billings', filters ? { filters: JSON.stringify(filters) } : {}),
  getDetails: (billing) => get('billing.get_billing_details', { billing }),
  getUnbilledEncounters: () => get('billing.get_unbilled_encounters'),
  generateBill: (encounter, other_charges = 0, discount = 0) => call('billing.generate_bill_from_encounter', { encounter, other_charges, discount }),
  addPayment: (data) => call('billing.add_payment', data),
  getStats: () => get('billing.get_billing_stats'),
}

export const dashboardAPI = {
  getMetrics: () => get('dashboard.get_dashboard_metrics'),
  getRevenue: (from_date, to_date, group_by = 'month') => get('dashboard.get_revenue_analytics', { from_date, to_date, group_by }),
}

export const consultationAPI = {
  getDoctors: () => get('consultation.get_doctors_for_consultation'),
  getAppointments: (doctor, status, date) => get('consultation.get_doctor_appointments', { doctor, status, date }),
  getConsultationData: (appointment) => get('consultation.get_consultation_data', { appointment }),
  checkSlots: (doctor, date) => get('consultation.check_slot_availability', { doctor, date }),
  checkFollowup: (patient, doctor, visit_date) => get('consultation.check_followup_status', { patient, doctor, visit_date }),
  complete: (data) => call('consultation.complete_consultation', {
    ...data,
    prescription_data: data.prescription_data ? JSON.stringify(data.prescription_data) : null,
    lab_tests: data.lab_tests ? JSON.stringify(data.lab_tests) : null,
  }),
}

export const bookingAPI = {
  getDoctorCalendar: (doctor, from_date, to_date) => get('booking.get_doctor_calendar', { doctor, from_date, to_date }),
  getAvailableSlots: (doctor, date) => get('booking.get_available_slots', { doctor, date }),
  bookSlot: (data) => call('booking.book_appointment_slot', {
    ...data,
    new_patient: data.new_patient ? JSON.stringify(data.new_patient) : null,
  }),
  searchPatient: (phone) => get('booking.search_patient_by_phone', { phone }),
}


export const authAPI = {
  login: (email, password) => call('auth.login', { email, password }),
  getCurrentUser: () => get('auth.get_current_user'),
  logout: () => call('auth.logout'),
  changePassword: (current_password, new_password) =>
    call('auth.change_password', { current_password, new_password }),
}


// AI Assistant API (conversational with session memory)
export const aiAPI = {
  ask: (question, session_id) => call('ai_assistant.ask_chat', { question, session_id }),
  health: () => get('ai_assistant.health'),
  clearChat: (session_id) => call('ai_assistant.clear_conversation', { session_id }),
  getChat: (session_id) => get('ai_assistant.get_conversation', { session_id }),
  clearCache: (scope) => call('ai_assistant.cache_clear', { scope: scope || 'all' }),
  cacheStats: () => get('ai_assistant.cache_stats'),
  // ── Multi-model support ──
  getModels: () => get('ai_assistant.get_available_models'),
  setModel: (model_id) => call('ai_assistant.set_model', { model_id }),
}


export const wrenAPI = {
  models: () => get('ai_assistant.wren_models'),
  modelDetail: (model_name) => get('ai_assistant.wren_model_detail', { model_name }),
  relationships: () => get('ai_assistant.wren_relationships'),
  dryPlan: (sql) => call('ai_assistant.wren_dry_plan', { sql }),
  runSql: (sql) => call('ai_assistant.wren_run_sql', { sql }),
  memoryList: () => get('ai_assistant.wren_memory_list'),
  memorySave: (question, sql) => call('ai_assistant.wren_memory_save', { question, sql }),
  memoryRecall: (query) => call('ai_assistant.wren_memory_recall', { query }),
  skills: () => get('ai_assistant.wren_skills'),
}

// ─── Admin User Management (Admin only) ───
export const adminAPI = {
  listUsers: (role_filter, search) => get('auth.admin_list_users', {
    ...(role_filter ? { role_filter } : {}),
    ...(search ? { search } : {}),
  }),
  changeEmail: (user_id, new_email) => call('auth.admin_change_user_email', { user_id, new_email }),
  changePassword: (user_id, new_password) => call('auth.admin_change_user_password', { user_id, new_password }),
  toggleStatus: (user_id, enabled) => call('auth.admin_toggle_user_status', { user_id, enabled }),
}

