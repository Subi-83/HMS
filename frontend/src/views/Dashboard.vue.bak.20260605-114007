<template>
  <div class="space-y-5 fade-in">
    <!-- Header with Stats Bar -->
    <div class="bg-white border border-slate-200 rounded-xl p-5">
      <div class="flex justify-between items-center">
        <div>
          <div class="flex items-center gap-3 mb-1">
            <h1 class="text-2xl font-bold text-slate-900 tracking-tight">Welcome back, Admin</h1>
            <span class="text-2xl">👋</span>
          </div>
          <p class="text-sm text-slate-500">{{ currentDate }} • {{ currentTime }}</p>
        </div>
        <div class="flex items-center gap-3">
          <div class="text-right">
            <p class="text-[11px] text-slate-500 uppercase tracking-wider font-bold">System Status</p>
            <p class="text-sm font-bold text-emerald-600 flex items-center gap-1.5 justify-end">
              <span class="w-2 h-2 bg-emerald-500 rounded-full animate-pulse"></span>
              All Systems Operational
            </p>
          </div>
          <button @click="refresh" :disabled="loading" 
            class="px-4 py-2 text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800 rounded-md transition-colors flex items-center gap-1.5 disabled:opacity-50">
            <svg :class="['w-3.5 h-3.5', loading && 'animate-spin']" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
            {{ loading ? 'Refreshing...' : 'Refresh' }}
          </button>
        </div>
      </div>
    </div>

    <template v-if="metrics">
      <!-- Revenue Hero Cards -->
      <div class="grid grid-cols-3 gap-4">
        <div class="bg-gradient-to-br from-slate-900 via-blue-900 to-indigo-900 rounded-xl p-5 text-white shadow-lg shadow-blue-900/20 relative overflow-hidden">
          <div class="absolute top-0 right-0 w-32 h-32 bg-blue-500/10 rounded-full -mr-16 -mt-16"></div>
          <div class="relative">
            <div class="flex items-center justify-between mb-3">
              <p class="text-[11px] text-blue-200 uppercase tracking-wider font-bold">Total Revenue</p>
              <div class="w-9 h-9 bg-white/10 backdrop-blur rounded-lg flex items-center justify-center">
                💰
              </div>
            </div>
            <p class="text-3xl font-bold tracking-tight">₹{{ formatNum(metrics.revenue.total_revenue) }}</p>
            <div class="flex items-center gap-2 mt-2">
              <span class="text-[11px] text-blue-200">All time earnings</span>
              <span class="text-[11px] px-1.5 py-0.5 bg-emerald-500/20 text-emerald-300 rounded font-semibold">
                ↑ Active
              </span>
            </div>
          </div>
        </div>

        <div class="bg-white border border-emerald-200 rounded-xl p-5 relative overflow-hidden">
          <div class="absolute top-0 right-0 w-24 h-24 bg-emerald-50 rounded-full -mr-12 -mt-12"></div>
          <div class="relative">
            <div class="flex items-center justify-between mb-3">
              <p class="text-[11px] text-emerald-700 uppercase tracking-wider font-bold">Collected</p>
              <div class="w-9 h-9 bg-emerald-100 rounded-lg flex items-center justify-center text-emerald-700">
                ✓
              </div>
            </div>
            <p class="text-3xl font-bold text-emerald-700 tracking-tight">₹{{ formatNum(metrics.revenue.collected_revenue) }}</p>
            <div class="mt-3">
              <div class="flex justify-between text-[10px] text-slate-600 mb-1">
                <span class="font-semibold">Collection Rate</span>
                <span class="font-bold text-emerald-700">{{ collectionRate }}%</span>
              </div>
              <div class="h-1.5 bg-emerald-100 rounded-full overflow-hidden">
                <div class="h-full bg-gradient-to-r from-emerald-400 to-emerald-600 transition-all duration-1000"
                  :style="{ width: collectionRate + '%' }"></div>
              </div>
            </div>
          </div>
        </div>

        <div class="bg-white border border-amber-200 rounded-xl p-5 relative overflow-hidden">
          <div class="absolute top-0 right-0 w-24 h-24 bg-amber-50 rounded-full -mr-12 -mt-12"></div>
          <div class="relative">
            <div class="flex items-center justify-between mb-3">
              <p class="text-[11px] text-amber-700 uppercase tracking-wider font-bold">Pending</p>
              <div class="w-9 h-9 bg-amber-100 rounded-lg flex items-center justify-center text-amber-700">
                ⏳
              </div>
            </div>
            <p class="text-3xl font-bold text-amber-700 tracking-tight">₹{{ formatNum(metrics.revenue.pending_revenue) }}</p>
            <p class="text-[11px] text-slate-500 mt-2">Outstanding balance to collect</p>
          </div>
        </div>
      </div>

      <!-- Quick Stats Grid -->
      <div class="grid grid-cols-4 gap-3">
        <button v-for="stat in stats" :key="stat.label" 
          @click="$router.push(stat.route)"
          class="bg-white border border-slate-200 hover:border-slate-400 rounded-lg p-4 text-left transition-all hover:shadow-sm group">
          <div class="flex items-center justify-between mb-2">
            <p class="text-[11px] font-bold text-slate-500 uppercase tracking-wider">{{ stat.label }}</p>
            <div :class="['w-7 h-7 rounded-md flex items-center justify-center text-sm group-hover:scale-110 transition-transform', stat.bg]">
              {{ stat.icon }}
            </div>
          </div>
          <p class="text-2xl font-bold text-slate-900">{{ stat.value }}</p>
          <p class="text-[10px] text-slate-400 mt-0.5">{{ stat.desc }}</p>
        </button>
      </div>

      <!-- Charts Row -->
      <div class="grid grid-cols-3 gap-4">
        <!-- Revenue Chart -->
        <div class="col-span-2 bg-white border border-slate-200 rounded-xl overflow-hidden">
          <div class="px-5 py-4 border-b border-slate-100 flex justify-between items-center">
            <div>
              <h3 class="font-bold text-slate-900 text-sm">Revenue Analytics</h3>
              <p class="text-[11px] text-slate-500 mt-0.5">Monthly revenue trends</p>
            </div>
            <div class="flex items-center gap-2 text-[11px]">
              <span class="flex items-center gap-1.5">
                <span class="w-2 h-2 bg-blue-500 rounded-sm"></span>
                <span class="text-slate-600">Revenue</span>
              </span>
              <span class="flex items-center gap-1.5">
                <span class="w-2 h-2 bg-emerald-500 rounded-sm"></span>
                <span class="text-slate-600">Collected</span>
              </span>
            </div>
          </div>
          <div class="p-5">
            <RevenueChart :data="metrics.monthly_revenue" />
          </div>
        </div>

        <!-- Appointment Status -->
        <div class="bg-white border border-slate-200 rounded-xl overflow-hidden">
          <div class="px-5 py-4 border-b border-slate-100">
            <h3 class="font-bold text-slate-900 text-sm">Appointment Status</h3>
            <p class="text-[11px] text-slate-500 mt-0.5">Distribution overview</p>
          </div>
          <div class="p-5">
            <AppointmentChart :data="metrics.appointment_stats" />
          </div>
        </div>
      </div>

      <!-- Today's Activity Bar - Interactive -->
      <div class="bg-white border border-slate-200 rounded-xl p-5">
        <div class="flex justify-between items-center mb-4">
          <div>
            <h3 class="font-bold text-slate-900 text-sm">Today's Activity</h3>
            <p class="text-[11px] text-slate-500 mt-0.5">{{ currentDate }}</p>
          </div>
          <span class="flex items-center gap-1.5 text-[11px] text-emerald-600 font-semibold">
            <span class="w-1.5 h-1.5 bg-emerald-500 rounded-full animate-pulse"></span>
            Live
          </span>
        </div>
        <div class="grid grid-cols-4 gap-4">
          <button @click="$router.push('/appointments')" class="flex items-center gap-3 p-3 bg-blue-50 border border-blue-100 rounded-lg hover:bg-blue-100 hover:border-blue-300 hover:shadow-md transition-all text-left group">
            <div class="w-10 h-10 bg-blue-600 rounded-md flex items-center justify-center text-white text-lg group-hover:scale-110 transition-transform">📅</div>
            <div>
              <p class="text-xl font-bold text-blue-700 leading-tight">{{ metrics.today.appointments }}</p>
              <p class="text-[11px] text-blue-600 font-semibold mt-0.5">Appointments →</p>
            </div>
          </button>
          <button @click="$router.push('/encounters')" class="flex items-center gap-3 p-3 bg-emerald-50 border border-emerald-100 rounded-lg hover:bg-emerald-100 hover:border-emerald-300 hover:shadow-md transition-all text-left group">
            <div class="w-10 h-10 bg-emerald-600 rounded-md flex items-center justify-center text-white text-lg group-hover:scale-110 transition-transform">🩺</div>
            <div>
              <p class="text-xl font-bold text-emerald-700 leading-tight">{{ metrics.today.encounters }}</p>
              <p class="text-[11px] text-emerald-600 font-semibold mt-0.5">Encounters →</p>
            </div>
          </button>
          <button @click="$router.push('/prescriptions')" class="flex items-center gap-3 p-3 bg-purple-50 border border-purple-100 rounded-lg hover:bg-purple-100 hover:border-purple-300 hover:shadow-md transition-all text-left group">
            <div class="w-10 h-10 bg-purple-600 rounded-md flex items-center justify-center text-white text-lg group-hover:scale-110 transition-transform">💊</div>
            <div>
              <p class="text-xl font-bold text-purple-700 leading-tight">{{ pendingPrescriptions }}</p>
              <p class="text-[11px] text-purple-600 font-semibold mt-0.5">Pending Rx →</p>
            </div>
          </button>
          <button @click="$router.push('/lab-tests')" class="flex items-center gap-3 p-3 bg-orange-50 border border-orange-100 rounded-lg hover:bg-orange-100 hover:border-orange-300 hover:shadow-md transition-all text-left group">
            <div class="w-10 h-10 bg-orange-600 rounded-md flex items-center justify-center text-white text-lg group-hover:scale-110 transition-transform">🧪</div>
            <div>
              <p class="text-xl font-bold text-orange-700 leading-tight">{{ pendingLabTests }}</p>
              <p class="text-[11px] text-orange-600 font-semibold mt-0.5">Pending Labs →</p>
            </div>
          </button>
        </div>
      </div>

      <!-- Departments Section -->
      <div class="bg-white border border-slate-200 rounded-xl overflow-hidden">
        <div class="px-5 py-4 border-b border-slate-100 flex justify-between items-center">
          <div>
            <h3 class="font-bold text-slate-900 text-sm">Departments Overview</h3>
            <p class="text-[11px] text-slate-500 mt-0.5">{{ departmentStore.list.length }} active departments</p>
          </div>
          <router-link to="/departments" 
            class="text-[11px] text-blue-600 hover:text-blue-800 font-semibold flex items-center gap-1">
            View All
            <span>→</span>
          </router-link>
        </div>
        <div class="p-5">
          <div v-if="departmentStore.list.length === 0" class="text-center py-8 text-xs text-slate-400">
            No departments yet
          </div>
          <div v-else class="grid grid-cols-4 gap-3">
            <router-link 
              v-for="dept in departmentStore.list.slice(0, 8)" 
              :key="dept.name"
              :to="`/departments/${dept.name}`"
              class="block p-3 border border-slate-200 hover:border-slate-400 rounded-lg hover:shadow-sm transition-all group"
            >
              <div class="flex items-center justify-between mb-2">
                <div :class="['w-9 h-9 rounded-md flex items-center justify-center text-base', getDeptColor(dept.department_name)]">
                  {{ getDeptIcon(dept.department_name) }}
                </div>
                <span class="text-[10px] text-slate-400 group-hover:text-slate-700 transition-colors">→</span>
              </div>
              <h4 class="font-semibold text-sm text-slate-800 truncate">{{ dept.department_name }}</h4>
              <div class="flex justify-between mt-2 text-[10px]">
                <span class="text-slate-500">👨‍⚕️ <strong class="text-slate-700">{{ dept.doctor_count || 0 }}</strong></span>
                <span class="text-blue-600 font-semibold">📅 {{ dept.appointment_count || 0 }}</span>
              </div>
            </router-link>
          </div>
        </div>
      </div>

      <!-- Bottom Row: Top Doctors + Low Stock -->
      <div class="grid grid-cols-2 gap-4">
        <!-- Top Doctors -->
        <div class="bg-white border border-slate-200 rounded-xl overflow-hidden">
          <div class="px-5 py-4 border-b border-slate-100 flex justify-between items-center">
            <div>
              <h3 class="font-bold text-slate-900 text-sm flex items-center gap-2">
                <span>🏆</span> Top Performing Doctors
              </h3>
              <p class="text-[11px] text-slate-500 mt-0.5">Most appointments this period</p>
            </div>
            <router-link to="/doctors" class="text-[11px] text-blue-600 hover:text-blue-800 font-semibold">
              View All →
            </router-link>
          </div>
          <div class="p-3">
            <div v-if="!metrics.top_doctors?.length" class="text-center py-8 text-xs text-slate-400">
              <div class="text-2xl mb-2">👨‍⚕️</div>
              No data yet
            </div>
            <div v-else class="space-y-1">
              <div v-for="(doc, idx) in metrics.top_doctors" :key="doc.doctor" 
                class="flex items-center gap-3 p-3 rounded-lg hover:bg-slate-50 transition-colors group cursor-pointer">
                <!-- Rank Badge -->
                <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-xs font-bold flex-shrink-0', getRankStyle(idx)]">
                  {{ idx + 1 }}
                </div>

                <!-- Doctor Info -->
                <div class="flex-1 min-w-0">
                  <p class="font-semibold text-sm text-slate-800 truncate">{{ doc.doctor_name }}</p>
                  <p class="text-[11px] text-slate-500 truncate">{{ doc.specialization }}</p>
                </div>

                <!-- Stats -->
                <div class="text-right">
                  <p class="text-base font-bold text-blue-600">{{ doc.appointment_count }}</p>
                  <p class="text-[10px] text-slate-500 font-semibold uppercase tracking-wider">appts</p>
                </div>

                <!-- Progress Bar -->
                <div class="w-16">
                  <div class="h-1.5 bg-slate-100 rounded-full overflow-hidden">
                    <div class="h-full bg-gradient-to-r from-blue-400 to-blue-600 transition-all"
                      :style="{ width: getDocPercent(doc, idx) + '%' }"></div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Low Stock Alerts -->
        <div class="bg-white border border-slate-200 rounded-xl overflow-hidden">
          <div class="px-5 py-4 border-b border-slate-100 flex justify-between items-center">
            <div>
              <h3 class="font-bold text-slate-900 text-sm flex items-center gap-2">
                <span>⚠️</span> Inventory Alerts
              </h3>
              <p class="text-[11px] text-slate-500 mt-0.5">Medicines requiring attention</p>
            </div>
            <router-link to="/medicines" class="text-[11px] text-blue-600 hover:text-blue-800 font-semibold">
              Manage →
            </router-link>
          </div>
          <div class="p-3">
            <div v-if="!metrics.low_stock_alerts?.length" class="text-center py-8">
              <div class="w-12 h-12 bg-emerald-100 rounded-full mx-auto flex items-center justify-center text-xl mb-2">
                ✓
              </div>
              <p class="text-sm font-semibold text-emerald-700">All Well Stocked</p>
              <p class="text-[11px] text-slate-500 mt-1">No medicines need restocking</p>
            </div>
            <div v-else class="space-y-1">
              <router-link to="/medicines" v-for="med in metrics.low_stock_alerts.slice(0, 5)" :key="med.medicine_name" 
                class="flex items-center gap-3 p-3 rounded-lg hover:bg-amber-50 transition-colors group">
                <!-- Stock Indicator -->
                <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm flex-shrink-0',
                  med.stock_quantity === 0 ? 'bg-red-100 text-red-700' : 'bg-amber-100 text-amber-700']">
                  {{ med.stock_quantity === 0 ? '🚨' : '⚠️' }}
                </div>

                <!-- Medicine Info -->
                <div class="flex-1 min-w-0">
                  <p class="font-semibold text-sm text-slate-800 truncate">{{ med.medicine_name }}</p>
                  <p class="text-[11px] text-slate-500">
                    Reorder level: <strong>{{ med.reorder_level }}</strong>
                  </p>
                </div>

                <!-- Stock Count -->
                <div class="text-right">
                  <p :class="['text-base font-bold', med.stock_quantity === 0 ? 'text-red-600' : 'text-amber-600']">
                    {{ med.stock_quantity }}
                  </p>
                  <p class="text-[10px] text-slate-500 font-semibold uppercase tracking-wider">in stock</p>
                </div>
              </router-link>
            </div>
          </div>
        </div>
      </div>

      <!-- Quick Actions Footer -->
      <div class="bg-gradient-to-r from-slate-900 to-blue-900 rounded-xl p-5 text-white">
        <div class="flex items-center justify-between">
          <div>
            <h3 class="font-bold text-sm">Quick Actions</h3>
            <p class="text-[11px] text-blue-200 mt-0.5">Jump to common tasks</p>
          </div>
          <div class="flex items-center gap-2">
            <router-link to="/consultation" 
              class="px-4 py-2 text-xs font-semibold bg-white/10 hover:bg-white/20 backdrop-blur rounded-md transition-colors flex items-center gap-1.5">
              🩺 Start Consultation
            </router-link>
            <router-link to="/patients" 
              class="px-4 py-2 text-xs font-semibold bg-white/10 hover:bg-white/20 backdrop-blur rounded-md transition-colors flex items-center gap-1.5">
              👥 New Patient
            </router-link>
            <router-link to="/billing" 
              class="px-4 py-2 text-xs font-semibold bg-emerald-500 hover:bg-emerald-600 rounded-md transition-colors flex items-center gap-1.5">
              💰 Generate Bill
            </router-link>
          </div>
        </div>
      </div>
    </template>

    <!-- Loading Skeleton -->
    <div v-else class="space-y-4">
      <div v-for="i in 5" :key="i" class="bg-white border border-slate-200 rounded-xl p-5">
        <div class="h-4 bg-slate-100 rounded animate-pulse w-1/3 mb-3"></div>
        <div class="h-8 bg-slate-100 rounded animate-pulse w-1/2"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useDashboardStore, useDepartmentStore, usePrescriptionStore, useLabTestStore } from '@/stores'
import RevenueChart from '@/components/charts/RevenueChart.vue'
import AppointmentChart from '@/components/charts/AppointmentChart.vue'
import dayjs from 'dayjs'

const dashboardStore = useDashboardStore()
const departmentStore = useDepartmentStore()
const prescriptionStore = usePrescriptionStore()
const labTestStore = useLabTestStore()

const pendingPrescriptions = computed(() => {
  return prescriptionStore.list.filter(p => p.status === "Active").length
})

const pendingLabTests = computed(() => {
  return labTestStore.list.filter(t => t.status === "Pending").length
})
const loading = ref(false)
const currentTime = ref(dayjs().format('HH:mm'))

const metrics = computed(() => dashboardStore.metrics)

const currentDate = computed(() => dayjs().format('dddd, MMMM D, YYYY'))

const collectionRate = computed(() => {
  if (!metrics.value?.revenue?.total_revenue) return 0
  return Math.round((metrics.value.revenue.collected_revenue / metrics.value.revenue.total_revenue) * 100)
})

const deptIcons = {
  'Cardiology': '❤️', 'Pediatrics': '👶', 'Orthopedics': '🦴',
  'Gynecology': '👩‍⚕️', 'General Medicine': '🩺', 'Dermatology': '✋',
  'Neurology': '🧠', 'ENT': '👂', 'Radiology': '📷',
  'Oncology': '🎗️', 'Psychiatry': '💭', 'Urology': '💧',
  'Allopathy': '🏥',
}

const deptColors = {
  'Cardiology': 'bg-red-50', 'Pediatrics': 'bg-pink-50', 'Orthopedics': 'bg-blue-50',
  'Gynecology': 'bg-purple-50', 'General Medicine': 'bg-emerald-50', 'Dermatology': 'bg-amber-50',
  'Neurology': 'bg-indigo-50', 'ENT': 'bg-yellow-50', 'Radiology': 'bg-slate-50',
  'Oncology': 'bg-violet-50', 'Psychiatry': 'bg-teal-50', 'Urology': 'bg-cyan-50',
  'Allopathy': 'bg-blue-50',
}

const getDeptIcon = (name) => deptIcons[name] || '🏥'
const getDeptColor = (name) => deptColors[name] || 'bg-slate-50'

const stats = computed(() => {
  if (!metrics.value) return []
  const o = metrics.value.overview
  return [
    { label: 'Patients', value: o.total_patients, icon: '👥', bg: 'bg-blue-50', desc: 'Active patients', route: '/patients' },
    { label: 'Doctors', value: o.total_doctors, icon: '👨‍⚕️', bg: 'bg-emerald-50', desc: 'On staff', route: '/doctors' },
    { label: 'Appointments', value: o.total_appointments, icon: '📅', bg: 'bg-purple-50', desc: 'All time', route: '/appointments' },
    { label: 'Encounters', value: o.total_encounters, icon: '🩺', bg: 'bg-orange-50', desc: 'Consultations', route: '/encounters' },
  ]
})

const getRankStyle = (idx) => {
  const styles = [
    'bg-gradient-to-br from-yellow-400 to-amber-500 text-white shadow-md shadow-amber-200',
    'bg-gradient-to-br from-slate-300 to-slate-400 text-white shadow-md shadow-slate-200',
    'bg-gradient-to-br from-orange-400 to-orange-600 text-white shadow-md shadow-orange-200',
  ]
  return styles[idx] || 'bg-slate-100 text-slate-700'
}

const getDocPercent = (doc, idx) => {
  if (!metrics.value?.top_doctors?.length) return 0
  const max = Math.max(...metrics.value.top_doctors.map(d => d.appointment_count))
  return max > 0 ? (doc.appointment_count / max) * 100 : 0
}

function formatNum(val) {
  if (!val) return '0'
  return Number(val).toLocaleString('en-IN')
}

async function refresh() {
  loading.value = true
  try {
    await Promise.all([
      dashboardStore.fetchMetrics(),
      departmentStore.fetchAll(),
      prescriptionStore.fetchAll(),
      labTestStore.fetchAll(),
    ])
  } finally {
    loading.value = false
  }
}

// Update time every minute
let timeInterval = null

onMounted(() => {
  refresh()
  timeInterval = setInterval(() => {
    currentTime.value = dayjs().format('HH:mm')
  }, 60000)
})

import { onUnmounted } from 'vue'
onUnmounted(() => {
  if (timeInterval) clearInterval(timeInterval)
})
</script>
