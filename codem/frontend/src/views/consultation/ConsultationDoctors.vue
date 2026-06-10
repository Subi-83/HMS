<template>
  <div class="space-y-6 fade-in">

    <!-- Header — subtitle adapts to role -->
    <div class="flex justify-between items-end pb-4 border-b border-slate-200 dark:border-slate-700">
      <div>
        <h2 class="text-xl font-bold text-slate-900 dark:text-slate-100 tracking-tight">Consultation</h2>
        <p class="text-sm text-slate-500 dark:text-slate-400 mt-0.5">{{ subtitle }}</p>
      </div>
    </div>

    <!-- Loading -->
    <div v-if="consultationStore.loading || redirecting" class="flex flex-col items-center justify-center py-16">
      <div class="w-6 h-6 border-2 border-slate-300 border-t-slate-700 dark:border-slate-700 dark:border-t-slate-300 rounded-full animate-spin"></div>
      <p v-if="redirecting" class="text-xs text-slate-500 dark:text-slate-400 mt-3">Loading your appointments…</p>
    </div>

    <!-- Doctor-with-no-linked-record empty state -->
    <div v-else-if="orphanDoctor"
      class="max-w-md mx-auto mt-10 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl p-6 text-center">
      <div class="w-14 h-14 bg-gradient-to-br from-amber-100 to-amber-200 dark:from-amber-900/60 dark:to-amber-800/40 rounded-2xl mx-auto flex items-center justify-center text-2xl mb-3 shadow-md shadow-amber-100 dark:shadow-amber-900/30">
        ⚠️
      </div>
      <h3 class="text-base font-bold text-slate-900 dark:text-slate-100">Your account isn't linked to a Doctor profile</h3>
      <p class="text-xs text-slate-500 dark:text-slate-400 mt-2 leading-relaxed">
        Your login exists, but no Doctor record is associated with your email yet.
        Please contact your administrator to complete the link so you can start consulting.
      </p>
      <p class="text-[11px] text-slate-400 dark:text-slate-500 mt-3 font-mono">
        Logged in as: {{ authStore.userEmail }}
      </p>
    </div>

    <!-- Doctor Cards (Admin / Reception view) -->
    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      <div v-for="doc in consultationStore.doctors" :key="doc.name"
        @click="selectDoctor(doc)"
        class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg overflow-hidden hover:border-slate-400 dark:hover:border-slate-500 hover:shadow-md transition-all cursor-pointer group">

        <div class="p-4 flex items-center gap-3 border-b border-slate-100 dark:border-slate-800">
          <div class="w-12 h-12 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-md flex items-center justify-center text-white font-bold text-sm">
            {{ getInitials(doc.doctor_name) }}
          </div>
          <div class="flex-1 min-w-0">
            <h3 class="font-bold text-slate-900 dark:text-slate-100 text-sm truncate">{{ doc.doctor_name }}</h3>
            <p class="text-xs text-slate-500 dark:text-slate-400 truncate">{{ doc.specialization }}</p>
          </div>
        </div>

        <div class="p-4">
          <div class="grid grid-cols-3 gap-2">
            <div class="text-center bg-slate-50 dark:bg-slate-800/60 rounded-md py-2">
              <p class="text-base font-bold text-slate-900 dark:text-slate-100">{{ doc.pending_count }}</p>
              <p class="text-[10px] text-slate-500 dark:text-slate-400 uppercase tracking-wider mt-0.5">Pending</p>
            </div>
            <div class="text-center bg-blue-50 dark:bg-blue-950/40 rounded-md py-2">
              <p class="text-base font-bold text-blue-700 dark:text-blue-300">{{ doc.today_count }}</p>
              <p class="text-[10px] text-blue-600 dark:text-blue-400 uppercase tracking-wider mt-0.5">Today</p>
            </div>
            <div class="text-center bg-emerald-50 dark:bg-emerald-950/40 rounded-md py-2">
              <p class="text-base font-bold text-emerald-700 dark:text-emerald-300">{{ doc.completed_today }}</p>
              <p class="text-[10px] text-emerald-600 dark:text-emerald-400 uppercase tracking-wider mt-0.5">Done</p>
            </div>
          </div>
        </div>

        <div class="px-4 py-2.5 bg-slate-50 dark:bg-slate-800/60 border-t border-slate-100 dark:border-slate-800 flex justify-between items-center">
          <span class="text-[11px] text-slate-500 dark:text-slate-400">{{ doc.department }}</span>
          <span class="text-xs text-slate-600 dark:text-slate-300 font-medium group-hover:text-slate-900 dark:group-hover:text-slate-100 group-hover:translate-x-1 transition-all">
            Start Consulting →
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useConsultationStore } from '@/stores'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const consultationStore = useConsultationStore()
const authStore = useAuthStore()

// Auto-redirect intent for logged-in doctor
const redirecting = ref(false)
// Doctor user but no Doctor record linked
const orphanDoctor = ref(false)

// Role-aware subtitle
const subtitle = computed(() => {
  if (authStore.isDoctor) return 'Loading your scheduled appointments…'
  return 'Select a doctor to view their scheduled appointments'
})

const getInitials = (name) => {
  const parts = (name || '').replace('Dr. ', '').split(' ')
  return parts.length > 1
    ? (parts[0][0] || '') + (parts[parts.length - 1][0] || '')
    : (parts[0]?.[0] || '?')
}

const selectDoctor = (doctor) => {
  router.push(`/consultation/${doctor.name}`)
}

onMounted(async () => {
  // ── DOCTOR ROLE ──────────────────────────────────────────────
  if (authStore.isDoctor) {
    if (authStore.doctorId) {
      // Healthy doctor → jump straight to their own queue.
      // router.replace (not push) so /consultation isn't in history.
      redirecting.value = true
      router.replace(`/consultation/${authStore.doctorId}`)
      return
    }
    // Doctor user but no Doctor record linked → friendly empty state
    orphanDoctor.value = true
    return
  }

  // ── ADMIN / RECEPTION / etc. ─────────────────────────────────
  // Original behaviour: fetch the doctor list to render cards.
  consultationStore.fetchDoctors()
})
</script>
