<template>
  <div class="space-y-6 fade-in">
    <!-- Header -->
    <div class="flex justify-between items-end pb-4 border-b border-slate-200">
      <div>
        <h2 class="text-xl font-bold text-slate-900 tracking-tight">Consultation</h2>
        <p class="text-sm text-slate-500 mt-0.5">Select a doctor to view their scheduled appointments</p>
      </div>
    </div>

    <!-- Loading -->
    <div v-if="consultationStore.loading" class="flex justify-center py-12">
      <div class="w-6 h-6 border-2 border-slate-300 border-t-slate-700 rounded-full animate-spin"></div>
    </div>

    <!-- Doctor Cards -->
    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      <div v-for="doc in consultationStore.doctors" :key="doc.name"
        @click="selectDoctor(doc)"
        class="bg-white border border-slate-200 rounded-lg overflow-hidden hover:border-slate-400 hover:shadow-md transition-all cursor-pointer group">
        
        <div class="p-4 flex items-center gap-3 border-b border-slate-100">
          <div class="w-12 h-12 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-md flex items-center justify-center text-white font-bold text-sm">
            {{ getInitials(doc.doctor_name) }}
          </div>
          <div class="flex-1 min-w-0">
            <h3 class="font-bold text-slate-900 text-sm truncate">{{ doc.doctor_name }}</h3>
            <p class="text-xs text-slate-500 truncate">{{ doc.specialization }}</p>
          </div>
        </div>

        <div class="p-4">
          <div class="grid grid-cols-3 gap-2">
            <div class="text-center bg-slate-50 rounded-md py-2">
              <p class="text-base font-bold text-slate-900">{{ doc.pending_count }}</p>
              <p class="text-[10px] text-slate-500 uppercase tracking-wider mt-0.5">Pending</p>
            </div>
            <div class="text-center bg-blue-50 rounded-md py-2">
              <p class="text-base font-bold text-blue-700">{{ doc.today_count }}</p>
              <p class="text-[10px] text-blue-600 uppercase tracking-wider mt-0.5">Today</p>
            </div>
            <div class="text-center bg-emerald-50 rounded-md py-2">
              <p class="text-base font-bold text-emerald-700">{{ doc.completed_today }}</p>
              <p class="text-[10px] text-emerald-600 uppercase tracking-wider mt-0.5">Done</p>
            </div>
          </div>
        </div>

        <div class="px-4 py-2.5 bg-slate-50 border-t border-slate-100 flex justify-between items-center">
          <span class="text-[11px] text-slate-500">{{ doc.department }}</span>
          <span class="text-xs text-slate-600 font-medium group-hover:text-slate-900 group-hover:translate-x-1 transition-all">
            Start Consulting →
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useConsultationStore } from '@/stores'

const router = useRouter()
const consultationStore = useConsultationStore()

const getInitials = (name) => {
  const parts = name.replace('Dr. ', '').split(' ')
  return parts.length > 1 ? parts[0][0] + parts[parts.length - 1][0] : parts[0][0]
}

const selectDoctor = (doctor) => {
  router.push(`/consultation/${doctor.name}`)
}

onMounted(() => consultationStore.fetchDoctors())
</script>
