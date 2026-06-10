<template>
  <div class="space-y-6 fade-in">
    <!-- Header -->
    <div class="flex justify-between items-end pb-4 border-b border-slate-200">
      <div>
        <h2 class="text-xl font-bold text-slate-900 tracking-tight">Appointments</h2>
        <p class="text-sm text-slate-500 mt-0.5">View and manage all patient appointments</p>
      </div>
    </div>

    <!-- Filter Cards -->
    <div class="grid grid-cols-5 gap-3">
      <!-- Today -->
      <button @click="activeFilter = 'today'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'today' 
            ? 'border-blue-600 shadow-sm' 
            : 'border-slate-200 hover:border-blue-300']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'today' ? 'text-blue-700' : 'text-slate-500']">
            Today
          </p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm transition-colors',
            activeFilter === 'today' ? 'bg-blue-600 text-white' : 'bg-blue-50 text-blue-600']">
            📆
          </div>
        </div>
        <p :class="['text-3xl font-bold mt-2',
          activeFilter === 'today' ? 'text-blue-700' : 'text-slate-700']">
          {{ todayCount }}
        </p>
        <p class="text-[11px] text-slate-500 mt-1">Today's visits</p>
      </button>
      <!-- Total -->
      <button @click="activeFilter = 'all'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'all' 
            ? 'border-slate-900 shadow-sm' 
            : 'border-slate-200 hover:border-slate-400']">
        <div class="flex items-center justify-between mb-1">
          <p class="text-[11px] font-bold text-slate-500 uppercase tracking-wider">
            Total
          </p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm transition-colors',
            activeFilter === 'all' ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-600']">
            📅
          </div>
        </div>
        <p :class="['text-3xl font-bold mt-2',
          activeFilter === 'all' ? 'text-slate-900' : 'text-slate-700']">
          {{ appointmentStore.list.length }}
        </p>
        <p class="text-[11px] text-slate-500 mt-1">All appointments</p>
      </button>

      <!-- Scheduled -->
      <button @click="activeFilter = 'Scheduled'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'Scheduled' 
            ? 'border-blue-600 shadow-sm' 
            : 'border-slate-200 hover:border-blue-300']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'Scheduled' ? 'text-blue-700' : 'text-slate-500']">
            Scheduled
          </p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm transition-colors',
            activeFilter === 'Scheduled' ? 'bg-blue-600 text-white' : 'bg-blue-50 text-blue-600']">
            ⏰
          </div>
        </div>
        <p :class="['text-3xl font-bold mt-2',
          activeFilter === 'Scheduled' ? 'text-blue-700' : 'text-slate-700']">
          {{ countByStatus('Scheduled') }}
        </p>
        <p class="text-[11px] text-slate-500 mt-1">Upcoming visits</p>
      </button>

      <!-- Completed -->
      <button @click="activeFilter = 'Completed'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'Completed' 
            ? 'border-emerald-600 shadow-sm' 
            : 'border-slate-200 hover:border-emerald-300']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'Completed' ? 'text-emerald-700' : 'text-slate-500']">
            Completed
          </p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm transition-colors',
            activeFilter === 'Completed' ? 'bg-emerald-600 text-white' : 'bg-emerald-50 text-emerald-600']">
            ✓
          </div>
        </div>
        <p :class="['text-3xl font-bold mt-2',
          activeFilter === 'Completed' ? 'text-emerald-700' : 'text-slate-700']">
          {{ countByStatus('Completed') }}
        </p>
        <p class="text-[11px] text-slate-500 mt-1">Finished visits</p>
      </button>

      <!-- Cancelled -->
      <button @click="activeFilter = 'Cancelled'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'Cancelled' 
            ? 'border-red-600 shadow-sm' 
            : 'border-slate-200 hover:border-red-300']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'Cancelled' ? 'text-red-700' : 'text-slate-500']">
            Cancelled
          </p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm transition-colors',
            activeFilter === 'Cancelled' ? 'bg-red-600 text-white' : 'bg-red-50 text-red-600']">
            ✕
          </div>
        </div>
        <p :class="['text-3xl font-bold mt-2',
          activeFilter === 'Cancelled' ? 'text-red-700' : 'text-slate-700']">
          {{ countByStatus('Cancelled') }}
        </p>
        <p class="text-[11px] text-slate-500 mt-1">Cancelled visits</p>
      </button>
    </div>

    <!-- Active Filter Indicator -->
    <div v-if="activeFilter !== 'all' && activeFilter !== 'today'" class="flex items-center gap-2 px-3 py-2 bg-slate-50 border border-slate-200 rounded-lg">
      <span class="text-xs text-slate-600">Filtering by:</span>
      <span :class="['px-2 py-0.5 rounded text-xs font-semibold',
        activeFilter === 'today' ? 'bg-blue-100 text-blue-700' :
        activeFilter === 'Scheduled' ? 'bg-blue-100 text-blue-700' :
        activeFilter === 'Completed' ? 'bg-emerald-100 text-emerald-700' :
        'bg-red-100 text-red-700']">
        {{ activeFilter }}
      </span>
      <button @click="activeFilter = 'all'" class="ml-auto text-xs text-slate-500 hover:text-slate-700 font-medium">
        Clear filter ✕
      </button>
    </div>

    <!-- Data Table -->
    <DataTable 
      :title="`${activeFilter === 'all' ? 'All' : activeFilter} Appointments`" 
      :columns="columns" 
      :data="filteredAppointments" 
      :loading="appointmentStore.loading"
      :search-keys="['patient_name', 'doctor_name', 'reason']">
      <template #cell-appointment_date="{ value }">
        <span class="font-medium">{{ formatDate(value) }}</span>
      </template>
      <template #cell-appointment_time="{ value }">
        <span class="px-2 py-1 bg-blue-50 text-blue-700 rounded text-xs font-semibold">{{ value }}</span>
      </template>
      <template #cell-status="{ value }"><StatusBadge :status="value" /></template>
      <template #cell-actions="{ row }">
        <div class="flex gap-2" @click.stop>
          <button v-if="row.status === 'Scheduled'" 
            @click="markStatus(row, 'Cancelled')" 
            class="text-xs text-red-600 hover:text-red-800 hover:underline font-semibold">
            Cancel
          </button>
          <span v-else class="text-[11px] text-slate-400">—</span>
        </div>
      </template>
    </DataTable>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAppointmentStore, usePatientStore, useDoctorStore, useDepartmentStore } from '@/stores'
import DataTable from '@/components/common/DataTable.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import dayjs from 'dayjs'

const appointmentStore = useAppointmentStore()
const patientStore = usePatientStore()
const doctorStore = useDoctorStore()
const departmentStore = useDepartmentStore()

const activeFilter = ref('today')

const columns = [
  { key: 'patient_name', label: 'Patient' },
  { key: 'doctor_name', label: 'Doctor' },
  { key: 'appointment_date', label: 'Date' },
  { key: 'appointment_time', label: 'Time' },
  { key: 'reason', label: 'Reason' },
  { key: 'status', label: 'Status' },
  { key: 'actions', label: 'Actions' },
]

const filteredAppointments = computed(() => {
  if (activeFilter.value === 'all') return appointmentStore.list
  if (activeFilter.value === 'today') {
    const today = dayjs().format('YYYY-MM-DD')
    return appointmentStore.list.filter(a => a.appointment_date === today)
  }
  return appointmentStore.list.filter(a => a.status === activeFilter.value)
})

const todayCount = computed(() => {
  const today = dayjs().format('YYYY-MM-DD')
  return appointmentStore.list.filter(a => a.appointment_date === today).length
})

const countByStatus = (status) => appointmentStore.list.filter(a => a.status === status).length
const formatDate = (d) => dayjs(d).format('DD MMM YYYY')

const markStatus = async (row, status) => {
  if (status === 'Cancelled') {
    const confirmed = window.confirm(
      `Cancel appointment for ${row.patient_name}?\n\nThis will free up the time slot for other patients.`
    )
    if (!confirmed) return
  }
  
  const res = await appointmentStore.updateStatus(row.name, status)
  if (res) {
    // Refresh to update all counts
    await appointmentStore.fetchAll()
  }
}

onMounted(async () => {
  await Promise.all([
    appointmentStore.fetchAll(),
    patientStore.fetchAll(),
    doctorStore.fetchAll(),
    departmentStore.fetchAll(),
  ])
})
</script>
