<template>
  <div class="flex h-screen overflow-hidden bg-gray-100">
    <!-- Sidebar -->
    <aside :class="['flex flex-col bg-gradient-to-b from-slate-900 to-slate-800 text-white transition-all duration-300 flex-shrink-0', sidebarOpen ? 'w-64' : 'w-20']">
      <!-- Logo -->
      <div class="flex items-center h-16 px-4 border-b border-slate-700">
        <div class="flex items-center space-x-3 flex-1">
          <div class="w-9 h-9 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-lg flex items-center justify-center flex-shrink-0 shadow-lg">
            <span class="text-white font-bold">H</span>
          </div>
          <div v-if="sidebarOpen" class="overflow-hidden">
            <h1 class="font-bold text-sm text-white truncate">Star Hospital</h1>
            <p class="text-xs text-slate-400 truncate">Healthcare</p>
          </div>
        </div>
      </div>

      <!-- Navigation -->
      <nav class="flex-1 overflow-y-auto py-4 px-3 space-y-1">
        <router-link v-for="item in navItems" :key="item.path" :to="item.path"
          class="flex items-center px-3 py-2.5 rounded-lg text-sm font-medium text-slate-300 hover:bg-slate-700/50 hover:text-white transition-all group relative"
          :class="{ 'bg-blue-600 text-white shadow-lg shadow-blue-600/20': $route.path === item.path }">
          <component :is="ICONS[item.icon]" class="w-5 h-5 flex-shrink-0" />
          <span v-if="sidebarOpen" class="ml-3 truncate">{{ item.label }}</span>
          <span v-if="!sidebarOpen" class="absolute left-full ml-2 px-2 py-1 bg-slate-900 text-white text-xs rounded opacity-0 group-hover:opacity-100 whitespace-nowrap z-50 pointer-events-none">
            {{ item.label }}
          </span>
        </router-link>
      </nav>

      <!-- Toggle -->
      <button @click="uiStore.toggleSidebar()" class="m-3 p-2 rounded-lg bg-slate-700 hover:bg-slate-600 transition-colors">
        <span class="text-base" :title="sidebarOpen ? 'Collapse sidebar' : 'Expand sidebar'">{{ sidebarOpen ? '◀' : '▶' }}</span>
      </button>
    </aside>

    <!-- Main Content -->
    <div class="flex-1 flex flex-col overflow-hidden">
      <!-- Top Bar -->
      <header class="bg-white border-b border-gray-200 h-16 flex items-center px-6 shadow-sm">
        <div>
          <h2 class="text-lg font-bold text-gray-800">{{ $route.meta.title }}</h2>
          <p class="text-xs text-gray-500">{{ currentDate }}</p>
        </div>
        <div class="ml-auto flex items-center space-x-4">
          <!-- Quick Search -->
          <div class="relative" v-click-outside="closeSearch">
            <input 
              v-model="search" 
              @focus="showResults = true"
              @input="performSearch"
              type="text" 
              placeholder="Search patients, doctors, bills..." 
              class="pl-9 pr-4 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 w-72 bg-gray-50" />
            <svg class="w-4 h-4 text-gray-400 absolute left-3 top-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>

            <!-- Search Results Dropdown -->
            <div v-if="showResults && search.length > 0" 
              class="absolute top-full mt-2 right-0 w-96 bg-white border border-slate-200 rounded-xl shadow-2xl overflow-hidden z-50 max-h-[500px] overflow-y-auto">
              <div v-if="searching" class="p-8 text-center">
                <div class="w-5 h-5 border-2 border-slate-300 border-t-slate-700 rounded-full animate-spin mx-auto"></div>
                <p class="text-xs text-slate-500 mt-2">Searching...</p>
              </div>

              <div v-else-if="!hasResults" class="p-8 text-center">
                <div class="text-3xl mb-2">🔍</div>
                <p class="text-sm font-semibold text-slate-700">No results found</p>
                <p class="text-[11px] text-slate-500 mt-1">Try a different search term</p>
              </div>

              <div v-else class="divide-y divide-slate-100">
                <div v-if="results.patients.length > 0">
                  <div class="px-4 py-2 bg-slate-50 border-b border-slate-200 flex items-center justify-between">
                    <span class="text-[10px] font-bold text-slate-500 uppercase tracking-wider">👥 Patients</span>
                    <span class="text-[10px] text-slate-400">{{ results.patients.length }}</span>
                  </div>
                  <button v-for="p in results.patients.slice(0, 3)" :key="p.name"
                    @click="goTo(`/patients/${p.name}`)"
                    class="w-full flex items-center gap-3 px-4 py-2.5 hover:bg-blue-50 transition-colors text-left">
                    <div class="w-8 h-8 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-md flex items-center justify-center text-white text-xs font-bold flex-shrink-0">
                      {{ p.patient_name?.[0] }}
                    </div>
                    <div class="flex-1 min-w-0">
                      <p class="font-semibold text-sm text-slate-800 truncate">{{ p.patient_name }}</p>
                      <p class="text-[11px] text-slate-500 truncate">{{ p.name }} • {{ p.phone }}</p>
                    </div>
                    <span class="text-xs text-slate-400">→</span>
                  </button>
                </div>

                <div v-if="results.doctors.length > 0">
                  <div class="px-4 py-2 bg-slate-50 border-b border-slate-200 flex items-center justify-between">
                    <span class="text-[10px] font-bold text-slate-500 uppercase tracking-wider">👨‍⚕️ Doctors</span>
                    <span class="text-[10px] text-slate-400">{{ results.doctors.length }}</span>
                  </div>
                  <button v-for="d in results.doctors.slice(0, 3)" :key="d.name"
                    @click="goTo(`/doctors`)"
                    class="w-full flex items-center gap-3 px-4 py-2.5 hover:bg-emerald-50 transition-colors text-left">
                    <div class="w-8 h-8 bg-gradient-to-br from-emerald-500 to-green-600 rounded-md flex items-center justify-center text-white text-xs font-bold flex-shrink-0">
                      {{ d.doctor_name?.replace('Dr. ', '')[0] }}
                    </div>
                    <div class="flex-1 min-w-0">
                      <p class="font-semibold text-sm text-slate-800 truncate">{{ d.doctor_name }}</p>
                      <p class="text-[11px] text-slate-500 truncate">{{ d.specialization }} • {{ d.department }}</p>
                    </div>
                    <span class="text-xs text-slate-400">→</span>
                  </button>
                </div>

                <div v-if="results.appointments.length > 0">
                  <div class="px-4 py-2 bg-slate-50 border-b border-slate-200 flex items-center justify-between">
                    <span class="text-[10px] font-bold text-slate-500 uppercase tracking-wider">📅 Appointments</span>
                    <span class="text-[10px] text-slate-400">{{ results.appointments.length }}</span>
                  </div>
                  <button v-for="a in results.appointments.slice(0, 3)" :key="a.name"
                    @click="goTo(`/appointments`)"
                    class="w-full flex items-center gap-3 px-4 py-2.5 hover:bg-purple-50 transition-colors text-left">
                    <div class="w-8 h-8 bg-purple-100 rounded-md flex items-center justify-center text-sm flex-shrink-0">📅</div>
                    <div class="flex-1 min-w-0">
                      <p class="font-semibold text-sm text-slate-800 truncate">{{ a.patient_name }}</p>
                      <p class="text-[11px] text-slate-500 truncate">{{ a.name }} • {{ formatDate(a.appointment_date) }}</p>
                    </div>
                    <span :class="['text-[9px] px-1.5 py-0.5 rounded font-semibold',
                      a.status === 'Completed' ? 'bg-emerald-100 text-emerald-700' :
                      a.status === 'Scheduled' ? 'bg-blue-100 text-blue-700' :
                      'bg-slate-100 text-slate-700']">
                      {{ a.status }}
                    </span>
                  </button>
                </div>

                <div v-if="results.billings.length > 0">
                  <div class="px-4 py-2 bg-slate-50 border-b border-slate-200 flex items-center justify-between">
                    <span class="text-[10px] font-bold text-slate-500 uppercase tracking-wider">💰 Bills</span>
                    <span class="text-[10px] text-slate-400">{{ results.billings.length }}</span>
                  </div>
                  <button v-for="b in results.billings.slice(0, 3)" :key="b.name"
                    @click="goTo(`/billing/${b.name}`)"
                    class="w-full flex items-center gap-3 px-4 py-2.5 hover:bg-amber-50 transition-colors text-left">
                    <div class="w-8 h-8 bg-amber-100 rounded-md flex items-center justify-center text-sm flex-shrink-0">💰</div>
                    <div class="flex-1 min-w-0">
                      <p class="font-semibold text-sm text-slate-800 truncate">{{ b.patient_name }}</p>
                      <p class="text-[11px] text-slate-500 truncate">{{ b.name }} • ₹{{ formatNum(b.total_amount) }}</p>
                    </div>
                    <span :class="['text-[9px] px-1.5 py-0.5 rounded font-semibold',
                      b.payment_status === 'Paid' ? 'bg-emerald-100 text-emerald-700' :
                      b.payment_status === 'Partial Payment' ? 'bg-amber-100 text-amber-700' :
                      'bg-red-100 text-red-700']">
                      {{ b.payment_status }}
                    </span>
                  </button>
                </div>

                <div v-if="results.medicines.length > 0">
                  <div class="px-4 py-2 bg-slate-50 border-b border-slate-200 flex items-center justify-between">
                    <span class="text-[10px] font-bold text-slate-500 uppercase tracking-wider">💊 Medicines</span>
                    <span class="text-[10px] text-slate-400">{{ results.medicines.length }}</span>
                  </div>
                  <button v-for="m in results.medicines.slice(0, 3)" :key="m.name"
                    @click="goTo(`/medicines`)"
                    class="w-full flex items-center gap-3 px-4 py-2.5 hover:bg-purple-50 transition-colors text-left">
                    <div class="w-8 h-8 bg-purple-100 rounded-md flex items-center justify-center text-sm flex-shrink-0">💊</div>
                    <div class="flex-1 min-w-0">
                      <p class="font-semibold text-sm text-slate-800 truncate">{{ m.medicine_name }}</p>
                      <p class="text-[11px] text-slate-500 truncate">{{ m.medicine_type }} • Stock: {{ m.stock_quantity }}</p>
                    </div>
                    <span class="text-xs font-bold text-purple-600">₹{{ m.unit_price }}</span>
                  </button>
                </div>

                <div class="px-4 py-2 bg-slate-50 flex items-center justify-between">
                  <span class="text-[10px] text-slate-500">Press Esc to close</span>
                  <span class="text-[10px] text-slate-500">{{ totalResults }} results</span>
                </div>
              </div>
            </div>
          </div>
          <!-- User Avatar -->
          <div class="flex items-center space-x-3 pl-4 border-l border-gray-200">
            <div class="w-9 h-9 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-full flex items-center justify-center">
              <span class="text-white font-medium text-sm">A</span>
            </div>
            <div class="hidden md:block">
              <p class="text-sm font-medium text-gray-800">{{ authStore.userName }}</p>
              <p class="text-xs text-gray-500">{{ authStore.role }}</p>
            </div>
            <button @click="handleLogout" title="Logout"
              class="ml-2 p-1.5 rounded-md hover:bg-red-50 text-slate-400 hover:text-red-600 transition-colors">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
              </svg>
            </button>
          </div>
        </div>
      </header>

      <main class="flex-1 overflow-y-auto p-6">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import {
  HomeIcon,
  UserGroupIcon,
  IdentificationIcon,
  BuildingOffice2Icon,
  ChatBubbleLeftRightIcon,
  CalendarDaysIcon,
  ClipboardDocumentListIcon,
  DocumentTextIcon,
  BeakerIcon,
  CubeIcon,
  BanknotesIcon,
  Cog6ToothIcon,
  SparklesIcon,
} from '@heroicons/vue/24/outline'

// Maps the string in navItems[].icon to the actual component.
const ICONS = {
  HomeIcon, UserGroupIcon, IdentificationIcon, BuildingOffice2Icon,
  ChatBubbleLeftRightIcon, CalendarDaysIcon, ClipboardDocumentListIcon,
  DocumentTextIcon, BeakerIcon, CubeIcon, BanknotesIcon, Cog6ToothIcon,
  SparklesIcon,
}

import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUIStore, usePatientStore, useDoctorStore, useAppointmentStore, useBillingStore, useMedicineStore } from '@/stores'
import { useAuthStore } from '@/stores/auth'
import { useThemeStore } from '@/stores/theme'
import dayjs from 'dayjs'

const router = useRouter()
const authStore = useAuthStore()
const uiStore = useUIStore()
const themeStore = useThemeStore()
const patientStore = usePatientStore()
const doctorStore = useDoctorStore()
const appointmentStore = useAppointmentStore()
const billingStore = useBillingStore()
const medicineStore = useMedicineStore()

const search = ref('')
const showResults = ref(false)
const searching = ref(false)
const sidebarOpen = computed(() => uiStore.sidebarOpen)
const currentDate = computed(() => dayjs().format('dddd, MMMM D, YYYY'))

const results = ref({
  patients: [],
  doctors: [],
  appointments: [],
  billings: [],
  medicines: [],
})

const hasResults = computed(() => 
  results.value.patients.length > 0 ||
  results.value.doctors.length > 0 ||
  results.value.appointments.length > 0 ||
  results.value.billings.length > 0 ||
  results.value.medicines.length > 0
)

const totalResults = computed(() =>
  results.value.patients.length +
  results.value.doctors.length +
  results.value.appointments.length +
  results.value.billings.length +
  results.value.medicines.length
)

const formatDate = (d) => dayjs(d).format('DD MMM')
const formatNum = (n) => Number(n || 0).toLocaleString('en-IN')

let searchTimeout = null
const performSearch = () => {
  clearTimeout(searchTimeout)
  if (!search.value || search.value.length < 1) {
    results.value = { patients: [], doctors: [], appointments: [], billings: [], medicines: [] }
    return
  }
  
  searching.value = true
  searchTimeout = setTimeout(() => {
    const q = search.value.toLowerCase()
    results.value = {
      patients: (patientStore.list || []).filter(p => 
        (p.patient_name || '').toLowerCase().includes(q) ||
        (p.phone || '').toLowerCase().includes(q) ||
        (p.email || '').toLowerCase().includes(q) ||
        (p.name || '').toLowerCase().includes(q)
      ),
      doctors: (doctorStore.list || []).filter(d => 
        (d.doctor_name || '').toLowerCase().includes(q) ||
        (d.specialization || '').toLowerCase().includes(q) ||
        (d.department || '').toLowerCase().includes(q) ||
        (d.name || '').toLowerCase().includes(q)
      ),
      appointments: (appointmentStore.list || []).filter(a => 
        (a.patient_name || '').toLowerCase().includes(q) ||
        (a.doctor_name || '').toLowerCase().includes(q) ||
        (a.name || '').toLowerCase().includes(q) ||
        (a.reason || '').toLowerCase().includes(q)
      ),
      billings: (billingStore.list || []).filter(b => 
        (b.patient_name || '').toLowerCase().includes(q) ||
        (b.name || '').toLowerCase().includes(q)
      ),
      medicines: (medicineStore.list || []).filter(m => 
        (m.medicine_name || '').toLowerCase().includes(q) ||
        (m.manufacturer || '').toLowerCase().includes(q) ||
        (m.medicine_type || '').toLowerCase().includes(q)
      ),
    }
    searching.value = false
  }, 200)
}

const goTo = (path) => {
  router.push(path)
  closeSearch()
}

const closeSearch = () => {
  showResults.value = false
  search.value = ''
  results.value = { patients: [], doctors: [], appointments: [], billings: [], medicines: [] }
}
// Click outside directive
const vClickOutside = {
  mounted(el, binding) {
    el._clickOutside = (event) => {
      if (!(el === event.target || el.contains(event.target))) {
        binding.value(event)
      }
    }
    document.addEventListener('click', el._clickOutside)
  },
  unmounted(el) {
    document.removeEventListener('click', el._clickOutside)
  }
}

const handleLogout = async () => {
  if (window.confirm('Are you sure you want to logout?')) {
    await authStore.logout()
    router.push('/login')
  }
}

const handleEsc = (e) => {
  if (e.key === 'Escape') {
    closeSearch()
  }
}

const allNavItems = [
  { label: 'Dashboard',     path: '/',              icon: 'HomeIcon',                 module: 'Dashboard' },
  { label: 'Patients',      path: '/patients',      icon: 'UserGroupIcon',            module: 'Patients' },
  { label: 'Doctors',       path: '/doctors',       icon: 'IdentificationIcon',       module: 'Doctors' },
  { label: 'Departments',   path: '/departments',   icon: 'BuildingOffice2Icon',      module: 'Departments' },
  { label: 'Consultation',  path: '/consultation',  icon: 'ChatBubbleLeftRightIcon',  module: 'Consultation' },
  { label: 'Appointments',  path: '/appointments',  icon: 'CalendarDaysIcon',         module: 'Appointments' },
  { label: 'Encounters',    path: '/encounters',    icon: 'ClipboardDocumentListIcon',module: 'Encounters' },
  { label: 'Prescriptions', path: '/prescriptions', icon: 'DocumentTextIcon',         module: 'Prescriptions' },
  { label: 'Lab Tests',     path: '/lab-tests',     icon: 'BeakerIcon',               module: 'Lab Tests' },
  { label: 'Medicines',     path: '/medicines',     icon: 'CubeIcon',                 module: 'Medicines' },
  { label: 'Billing',       path: '/billing',       icon: 'BanknotesIcon',            module: 'Billing' },
  { label: 'AI Assistant',  path: '/ai-assistant',  icon: 'SparklesIcon',             module: 'AI Assistant' },
  { label: 'Settings',      path: '/settings',      icon: 'Cog6ToothIcon' },
]

// Filter sidebar based on user role
const navItems = computed(() => {
  // Items without a `module` key are visible to all logged-in users (e.g. Settings).
  return allNavItems.filter(item => !item.module || authStore.canAccess(item.module))
})

onMounted(async () => {
  await Promise.all([
    patientStore.fetchAll(),
    doctorStore.fetchAll(),
    appointmentStore.fetchAll(),
    billingStore.fetchAll(),
    medicineStore.fetchAll(),
  ])
  
  document.addEventListener('keydown', handleEsc)
})

onUnmounted(() => {
  document.removeEventListener('keydown', handleEsc)
})
</script>

<style scoped>
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>
