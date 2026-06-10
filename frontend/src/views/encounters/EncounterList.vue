<template>
  <div class="space-y-6 fade-in">
    <!-- Header -->
    <div class="flex justify-between items-end pb-4 border-b border-slate-200 dark:border-slate-700">
      <div>
        <h2 class="text-xl font-bold text-slate-900 dark:text-slate-100 tracking-tight">Encounters</h2>
        <p class="text-sm text-slate-500 dark:text-slate-400 mt-0.5">Patient consultations and clinical encounters</p>
      </div>
    </div>

    <!-- Clean Filter Cards -->
    <div class="grid grid-cols-4 gap-3">
      <!-- Total -->
      <button @click="activeFilter = 'all'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'all' 
            ? 'border-slate-900 shadow-sm' 
            : 'border-slate-200 hover:border-slate-400']">
        <div class="flex items-center justify-between mb-1">
          <p class="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">
            Total
          </p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm transition-colors',
            activeFilter === 'all' ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-600']">
            <Stethoscope class="w-4 h-4" />
          </div>
        </div>
        <p :class="['text-3xl font-bold mt-2',
          activeFilter === 'all' ? 'text-slate-900' : 'text-slate-700']">
          {{ encounterStore.list.length }}
        </p>
        <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-1">All encounters</p>
      </button>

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
            <CalendarClock class="w-4 h-4" />
          </div>
        </div>
        <p :class="['text-3xl font-bold mt-2',
          activeFilter === 'today' ? 'text-blue-700' : 'text-slate-700']">
          {{ todayCount }}
        </p>
        <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-1">Today's encounters</p>
      </button>

      <!-- Open -->
      <button @click="activeFilter = 'Open'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'Open' 
            ? 'border-amber-600 shadow-sm' 
            : 'border-slate-200 hover:border-amber-300']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'Open' ? 'text-amber-700' : 'text-slate-500']">
            Open
          </p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm transition-colors',
            activeFilter === 'Open' ? 'bg-amber-600 text-white' : 'bg-amber-50 text-amber-600']">
            <Hourglass class="w-4 h-4" />
          </div>
        </div>
        <p :class="['text-3xl font-bold mt-2',
          activeFilter === 'Open' ? 'text-amber-700' : 'text-slate-700']">
          {{ countByStatus('Open') }}
        </p>
        <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-1">Awaiting consultation</p>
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
            <CheckCircle2 class="w-4 h-4" />
          </div>
        </div>
        <p :class="['text-3xl font-bold mt-2',
          activeFilter === 'Completed' ? 'text-emerald-700' : 'text-slate-700']">
          {{ countByStatus('Completed') }}
        </p>
        <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-1">Finished encounters</p>
      </button>
    </div>

    <!-- Active Filter Indicator -->
    <div v-if="activeFilter !== 'all'" class="flex items-center gap-2 px-3 py-2 bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 rounded-lg">
      <span class="text-xs text-slate-600 dark:text-slate-300">Filtering by:</span>
      <span :class="['px-2 py-0.5 rounded text-xs font-semibold',
        activeFilter === 'Open' ? 'bg-amber-100 dark:bg-amber-950/50 text-amber-700 dark:text-amber-300' :
        activeFilter === 'today' ? 'bg-blue-100 dark:bg-blue-950/50 text-blue-700 dark:text-blue-300' :
        'bg-emerald-100 dark:bg-emerald-950/50 text-emerald-700 dark:text-emerald-300']">
        {{ activeFilter }}
      </span>
      <button @click="activeFilter = 'all'" class="ml-auto text-xs text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 font-medium">
        Clear filter ✕
      </button>
    </div>

    <!-- Encounters Table -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg overflow-hidden">
      <div class="px-4 py-3 border-b border-slate-200 dark:border-slate-700 flex justify-between items-center">
        <div class="flex items-center gap-2">
          <h3 class="font-bold text-slate-900 dark:text-slate-100 text-sm">
            {{ activeFilter === 'all' ? 'All' : activeFilter }} Encounters
          </h3>
          <span class="bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 text-[10px] px-2 py-0.5 rounded-full font-bold">
            {{ filteredEncounters.length }}
          </span>
        </div>
        <div class="relative">
          <input v-model="search" type="text" placeholder="Search encounters..." 
            class="pl-8 pr-3 py-1.5 text-xs border border-slate-300 dark:border-slate-700 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500 w-56 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100" />
          <SearchIcon class="w-3.5 h-3.5 absolute left-2.5 top-1/2 -translate-y-1/2 text-slate-400" />
        </div>
      </div>

      <!-- Loading -->
      <div v-if="encounterStore.loading" class="p-12 text-center">
        <div class="w-6 h-6 border-2 border-slate-300 border-t-slate-700 rounded-full animate-spin mx-auto"></div>
      </div>

      <!-- Empty -->
      <div v-else-if="filteredEncounters.length === 0" class="p-12 text-center">
        <Stethoscope class="w-10 h-10 mx-auto mb-2 text-slate-300 dark:text-slate-600" />
        <p class="text-sm font-semibold text-slate-700 dark:text-slate-200">No encounters found</p>
        <p class="text-xs text-slate-500 dark:text-slate-400 mt-1">
          {{ activeFilter === 'all' ? 'Encounters are created automatically from appointments' : `No ${activeFilter.toLowerCase()} encounters at the moment` }}
        </p>
      </div>

      <!-- Table -->
      <div v-else class="overflow-x-auto">
        <table class="w-full">
          <thead class="bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-700">
            <tr>
              <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">ID</th>
              <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">Patient</th>
              <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">Doctor</th>
              <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">Date</th>
              <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">Complaint</th>
              <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">Status</th>
              <th class="text-right px-4 py-3 text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">Actions</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100 dark:divide-slate-800">
            <tr v-for="enc in filteredEncounters" :key="enc.name" 
              class="hover:bg-slate-50 dark:hover:bg-slate-800/60 transition-colors">
              <td class="px-4 py-3">
                <span class="font-mono text-xs text-slate-700 dark:text-slate-300">{{ enc.name }}</span>
              </td>
              <td class="px-4 py-3">
                <div class="flex items-center gap-2">
                  <div class="w-7 h-7 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-md flex items-center justify-center text-white text-[10px] font-bold flex-shrink-0">
                    {{ enc.patient_name?.[0] }}
                  </div>
                  <span class="font-semibold text-slate-900 dark:text-slate-100 text-sm">{{ enc.patient_name }}</span>
                </div>
              </td>
              <td class="px-4 py-3 text-sm text-slate-700 dark:text-slate-200">{{ enc.doctor_name }}</td>
              <td class="px-4 py-3">
                <span class="text-sm text-slate-700 dark:text-slate-200 font-medium">{{ formatDate(enc.encounter_date) }}</span>
              </td>
              <td class="px-4 py-3">
                <p class="text-xs text-slate-600 dark:text-slate-300 truncate max-w-xs">{{ enc.chief_complaint || '—' }}</p>
              </td>
              <td class="px-4 py-3">
                <StatusBadge :status="enc.status" />
              </td>
              <td class="px-4 py-3 text-right">
                <div class="flex items-center justify-end gap-2">
                  <span v-if="enc.billing" class="text-[11px] text-emerald-600 dark:text-emerald-400 font-semibold flex items-center gap-1">
                    ✓ Billed
                  </span>
                  <button v-else-if="enc.status === 'Completed'" 
                    @click.stop="generateBill(enc)" 
                    class="px-2.5 py-1 text-[11px] font-semibold text-white bg-emerald-600 hover:bg-emerald-700 rounded transition-colors">
                    💰 Bill
                  </button>
                  <span v-else class="text-[11px] text-slate-400 dark:text-slate-500">—</span>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useEncounterStore, useBillingStore } from '@/stores'
import StatusBadge from '@/components/common/StatusBadge.vue'
import dayjs from 'dayjs'

// ─── Lucide icons (Phase 1.6) ───
import {
  Stethoscope,       // TOTAL — clinical activity
  CalendarClock,     // TODAY — today specifically
  Hourglass,         // OPEN — in-progress
  CheckCircle2,      // COMPLETED
  Search as SearchIcon,
} from 'lucide-vue-next'
import { useToast } from 'vue-toastification'

const router = useRouter()
const toast = useToast()
const encounterStore = useEncounterStore()
const billingStore = useBillingStore()

const activeFilter = ref('today')
const search = ref('')

const filteredEncounters = computed(() => {
  let list = encounterStore.list
  
  if (activeFilter.value === 'today') {
    const today = dayjs().format('YYYY-MM-DD')
    list = list.filter(e => e.encounter_date === today)
  } else if (activeFilter.value !== 'all') {
    list = list.filter(e => e.status === activeFilter.value)
  }
  
  if (search.value) {
    const q = search.value.toLowerCase()
    list = list.filter(e => 
      (e.patient_name || '').toLowerCase().includes(q) ||
      (e.doctor_name || '').toLowerCase().includes(q) ||
      (e.name || '').toLowerCase().includes(q) ||
      (e.chief_complaint || '').toLowerCase().includes(q)
    )
  }
  
  return list
})

const todayCount = computed(() => {
  const today = dayjs().format('YYYY-MM-DD')
  return encounterStore.list.filter(e => e.encounter_date === today).length
})

const countByStatus = (status) => encounterStore.list.filter(e => e.status === status).length
const formatDate = (d) => dayjs(d).format('DD MMM YYYY')

const generateBill = async (enc) => {
  const res = await billingStore.generateBill(enc.name)
  if (res?.success) {
    await encounterStore.fetchAll()
    // Navigate to the bill detail page
    const billId = res.data?.billing_id
    if (billId) {
      toast.success('Bill generated! Redirecting to billing...')
      setTimeout(() => {
        router.push(`/billing/${billId}`)
      }, 500)
    }
  }
}

onMounted(() => encounterStore.fetchAll())
</script>
