<template>
  <div class="space-y-6 fade-in">
    <!-- ─────────── Header ─────────── -->
    <div class="flex justify-between items-end pb-4 border-b border-slate-200 dark:border-slate-700">
      <div>
        <h2 class="text-xl font-bold text-slate-900 dark:text-slate-100 tracking-tight">Appointments</h2>
        <p class="text-sm text-slate-500 dark:text-slate-400 mt-0.5">View and manage all patient appointments</p>
      </div>

      <!-- No Show pill — past-dated appointments still marked Scheduled -->
      <button
        v-if="overdueCount > 0"
        @click="activeFilter = activeFilter === 'overdue' ? 'all' : 'overdue'"
        :class="['group flex items-center gap-2 px-3.5 py-2 rounded-lg text-xs font-bold transition-all flex-shrink-0 border',
          activeFilter === 'overdue'
            ? 'bg-gradient-to-r from-red-500 to-rose-600 border-red-600 text-white shadow-md shadow-red-300/50 dark:shadow-red-900/40'
            : 'bg-gradient-to-r from-red-50 to-rose-50 dark:from-red-950/50 dark:to-rose-950/40 border-red-300 dark:border-red-700/60 text-red-700 dark:text-red-300 hover:from-red-100 hover:to-rose-100 dark:hover:from-red-900/40 dark:hover:to-rose-900/40 hover:shadow-sm hover:shadow-red-200/40']"
        :title="`${overdueCount} appointments past their date but still marked Scheduled — likely no-show, click to review`"
      >
        <AlertCircle :class="['w-3.5 h-3.5 transition-transform', activeFilter === 'overdue' ? '' : 'group-hover:scale-110']" />
        <span class="tabular-nums">{{ overdueCount }}</span>
        <span class="hidden sm:inline">No Show</span>
      </button>
    </div>

    <!-- ─────────── Filter Cards (UNCHANGED — already polished) ─────────── -->
    <div class="grid grid-cols-5 gap-3">
      <!-- Today -->
      <button @click="activeFilter = 'today'"
        :class="['bg-white dark:bg-slate-900 border rounded-lg p-4 text-left transition-all',
          activeFilter === 'today'
            ? 'border-blue-600 shadow-sm'
            : 'border-slate-200 dark:border-slate-700 hover:border-blue-300 dark:hover:border-blue-700']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'today' ? 'text-blue-700 dark:text-blue-300' : 'text-slate-500 dark:text-slate-400']">Today</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm transition-colors',
            activeFilter === 'today' ? 'bg-blue-600 text-white' : 'bg-blue-50 dark:bg-blue-950/50 text-blue-600 dark:text-blue-300']">
            <CalendarClock class="w-4 h-4" />
          </div>
        </div>
        <p :class="['text-3xl font-bold mt-2',
          activeFilter === 'today' ? 'text-blue-700 dark:text-blue-300' : 'text-slate-700 dark:text-slate-200']">
          {{ todayCount }}
        </p>
        <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-1">Today's visits</p>
      </button>

      <!-- Total -->
      <button @click="activeFilter = 'all'"
        :class="['bg-white dark:bg-slate-900 border rounded-lg p-4 text-left transition-all',
          activeFilter === 'all'
            ? 'border-violet-600 shadow-sm'
            : 'border-slate-200 dark:border-slate-700 hover:border-violet-300 dark:hover:border-violet-700']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'all' ? 'text-violet-700 dark:text-violet-300' : 'text-slate-500 dark:text-slate-400']">Total</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center transition-colors',
            activeFilter === 'all' ? 'bg-violet-600 text-white shadow-sm shadow-violet-300/40 dark:shadow-violet-900/40' : 'bg-violet-50 dark:bg-violet-950/50 text-violet-600 dark:text-violet-300']">
            <CalendarDays class="w-4 h-4" />
          </div>
        </div>
        <p :class="['text-3xl font-bold mt-2',
          activeFilter === 'all' ? 'text-violet-700 dark:text-violet-300' : 'text-slate-700 dark:text-slate-200']">
          {{ appointmentStore.list.length }}
        </p>
        <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-1">All appointments</p>
      </button>

      <!-- Scheduled -->
      <button @click="activeFilter = 'Scheduled'"
        :class="['bg-white dark:bg-slate-900 border rounded-lg p-4 text-left transition-all',
          activeFilter === 'Scheduled'
            ? 'border-blue-600 shadow-sm'
            : 'border-slate-200 dark:border-slate-700 hover:border-blue-300 dark:hover:border-blue-700']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'Scheduled' ? 'text-blue-700 dark:text-blue-300' : 'text-slate-500 dark:text-slate-400']">Scheduled</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center transition-colors',
            activeFilter === 'Scheduled' ? 'bg-blue-600 text-white' : 'bg-blue-50 dark:bg-blue-950/50 text-blue-600 dark:text-blue-300']">
            <CalendarPlus class="w-4 h-4" />
          </div>
        </div>
        <p :class="['text-3xl font-bold mt-2',
          activeFilter === 'Scheduled' ? 'text-blue-700 dark:text-blue-300' : 'text-slate-700 dark:text-slate-200']">
          {{ countByStatus('Scheduled') }}
        </p>
        <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-1">Upcoming visits</p>
      </button>

      <!-- Completed -->
      <button @click="activeFilter = 'Completed'"
        :class="['bg-white dark:bg-slate-900 border rounded-lg p-4 text-left transition-all',
          activeFilter === 'Completed'
            ? 'border-emerald-600 shadow-sm'
            : 'border-slate-200 dark:border-slate-700 hover:border-emerald-300 dark:hover:border-emerald-700']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'Completed' ? 'text-emerald-700 dark:text-emerald-300' : 'text-slate-500 dark:text-slate-400']">Completed</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center transition-colors',
            activeFilter === 'Completed' ? 'bg-emerald-600 text-white' : 'bg-emerald-50 dark:bg-emerald-950/50 text-emerald-600 dark:text-emerald-300']">
            <CheckCircle2 class="w-4 h-4" />
          </div>
        </div>
        <p :class="['text-3xl font-bold mt-2',
          activeFilter === 'Completed' ? 'text-emerald-700 dark:text-emerald-300' : 'text-slate-700 dark:text-slate-200']">
          {{ countByStatus('Completed') }}
        </p>
        <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-1">Finished visits</p>
      </button>

      <!-- Cancelled -->
      <button @click="activeFilter = 'Cancelled'"
        :class="['bg-white dark:bg-slate-900 border rounded-lg p-4 text-left transition-all',
          activeFilter === 'Cancelled'
            ? 'border-red-600 shadow-sm'
            : 'border-slate-200 dark:border-slate-700 hover:border-red-300 dark:hover:border-red-700']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'Cancelled' ? 'text-red-700 dark:text-red-300' : 'text-slate-500 dark:text-slate-400']">Cancelled</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center transition-colors',
            activeFilter === 'Cancelled' ? 'bg-red-600 text-white' : 'bg-red-50 dark:bg-red-950/50 text-red-600 dark:text-red-300']">
            <XCircle class="w-4 h-4" />
          </div>
        </div>
        <p :class="['text-3xl font-bold mt-2',
          activeFilter === 'Cancelled' ? 'text-red-700 dark:text-red-300' : 'text-slate-700 dark:text-slate-200']">
          {{ countByStatus('Cancelled') }}
        </p>
        <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-1">Cancelled visits</p>
      </button>

    </div>

    <!-- ─────────── Filter Indicator ─────────── -->
    <div v-if="activeFilter !== 'all' && activeFilter !== 'today'"
      class="flex items-center gap-2 px-3 py-2 bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 rounded-lg">
      <span class="text-xs text-slate-600 dark:text-slate-300">Filtering by:</span>
      <span :class="['px-2 py-0.5 rounded text-xs font-semibold',
        activeFilter === 'Scheduled' ? 'bg-blue-100 dark:bg-blue-950/50 text-blue-700 dark:text-blue-300' :
        activeFilter === 'Completed' ? 'bg-emerald-100 dark:bg-emerald-950/50 text-emerald-700 dark:text-emerald-300' :
        'bg-red-100 dark:bg-red-950/50 text-red-700 dark:text-red-300']">
        {{ activeFilter }}
      </span>
      <button @click="activeFilter = 'all'"
        class="ml-auto text-xs text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 font-medium">
        Clear filter
      </button>
    </div>

    <!-- ─────────── List Card (NEW row-card style) ─────────── -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl overflow-hidden">
      <!-- Card header with title + search -->
      <div class="px-4 py-3 border-b border-slate-200 dark:border-slate-700 flex justify-between items-center">
        <div class="flex items-center gap-2">
          <h3 class="font-bold text-slate-900 dark:text-slate-100 text-sm">
            {{ filterTitle }}
          </h3>
          <span class="bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 text-[10px] px-2 py-0.5 rounded-full font-bold">
            {{ filtered.length }}
          </span>
        </div>
        <div class="relative">
          <input
            v-model="search"
            type="text"
            placeholder="Search patient, doctor, reason..."
            class="pl-8 pr-3 py-1.5 text-xs border border-slate-300 dark:border-slate-700 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500 w-64 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100"
          />
          <Search class="w-3.5 h-3.5 absolute left-2.5 top-1/2 -translate-y-1/2 text-slate-400" />
        </div>
      </div>

      <!-- Loading -->
      <div v-if="appointmentStore.loading" class="p-12 text-center">
        <div class="w-6 h-6 border-2 border-slate-300 border-t-slate-700 dark:border-slate-700 dark:border-t-slate-300 rounded-full animate-spin mx-auto"></div>
      </div>

      <!-- Empty -->
      <div v-else-if="filtered.length === 0" class="p-12 text-center">
        <CalendarDays class="w-10 h-10 mx-auto mb-2 text-slate-300 dark:text-slate-600" />
        <p class="text-sm font-semibold text-slate-700 dark:text-slate-200">No appointments found</p>
        <p class="text-xs text-slate-500 dark:text-slate-400 mt-1">
          {{ search ? 'Try a different search term' : 'No data for the selected filter' }}
        </p>
      </div>

      <!-- Row cards -->
      <div v-else class="divide-y divide-slate-100 dark:divide-slate-800">
        <div
          v-for="apt in paginated"
          :key="apt.name"
          class="px-4 py-3 hover:bg-slate-50 dark:hover:bg-slate-800/60 transition-colors flex items-center gap-3"
        >
          <!-- Patient Avatar -->
          <div :class="['w-10 h-10 rounded-md flex items-center justify-center text-white text-sm font-bold flex-shrink-0 shadow-sm', avatarGradient(apt.patient_name)]">
            {{ initial(apt.patient_name) }}
          </div>

          <!-- Primary block -->
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-2 flex-wrap">
              <p class="font-semibold text-slate-900 dark:text-slate-100 text-sm truncate">
                {{ apt.patient_name }}
              </p>
              <span class="text-[10px] text-slate-400 dark:text-slate-500 font-mono">
                {{ apt.name }}
              </span>
            </div>
            <div class="flex items-center gap-2 text-[11px] text-slate-500 dark:text-slate-400 mt-0.5 flex-wrap">
              <span class="inline-flex items-center gap-1">
                <Stethoscope class="w-3 h-3" /> {{ apt.doctor_name || '—' }}
              </span>
              <span class="text-slate-300 dark:text-slate-600">•</span>
              <span class="inline-flex items-center gap-1">
                <Calendar class="w-3 h-3" /> {{ formatDate(apt.appointment_date) }}
              </span>
            </div>
          </div>

          <!-- Time pill -->
          <div class="hidden md:flex flex-shrink-0">
            <span class="inline-flex items-center gap-1 px-2 py-1 bg-blue-50 dark:bg-blue-950/40 text-blue-700 dark:text-blue-300 rounded text-[11px] font-semibold">
              <Clock class="w-3 h-3" /> {{ formatTime(apt.appointment_time) }}
            </span>
          </div>

          <!-- Reason -->
          <div class="hidden lg:flex flex-shrink-0 w-48 min-w-0">
            <p class="text-[11px] text-slate-600 dark:text-slate-300 truncate" :title="apt.reason || ''">
              {{ apt.reason || '—' }}
            </p>
          </div>

          <!-- Status -->
          <div class="flex-shrink-0">
            <StatusBadge :status="apt.status" />
          </div>

          <!-- Action -->
          <div class="flex-shrink-0 w-20 text-right">
            <button v-if="apt.status === 'Scheduled'"
              @click="markStatus(apt, 'Cancelled')"
              class="px-2 py-1 text-[11px] font-semibold text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-950/40 rounded transition-colors inline-flex items-center gap-1">
              <XCircle class="w-3 h-3" /> Cancel
            </button>
            <span v-else class="text-[11px] text-slate-400 dark:text-slate-500">—</span>
          </div>
        </div>
      </div>

      <!-- Pagination -->
      <div v-if="filtered.length > 0"
        class="px-4 py-3 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
        <span>Showing {{ pageStart }} - {{ pageEnd }} of {{ filtered.length }}</span>
        <div class="flex items-center gap-2">
          <button @click="prevPage" :disabled="page === 1"
            class="inline-flex items-center gap-1 px-2.5 py-1 border border-slate-200 dark:border-slate-700 rounded-md text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800/60 disabled:opacity-40 disabled:cursor-not-allowed">
            <ChevronLeft class="w-3.5 h-3.5" /> Prev
          </button>
          <span class="font-semibold text-slate-700 dark:text-slate-200">
            Page {{ page }} of {{ totalPages }}
          </span>
          <button @click="nextPage" :disabled="page >= totalPages"
            class="inline-flex items-center gap-1 px-2.5 py-1 border border-slate-200 dark:border-slate-700 rounded-md text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800/60 disabled:opacity-40 disabled:cursor-not-allowed">
            Next <ChevronRight class="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useAppointmentStore, usePatientStore, useDoctorStore, useDepartmentStore } from '@/stores'
import StatusBadge from '@/components/common/StatusBadge.vue'
import dayjs from 'dayjs'
import { CalendarClock, CalendarDays, CalendarPlus, CheckCircle2, XCircle,
  Search, Stethoscope, Calendar, Clock, ChevronLeft, ChevronRight, AlertTriangle, AlertCircle } from 'lucide-vue-next'

const appointmentStore = useAppointmentStore()
const patientStore = usePatientStore()
const doctorStore = useDoctorStore()
const departmentStore = useDepartmentStore()

// ── UI state ──
const activeFilter = ref('today')
const search = ref('')
const page = ref(1)
const PAGE_SIZE = 10

// ── Derived ──
const filterTitle = computed(() => {
  if (activeFilter.value === 'today') return "Today's Appointments"
  if (activeFilter.value === 'all')   return 'All Appointments'
  return `${activeFilter.value} Appointments`
})

const filtered = computed(() => {
  let list = appointmentStore.list || []
  const today = dayjs().format('YYYY-MM-DD')

  if (activeFilter.value === 'today') {
    list = list.filter(a => a.appointment_date === today)
  } else if (activeFilter.value === 'Scheduled') {
    // ✅ Only truly upcoming: scheduled AND date >= today
    list = list.filter(a => a.status === 'Scheduled' && a.appointment_date >= today)
  } else if (activeFilter.value === 'overdue') {
    // ⚠️ Past appointments still marked Scheduled = needs admin attention
    list = list.filter(a => a.status === 'Scheduled' && a.appointment_date < today)
  } else if (activeFilter.value !== 'all') {
    list = list.filter(a => a.status === activeFilter.value)
  }

  if (search.value) {
    const q = search.value.toLowerCase()
    list = list.filter(a =>
      (a.patient_name || '').toLowerCase().includes(q) ||
      (a.doctor_name  || '').toLowerCase().includes(q) ||
      (a.reason       || '').toLowerCase().includes(q) ||
      (a.name         || '').toLowerCase().includes(q)
    )
  }
  return list
})

const totalPages = computed(() => Math.max(1, Math.ceil(filtered.value.length / PAGE_SIZE)))
const pageStart = computed(() => filtered.value.length === 0 ? 0 : (page.value - 1) * PAGE_SIZE + 1)
const pageEnd = computed(() => Math.min(page.value * PAGE_SIZE, filtered.value.length))
const paginated = computed(() => {
  const start = (page.value - 1) * PAGE_SIZE
  return filtered.value.slice(start, start + PAGE_SIZE)
})

watch([search, activeFilter], () => { page.value = 1 })
watch(filtered, () => { if (page.value > totalPages.value) page.value = totalPages.value })

const todayCount = computed(() => {
  const today = dayjs().format('YYYY-MM-DD')
  return (appointmentStore.list || []).filter(a => a.appointment_date === today).length
})
const countByStatus = (status) => {
  // For 'Scheduled', exclude past dates (those are 'overdue')
  if (status === 'Scheduled') {
    const today = dayjs().format('YYYY-MM-DD')
    return (appointmentStore.list || []).filter(a => a.status === 'Scheduled' && a.appointment_date >= today).length
  }
  return (appointmentStore.list || []).filter(a => a.status === status).length
}

// Overdue: scheduled but date < today (likely missed / no-show)
const overdueCount = computed(() => {
  const today = dayjs().format('YYYY-MM-DD')
  return (appointmentStore.list || []).filter(a => a.status === 'Scheduled' && a.appointment_date < today).length
})

// ── Visual helpers ──
const initial = (name) => (name || '?').trim().charAt(0).toUpperCase()

const AVATAR_GRADIENTS = [
  'bg-gradient-to-br from-blue-500 to-indigo-600',
  'bg-gradient-to-br from-emerald-500 to-teal-600',
  'bg-gradient-to-br from-violet-500 to-purple-600',
  'bg-gradient-to-br from-pink-500 to-rose-600',
  'bg-gradient-to-br from-amber-500 to-orange-600',
  'bg-gradient-to-br from-cyan-500 to-sky-600',
  'bg-gradient-to-br from-fuchsia-500 to-pink-600',
  'bg-gradient-to-br from-lime-500 to-green-600',
]
const avatarGradient = (name) => {
  const idx = ((name || '?').charCodeAt(0) || 0) % AVATAR_GRADIENTS.length
  return AVATAR_GRADIENTS[idx]
}

const formatDate = (d) => d ? dayjs(d).format('DD MMM YYYY') : '—'
const formatTime = (t) => {
  if (!t) return '—'
  // Accept "HH:MM:SS" or "HH:MM"
  const parts = String(t).split(':')
  const h = parseInt(parts[0] || '0', 10)
  const m = parts[1] || '00'
  if (Number.isNaN(h)) return t
  const period = h >= 12 ? 'PM' : 'AM'
  const dh = h > 12 ? h - 12 : (h === 0 ? 12 : h)
  return `${dh}:${m} ${period}`
}

// ── Actions ──
const markStatus = async (row, status) => {
  if (status === 'Cancelled') {
    const ok = window.confirm(
      `Cancel appointment for ${row.patient_name}?\n\nThis will free up the time slot for other patients.`
    )
    if (!ok) return
  }
  const res = await appointmentStore.updateStatus(row.name, status)
  if (res) await appointmentStore.fetchAll()
}

const prevPage = () => { if (page.value > 1) page.value-- }
const nextPage = () => { if (page.value < totalPages.value) page.value++ }

onMounted(async () => {
  await Promise.all([
    appointmentStore.fetchAll(),
    patientStore.fetchAll(),
    doctorStore.fetchAll(),
    departmentStore.fetchAll(),
  ])
})
</script>
