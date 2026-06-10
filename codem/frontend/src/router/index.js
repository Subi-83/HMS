import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: 'Login', public: true },
  },
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      { path: '', name: 'Dashboard', component: () => import('@/views/Dashboard.vue'), meta: { title: 'Dashboard', module: 'Dashboard' } },
      { path: 'patients', name: 'Patients', component: () => import('@/views/patients/PatientList.vue'), meta: { title: 'Patients', module: 'Patients' } },
      { path: 'patients/:id', name: 'PatientDetail', component: () => import('@/views/patients/PatientDetail.vue'), meta: { title: 'Patient Detail', module: 'Patients' } },
      { path: 'doctors', name: 'Doctors', component: () => import('@/views/doctors/DoctorList.vue'), meta: { title: 'Doctors', module: 'Doctors' } },
      { path: 'departments', name: 'Departments', component: () => import('@/views/departments/DepartmentList.vue'), meta: { title: 'Departments', module: 'Departments' } },
      { path: 'departments/:id', name: 'DepartmentDetail', component: () => import('@/views/departments/DepartmentDetail.vue'), meta: { title: 'Department Detail', module: 'Departments' } },
      { path: 'consultation', name: 'Consultation', component: () => import('@/views/consultation/ConsultationDoctors.vue'), meta: { title: 'Consultation', module: 'Consultation' } },
      { path: 'consultation/:doctorId', name: 'DoctorAppointments', component: () => import('@/views/consultation/DoctorAppointments.vue'), meta: { title: 'Doctor Appointments', module: 'Consultation' } },
      { path: 'consultation/:doctorId/:appointmentId', name: 'ConsultationRoom', component: () => import('@/views/consultation/ConsultationRoom.vue'), meta: { title: 'Consultation Room', module: 'Consultation' } },
      { path: 'appointments', name: 'Appointments', component: () => import('@/views/appointments/AppointmentList.vue'), meta: { title: 'Appointments', module: 'Appointments' } },
      { path: 'encounters', name: 'Encounters', component: () => import('@/views/encounters/EncounterList.vue'), meta: { title: 'Encounters', module: 'Encounters' } },
      { path: 'medicines', name: 'Medicines', component: () => import('@/views/medicines/MedicineList.vue'), meta: { title: 'Medicines', module: 'Medicines' } },
      { path: 'billing', name: 'Billing', component: () => import('@/views/billing/BillingList.vue'), meta: { title: 'Billing', module: 'Billing' } },
      { path: 'billing/:id', name: 'BillingDetail', component: () => import('@/views/billing/BillingDetail.vue'), meta: { title: 'Bill Detail', module: 'Billing' } },
      { path: 'prescriptions', name: 'Prescriptions', component: () => import('@/views/prescriptions/PrescriptionList.vue'), meta: { title: 'Prescriptions', module: 'Prescriptions' } },
      { path: 'lab-tests', name: 'LabTests', component: () => import('@/views/labtests/LabTestList.vue'), meta: { title: 'Lab Tests', module: 'Lab Tests' } },
      { path: 'ai-assistant', name: 'AIAssistant', component: () => import('@/views/AIAssistant.vue'), meta: { title: 'AI Assistant', module: 'AI Assistant' } },
      // Stale /settings URL → redirects to dashboard and signals modal to open
      { path: 'settings', name: 'Settings', component: () => import('@/views/Settings.vue'), meta: { title: 'Settings' } },
    ],
  },
]

const router = createRouter({ history: createWebHistory(), routes })

// Synchronously hydrate the auth store from localStorage if needed.
function hydrateAuthFromStorage(authStore) {
  if (authStore.isLoggedIn) return true
  const saved = localStorage.getItem('hms-user')
  if (!saved) return false
  try {
    const data = JSON.parse(saved)
    authStore.user = data
    authStore.role = data.role
    authStore.doctorId = data.doctor_id || null
    authStore.doctorName = data.doctor_name || null
    authStore.isLoggedIn = true
    return true
  } catch {
    localStorage.removeItem('hms-user')
    return false
  }
}

router.beforeEach(async (to, from, next) => {
  const { useAuthStore } = await import('@/stores/auth')
  const authStore = useAuthStore()

  hydrateAuthFromStorage(authStore)

  // ---- Public routes ----
  if (to.meta.public) {
    // If already logged in, push them to their home (avoid loop on home itself)
    if (authStore.isLoggedIn) {
      const home = authStore.homeRoute
      if (home && home !== to.path) return next(home)
    }
    return next()
  }

  // ---- Protected routes ----
  if (!authStore.isLoggedIn) {
    return next('/login')
  }

  // ---- Module access ----
  if (to.meta.module && !authStore.canAccess(to.meta.module)) {
    const home = authStore.homeRoute
    // Safety net: if the user can't access even their own home, log them out.
    if (to.path === home) {
      console.warn(`[router] Role "${authStore.role}" cannot access its home "${home}". Logging out to break loop.`)
      authStore.clearSession()
      return next('/login')
    }
    return next(home)
  }

  return next()
})

router.afterEach((to) => {
  document.title = `${to.meta.title || 'HMS'} | Hospital Management`
})

export default router
