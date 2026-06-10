import { defineStore } from 'pinia'
import { useToast } from 'vue-toastification'
import * as api from '@/services/api'

// ===== UI Store =====
export const useUIStore = defineStore('ui', {
  state: () => ({ sidebarOpen: true, loading: false }),
  actions: {
    toggleSidebar() { this.sidebarOpen = !this.sidebarOpen },
    setLoading(val) { this.loading = val },
  },
})

// ===== Patient Store =====
export const usePatientStore = defineStore('patients', {
  state: () => ({ list: [], current: null, history: null, loading: false }),
  actions: {
    async fetchAll() {
      this.loading = true
      try {
        const res = await api.patientAPI.getAll()
        if (res?.success) this.list = res.data
      } finally { this.loading = false }
    },
    async fetchDetails(id) {
      const res = await api.patientAPI.getDetails(id)
      if (res?.success) this.current = res.data
    },
    async fetchHistory(id) {
      const res = await api.patientAPI.getHistory(id)
      if (res?.success) this.history = res.data
    },
    async create(data) {
      const toast = useToast()
      try {
        const res = await api.patientAPI.create(data)
        if (res?.success) {
          this.list.unshift(res.data)
          toast.success('Patient created!')
          return res.data
        } else toast.error(res?.error || 'Failed')
      } catch (e) { toast.error(e.message) }
    },
    async update(id, data) {
      const toast = useToast()
      try {
        const res = await api.patientAPI.update(id, data)
        if (res?.success) {
          const idx = this.list.findIndex(p => p.name === id)
          if (idx !== -1) this.list[idx] = res.data
          toast.success('Updated!')
        }
      } catch (e) { toast.error(e.message) }
    },
  },
})

// ===== Doctor Store =====
export const useDoctorStore = defineStore('doctors', {
  state: () => ({ list: [], loading: false }),
  actions: {
    async fetchAll() {
      this.loading = true
      try {
        const res = await api.doctorAPI.getAll()
        if (res?.success) this.list = res.data
      } finally { this.loading = false }
    },
    async create(data) {
      const toast = useToast()
      try {
        const res = await api.doctorAPI.create(data)
        if (res?.success) {
          this.list.push(res.data)
          toast.success(res.message || 'Doctor created!')
          return res                       // return full response (incl. credentials)
        } else {
          toast.error(res?.error || 'Failed')
          return res
        }
      } catch (e) {
        toast.error(e.message)
        return { success: false, error: e.message }
      }
    },
  },
})

// ===== Department Store =====
export const useDepartmentStore = defineStore('departments', {
  state: () => ({ list: [], current: null, stats: [], loading: false }),
  getters: {
    activeList: (state) => state.list.filter(d => d.status === 'Active'),
    inactiveList: (state) => state.list.filter(d => d.status === 'Inactive'),
    totalDoctors: (state) => state.list.reduce((s, d) => s + (d.doctor_count || 0), 0),
    totalAppointments: (state) => state.list.reduce((s, d) => s + (d.appointment_count || 0), 0),
    activeCount: (state) => state.list.filter(d => d.status === 'Active').length,
    inactiveCount: (state) => state.list.filter(d => d.status === 'Inactive').length,
    topDepartments: (state) => [...state.list].sort((a, b) => (b.doctor_count || 0) - (a.doctor_count || 0)).slice(0, 5),
  },
  actions: {
    async fetchAll(status) {
      this.loading = true
      try {
        const res = await api.departmentAPI.getAll(status)
        if (res?.success) this.list = res.data
      } catch (e) {
        console.error('Department fetch error:', e)
      } finally { this.loading = false }
    },
    async fetchDetails(id) {
      this.loading = true
      try {
        const res = await api.departmentAPI.getDetails(id)
        if (res?.success) this.current = res.data
      } finally { this.loading = false }
    },
    async fetchStats() {
      try {
        const res = await api.departmentAPI.getStats()
        if (res?.success) this.stats = res.data
      } catch (e) { console.error(e) }
    },
    async create(data) {
      const toast = useToast()
      try {
        const res = await api.departmentAPI.create(data)
        if (res?.success) {
          await this.fetchAll()
          toast.success('Department created!')
          return res.data
        } else toast.error(res?.error || 'Failed')
      } catch (e) { toast.error(e.message) }
    },
    async update(id, data) {
      const toast = useToast()
      try {
        const res = await api.departmentAPI.update(id, data)
        if (res?.success) {
          await this.fetchAll()
          toast.success('Updated!')
        }
      } catch (e) { toast.error(e.message) }
    },
    async toggleStatus(id) {
      const toast = useToast()
      try {
        const res = await api.departmentAPI.toggleStatus(id)
        if (res?.success) {
          // Update local state immediately
          const idx = this.list.findIndex(d => d.name === id)
          if (idx !== -1) this.list[idx].status = res.new_status
          
          if (res.warning) {
            toast.warning(res.warning, { timeout: 5000 })
          } else {
            toast.success(res.message || 'Status updated!')
          }
          return res
        } else {
          toast.error(res?.error || 'Failed to toggle')
        }
      } catch (e) {
        toast.error(e.message)
      }
    },
    async deleteDept(id) {
      const toast = useToast()
      try {
        const res = await api.departmentAPI.delete(id)
        console.log('Delete response:', res)
        
        if (res?.success) {
          await this.fetchAll()
          toast.success(res.message || 'Department deleted successfully!')
          return true
        } else {
          toast.error(res?.error || 'Failed to delete department')
          return false
        }
      } catch (e) {
        console.error('Delete error:', e)
        toast.error(e.message || 'Failed to delete')
        return false
      }
    },
  },
})

// ===== Appointment Store =====
export const useAppointmentStore = defineStore('appointments', {
  state: () => ({ list: [], today: [], loading: false }),
  actions: {
    async fetchAll(filters) {
      this.loading = true
      try {
        const res = await api.appointmentAPI.getAll(filters)
        if (res?.success) this.list = res.data
      } finally { this.loading = false }
    },
    async fetchToday() {
      const res = await api.appointmentAPI.getToday()
      if (res?.success) this.today = res.data
    },
    async create(data) {
      const toast = useToast()
      try {
        const res = await api.appointmentAPI.create(data)
        if (res?.success) {
          await this.fetchAll()
          toast.success('Appointment created!')
          return res
        } else toast.error(res?.error || 'Failed')
      } catch (e) { toast.error(e.message) }
    },
    async updateStatus(id, status) {
      const toast = useToast()
      try {
        const res = await api.appointmentAPI.updateStatus(id, status)
        if (res?.success) {
          toast.success(`Status: ${status}`)
          await this.fetchAll()
        }
      } catch (e) { toast.error(e.message) }
    },
  },
})

// ===== Encounter Store =====
export const useEncounterStore = defineStore('encounters', {
  state: () => ({ list: [], current: null, loading: false }),
  actions: {
    async fetchAll() {
      this.loading = true
      try {
        const res = await api.encounterAPI.getAll()
        if (res?.success) this.list = res.data
      } finally { this.loading = false }
    },
    async fetchDetails(id) {
      const res = await api.encounterAPI.getDetails(id)
      if (res?.success) this.current = res.data
    },
    async create(data) {
      const toast = useToast()
      try {
        const res = await api.encounterAPI.create(data)
        if (res?.success) {
          await this.fetchAll()
          toast.success('Encounter created!')
          return res.data
        } else toast.error(res?.error || 'Failed')
      } catch (e) { toast.error(e.message) }
    },
  },
})

// ===== Medicine Store =====
export const useMedicineStore = defineStore('medicines', {
  state: () => ({ list: [], lowStock: [], loading: false }),
  actions: {
    async fetchAll() {
      this.loading = true
      try {
        const res = await api.medicineAPI.getAll()
        if (res?.success) this.list = res.data
      } finally { this.loading = false }
    },
    async fetchLowStock() {
      try {
        const res = await api.medicineAPI.getLowStock()
        if (res?.success) this.lowStock = res.data
      } catch (e) { console.error(e) }
    },
    async create(data) {
      const toast = useToast()
      try {
        const res = await api.medicineAPI.create(data)
        if (res?.success) {
          this.list.push(res.data)
          toast.success('Medicine added!')
        } else toast.error(res?.error || 'Failed')
      } catch (e) { toast.error(e.message) }
    },
  },
})

// ===== Prescription Store =====
export const usePrescriptionStore = defineStore('prescriptions', {
  state: () => ({ list: [], loading: false }),
  actions: {
    async fetchAll(patient) {
      this.loading = true
      try {
        const res = await api.prescriptionAPI.getAll(patient)
        if (res?.success) this.list = res.data
      } finally { this.loading = false }
    },
    async create(data) {
      const toast = useToast()
      try {
        const res = await api.prescriptionAPI.create(data)
        if (res?.success) {
          await this.fetchAll()
          toast.success('Prescription created!')
          return res
        } else toast.error(res?.error || 'Failed')
      } catch (e) { toast.error(e.message) }
    },
    async updatePayment(prescription, payment_status, amount_paid) {
      const toast = useToast()
      try {
        const res = await api.prescriptionAPI.updatePayment(prescription, payment_status, amount_paid)
        if (res?.success) {
          await this.fetchAll()
          toast.success(res.message || 'Payment updated!')
          return res
        } else toast.error(res?.error || 'Failed')
      } catch (e) { toast.error(e.message) }
    },
  },
})

// ===== Lab Test Store =====
export const useLabTestStore = defineStore('labtests', {
  state: () => ({ 
    list: [], 
    masters: [], 
    current: null,
    stats: null,
    loading: false 
  }),
  getters: {
    totalRevenue: (state) => state.list.reduce((s, t) => s + (Number(t.charges) || 0), 0),
    totalCollected: (state) => state.list.reduce((s, t) => s + (Number(t.amount_paid) || 0), 0),
    totalPending: (state) => state.list.reduce((s, t) => s + (Number(t.pending_amount) || 0), 0),
  },
  actions: {
    async fetchAll(filters = {}) {
      this.loading = true
      try {
        const params = typeof filters === 'string' ? { patient: filters } : filters
        const res = await api.labTestAPI.getAll(params)
        if (res?.success) this.list = res.data
      } finally { this.loading = false }
    },
    async fetchMasters() {
      try {
        const res = await api.labTestAPI.getMasters()
        if (res?.success) this.masters = res.data
      } catch (e) { console.error(e) }
    },
    async fetchStats() {
      try {
        const res = await api.labTestAPI.getStats()
        if (res?.success) this.stats = res.data
      } catch (e) { console.error(e) }
    },
    async create(data) {
      const toast = useToast()
      try {
        const res = await api.labTestAPI.create(data)
        if (res?.success) {
          await this.fetchAll()
          await this.fetchStats()
          toast.success(res.message || 'Lab test ordered!')
          return res
        } else toast.error(res?.error || 'Failed')
      } catch (e) { toast.error(e.message) }
    },
    async updateStatus(lab_test, status, payment_status = null, amount_paid = null) {
      const toast = useToast()
      try {
        const res = await api.labTestAPI.updateStatus(lab_test, status, payment_status, amount_paid)
        if (res?.success) {
          await this.fetchAll()
          toast.success(res.message || 'Status updated!')
          return res
        } else toast.error(res?.error || 'Failed')
      } catch (e) { toast.error(e.message) }
    },
    async cancelTest(lab_test) {
      const toast = useToast()
      try {
        const res = await api.labTestAPI.cancel(lab_test)
        if (res?.success) {
          await this.fetchAll()
          toast.success('Lab test cancelled')
          return res
        } else toast.error(res?.error || 'Failed')
      } catch (e) { toast.error(e.message) }
    },
    async updatePayment(data) {
      const toast = useToast()
      try {
        const res = await api.labTestAPI.updatePayment(data)
        if (res?.success) {
          await this.fetchAll()
          await this.fetchStats()
          toast.success(res.message || 'Payment updated!')
          return res
        } else toast.error(res?.error || 'Failed')
      } catch (e) { toast.error(e.message) }
    },
  },
})

// ===== Billing Store =====
export const useBillingStore = defineStore('billing', {
  state: () => ({ 
    list: [], 
    current: null, 
    unbilledEncounters: [],
    stats: null,
    loading: false 
  }),
  getters: {
    totalRevenue: (state) => state.list.reduce((s, b) => s + (b.total_amount || 0), 0),
    totalCollected: (state) => state.list.reduce((s, b) => s + (b.amount_paid || 0), 0),
    totalPending: (state) => state.list.reduce((s, b) => s + (b.pending_amount || 0), 0),
    paidCount: (state) => state.list.filter(b => b.payment_status === 'Paid').length,
    partialCount: (state) => state.list.filter(b => b.payment_status === 'Partial Payment').length,
    unpaidCount: (state) => state.list.filter(b => b.payment_status === 'Unpaid').length,
  },
  actions: {
    async fetchAll() {
      this.loading = true
      try {
        const res = await api.billingAPI.getAll()
        if (res?.success) this.list = res.data
      } finally { this.loading = false }
    },
    async fetchDetails(id) {
      this.loading = true
      try {
        const res = await api.billingAPI.getDetails(id)
        if (res?.success) this.current = res.data
        return res
      } finally { this.loading = false }
    },
    async fetchUnbilled() {
      try {
        const res = await api.billingAPI.getUnbilledEncounters()
        if (res?.success) this.unbilledEncounters = res.data
      } catch (e) { console.error(e) }
    },
    async fetchStats() {
      try {
        const res = await api.billingAPI.getStats()
        if (res?.success) this.stats = res.data
      } catch (e) { console.error(e) }
    },
    async addPayment(data) {
      const toast = useToast()
      try {
        const res = await api.billingAPI.addPayment(data)
        if (res?.success) {
          toast.success('Payment recorded!')
          await this.fetchAll()
          await this.fetchStats()
          return res
        } else toast.error(res?.error || 'Failed')
      } catch (e) { toast.error(e.message) }
    },
    async generateBill(encounter, other_charges = 0, discount = 0) {
      const toast = useToast()
      try {
        const res = await api.billingAPI.generateBill(encounter, other_charges, discount)
        if (res?.success) {
          toast.success(`Bill generated: ₹${res.data.total_amount}`)
          await this.fetchAll()
          await this.fetchUnbilled()
          await this.fetchStats()
          return res
        } else {
          toast.error(res?.error || 'Failed')
        }
      } catch (e) { toast.error(e.message) }
    },
  },
})

// ===== Dashboard Store =====
export const useDashboardStore = defineStore('dashboard', {
  state: () => ({ metrics: null, loading: false }),
  actions: {
    async fetchMetrics() {
      this.loading = true
      try {
        const res = await api.dashboardAPI.getMetrics()
        if (res?.success) this.metrics = res.data
      } finally { this.loading = false }
    },
  },
})

// ===== Consultation Store =====
export const useConsultationStore = defineStore('consultation', {
  state: () => ({
    doctors: [],
    appointments: [],
    currentData: null,
    selectedDoctor: null,
    loading: false,
  }),
  actions: {
    async fetchDoctors() {
      this.loading = true
      try {
        const res = await api.consultationAPI.getDoctors()
        if (res?.success) this.doctors = res.data
      } finally { this.loading = false }
    },
    async fetchAppointments(doctorId, status = 'Scheduled') {
      this.loading = true
      try {
        const res = await api.consultationAPI.getAppointments(doctorId, status)
        if (res?.success) this.appointments = res.data
      } finally { this.loading = false }
    },
    async fetchConsultationData(appointmentId) {
      this.loading = true
      try {
        const res = await api.consultationAPI.getConsultationData(appointmentId)
        if (res?.success) this.currentData = res.data
        return res
      } finally { this.loading = false }
    },
    async completeConsultation(data) {
      const toast = useToast()
      try {
        const res = await api.consultationAPI.complete(data)
        if (res?.success) {
          toast.success('Consultation completed!')
          return res
        } else {
          toast.error(res?.error || 'Failed')
        }
      } catch (e) { toast.error(e.message) }
    },
  },
})
