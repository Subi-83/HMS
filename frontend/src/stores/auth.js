import { defineStore } from 'pinia'
import { authAPI } from '@/services/api'

// Single source of truth: per-role landing route.
// Used by Login.vue (after login) and router guard (when access denied).
const HOME_ROUTE_BY_ROLE = {
  Admin: '/',
  Receptionist: '/',
  Doctor: '/',
  'Billing Staff': '/',
  'Lab Technician': '/lab-tests',
  Pharmacist: '/prescriptions',
}

// Module access matrix.
const ACCESS_BY_ROLE = {
  Admin: ['Dashboard', 'Patients', 'Doctors', 'Departments', 'Consultation', 'Appointments', 'Encounters', 'Prescriptions', 'Lab Tests', 'Medicines', 'Billing', 'AI Assistant'],
  Receptionist: ['Dashboard', 'Patients', 'Doctors', 'Departments', 'Appointments'],
  Doctor: ['Dashboard', 'Consultation', 'Appointments', 'Encounters'],
  'Lab Technician': ['Lab Tests'],
  Pharmacist: ['Prescriptions', 'Medicines'],
  'Billing Staff': ['Dashboard', 'Encounters', 'Billing'],
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    role: null,
    doctorId: null,
    doctorName: null,
    isLoggedIn: false,
    loading: false,
  }),

  getters: {
    isAdmin: (state) => state.role === 'Admin',
    isDoctor: (state) => state.role === 'Doctor',
    isReceptionist: (state) => state.role === 'Receptionist',
    isLabTech: (state) => state.role === 'Lab Technician',
    isPharmacist: (state) => state.role === 'Pharmacist',
    isBilling: (state) => state.role === 'Billing Staff',
    userName: (state) => state.user?.first_name || 'User',
    // Display-friendly name: strips "Dr." / "Dr " prefix from first_name
    displayName: (state) => {
      const raw = (state.user?.first_name || 'User').trim()
      return raw.replace(/^\s*Dr\.?\s*/i, '').trim() || raw
    },
    userEmail: (state) => state.user?.email || '',
    // Per-role default landing route
    homeRoute: (state) => HOME_ROUTE_BY_ROLE[state.role] || '/login',
  },

  actions: {
    async login(email, password) {
      this.loading = true
      try {
        const res = await authAPI.login(email, password)
        if (res?.success) {
          this.user = res.data
          this.role = res.data.role
          this.doctorId = res.data.doctor_id || null
          this.doctorName = res.data.doctor_name || null
          this.isLoggedIn = true
          localStorage.setItem('hms-user', JSON.stringify(res.data))
          return res
        }
        return res
      } finally {
        this.loading = false
      }
    },

    async checkSession() {
      try {
        const res = await authAPI.getCurrentUser()
        if (res?.success && res.logged_in) {
          this.user = res.data
          this.role = res.data.role
          this.doctorId = res.data.doctor_id || null
          this.doctorName = res.data.doctor_name || null
          this.isLoggedIn = true
          localStorage.setItem('hms-user', JSON.stringify(res.data))
        } else {
          this.clearSession()
        }
      } catch {
        const saved = localStorage.getItem('hms-user')
        if (saved) {
          try {
            const data = JSON.parse(saved)
            this.user = data
            this.role = data.role
            this.doctorId = data.doctor_id || null
            this.doctorName = data.doctor_name || null
            this.isLoggedIn = true
          } catch {
            localStorage.removeItem('hms-user')
          }
        }
      }
    },

    async logout() {
      try {
        await authAPI.logout()
      } catch {}
      this.clearSession()
    },

    clearSession() {
      this.user = null
      this.role = null
      this.doctorId = null
      this.doctorName = null
      this.isLoggedIn = false
      localStorage.removeItem('hms-user')
    },

    canAccess(module) {
      const allowed = ACCESS_BY_ROLE[this.role] || []
      return allowed.includes(module)
    },
  },
})
