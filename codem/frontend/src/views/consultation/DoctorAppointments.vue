<template>
  <div class="space-y-6 fade-in">
    <!-- Header -->
    <div class="flex justify-between items-center pb-4 border-b border-slate-200">
      <div class="flex items-center gap-3">
        <button @click="$router.push('/consultation')" class="p-1.5 hover:bg-slate-100 rounded-md">←</button>
        <div>
          <h2 class="text-xl font-bold text-slate-900 tracking-tight">{{ doctorName }}</h2>
          <p class="text-sm text-slate-500 mt-0.5">Scheduled appointments</p>
        </div>
      </div>
      
      <!-- Filter -->
      <div class="flex gap-1 bg-slate-100 p-1 rounded-md">
        <button v-for="f in filters" :key="f.value"
          @click="activeFilter = f.value"
          :class="['px-3 py-1.5 text-xs font-semibold rounded transition-colors',
            activeFilter === f.value ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600']">
          {{ f.label }}
          <span v-if="f.value === 'today' && todayCount > 0" 
            class="ml-1 bg-blue-600 text-white text-[9px] px-1.5 py-0.5 rounded-full">
            {{ todayCount }}
          </span>
        </button>
      </div>
    </div>

    <!-- Loading -->
    <div v-if="consultationStore.loading" class="flex justify-center py-12">
      <div class="w-6 h-6 border-2 border-slate-300 border-t-slate-700 rounded-full animate-spin"></div>
    </div>

    <!-- Empty -->
    <div v-else-if="filteredAppointments.length === 0" class="bg-white border border-slate-200 rounded-lg p-12 text-center">
      <div class="w-12 h-12 bg-slate-100 rounded-full mx-auto flex items-center justify-center text-xl mb-3">
        📅
      </div>
      <p class="font-semibold text-slate-800">No appointments found</p>
      <p class="text-sm text-slate-500 mt-1">No {{ activeFilter.toLowerCase() }} appointments at the moment</p>
    </div>

    <!-- Appointments List -->
    <div v-else class="bg-white border border-slate-200 rounded-lg overflow-hidden">
      <table class="w-full">
        <thead class="bg-slate-50 border-b border-slate-200">
          <tr>
            <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Patient</th>
            <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Date & Time</th>
            <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Reason</th>
            <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Visits</th>
            <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Status</th>
            <th class="text-right px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Action</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-100">
          <tr v-for="apt in filteredAppointments" :key="apt.name" class="hover:bg-slate-50 transition-colors">
            <td class="px-4 py-3">
              <div class="flex items-center gap-3">
                <div class="w-9 h-9 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-md flex items-center justify-center text-white text-xs font-bold">
                  {{ apt.patient_name?.[0] }}
                </div>
                <div>
                  <p class="font-semibold text-slate-900 text-sm">{{ apt.patient_name }}</p>
                  <p class="text-xs text-slate-500">{{ apt.age }} • {{ apt.gender }} • {{ apt.blood_group || 'N/A' }}</p>
                </div>
              </div>
            </td>
            <td class="px-4 py-3">
              <p class="text-sm text-slate-800 font-medium">{{ formatDate(apt.appointment_date) }}</p>
              <p class="text-xs text-slate-500">{{ formatTime(apt.appointment_time) }}</p>
            </td>
            <td class="px-4 py-3">
              <p class="text-xs text-slate-600 truncate max-w-xs">{{ apt.reason || '—' }}</p>
            </td>
            <td class="px-4 py-3">
              <span class="px-2 py-0.5 bg-blue-50 text-blue-700 rounded text-xs font-semibold">
                {{ apt.total_visits || 0 }}
              </span>
            </td>
            <td class="px-4 py-3">
              <StatusBadge :status="apt.status" />
            </td>
            <td class="px-4 py-3 text-right">
              <button v-if="apt.status === 'Scheduled'" 
                @click="startConsultation(apt)" 
                class="px-3 py-1.5 text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800 rounded-md transition-colors">
                Start Consult
              </button>
              <button v-else 
                @click="startConsultation(apt)" 
                class="px-3 py-1.5 text-xs font-semibold text-slate-700 bg-slate-100 hover:bg-slate-200 rounded-md transition-colors">
                View
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useConsultationStore } from '@/stores'
import StatusBadge from '@/components/common/StatusBadge.vue'
import dayjs from 'dayjs'

const route = useRoute()
const router = useRouter()
const consultationStore = useConsultationStore()

const activeFilter = ref('today')
const filters = [
  { label: "Today", value: 'today' },
  { label: 'Scheduled', value: 'Scheduled' },
  { label: 'Completed', value: 'Completed' },
  { label: 'All', value: 'all' },
]

const doctorName = computed(() => {
  const doc = consultationStore.doctors.find(d => d.name === route.params.doctorId)
  return doc?.doctor_name || 'Doctor'
})

const todayCount = computed(() => {
  const today = dayjs().format('YYYY-MM-DD')
  return consultationStore.appointments.filter(a => a.appointment_date === today).length
})

const filteredAppointments = computed(() => {
  if (activeFilter.value === 'today') {
    const today = dayjs().format('YYYY-MM-DD')
    return consultationStore.appointments.filter(a => a.appointment_date === today)
  }
  return consultationStore.appointments
})

const formatDate = (d) => dayjs(d).format('DD MMM YYYY')
const formatTime = (t) => {
  if (!t) return '—'
  const [h, m] = t.split(':')
  const hour = parseInt(h)
  const period = hour >= 12 ? 'PM' : 'AM'
  const displayHour = hour > 12 ? hour - 12 : hour === 0 ? 12 : hour
  return `${displayHour}:${m} ${period}`
}

const startConsultation = (apt) => {
  router.push(`/consultation/${route.params.doctorId}/${apt.name}`)
}

const load = async () => {
  // Fetch all when today or all, otherwise fetch by status
  const status = (activeFilter.value === 'today' || activeFilter.value === 'all') ? 'all' : activeFilter.value
  await consultationStore.fetchAppointments(route.params.doctorId, status)
}

import { watch } from 'vue'
watch(activeFilter, load)

onMounted(async () => {
  if (consultationStore.doctors.length === 0) await consultationStore.fetchDoctors()
  await load()
})
</script>
