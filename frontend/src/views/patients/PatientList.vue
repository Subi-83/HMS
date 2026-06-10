<template>
  <div class="space-y-6 fade-in">

    <!-- ─────────── Header ─────────── -->
    <div class="flex justify-between items-center">
      <div>
        <h2 class="text-2xl font-bold text-slate-900 dark:text-slate-100">Patients</h2>
        <p class="text-sm text-slate-500 dark:text-slate-400 mt-1">Manage all patient records</p>
      </div>
      <button
        @click="showCreate = true"
        class="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-semibold bg-blue-600 hover:bg-blue-700 text-white rounded-md transition-colors shadow-sm"
      >
        <UserPlus class="w-4 h-4" /> New Patient
      </button>
    </div>

    <!-- ─────────── Card ─────────── -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl overflow-hidden">

      <!-- Card header with title + search -->
      <div class="px-4 py-3 border-b border-slate-200 dark:border-slate-700 flex justify-between items-center">
        <div class="flex items-center gap-2">
          <h3 class="font-bold text-slate-900 dark:text-slate-100 text-sm">All Patients</h3>
          <span class="bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 text-[10px] px-2 py-0.5 rounded-full font-bold">
            {{ filtered.length }}
          </span>
        </div>
        <div class="relative">
          <input
            v-model="search"
            type="text"
            placeholder="Search name, phone, email, ID..."
            class="pl-8 pr-3 py-1.5 text-xs border border-slate-300 dark:border-slate-700 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500 w-64 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100"
          />
          <Search class="w-3.5 h-3.5 absolute left-2.5 top-1/2 -translate-y-1/2 text-slate-400" />
        </div>
      </div>

      <!-- Loading state -->
      <div v-if="patientStore.loading" class="p-12 text-center">
        <div class="w-6 h-6 border-2 border-slate-300 border-t-slate-700 dark:border-slate-700 dark:border-t-slate-300 rounded-full animate-spin mx-auto"></div>
      </div>

      <!-- Empty state -->
      <div v-else-if="filtered.length === 0" class="p-12 text-center">
        <Users class="w-10 h-10 mx-auto mb-2 text-slate-300 dark:text-slate-600" />
        <p class="text-sm font-semibold text-slate-700 dark:text-slate-200">No patients found</p>
        <p class="text-xs text-slate-500 dark:text-slate-400 mt-1">
          {{ search ? 'Try a different search term' : 'Click "New Patient" to register your first patient' }}
        </p>
      </div>

      <!-- ─────────── Row Cards ─────────── -->
      <div v-else class="divide-y divide-slate-100 dark:divide-slate-800">
        <div
          v-for="p in paginated"
          :key="p.name"
          @click="goToDetail(p)"
          class="px-4 py-3 hover:bg-slate-50 dark:hover:bg-slate-800/60 transition-colors cursor-pointer flex items-center gap-3"
        >
          <!-- Avatar chip -->
          <div :class="['w-10 h-10 rounded-md flex items-center justify-center text-white text-sm font-bold flex-shrink-0 shadow-sm', avatarGradient(p)]">
            {{ initial(p.patient_name) }}
          </div>

          <!-- Primary block: name + ID, then secondary info -->
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-2 flex-wrap">
              <p class="font-semibold text-slate-900 dark:text-slate-100 text-sm truncate">
                {{ p.patient_name }}
              </p>
              <span class="text-[10px] text-slate-400 dark:text-slate-500 font-mono">
                {{ p.name }}
              </span>
            </div>
            <div class="flex items-center gap-2 text-[11px] text-slate-500 dark:text-slate-400 mt-0.5 flex-wrap">
              <span class="inline-flex items-center gap-1">
                <Cake class="w-3 h-3" /> {{ p.age || '—' }}y
              </span>
              <span class="text-slate-300 dark:text-slate-600">•</span>
              <span class="inline-flex items-center gap-1">
                <Venus v-if="p.gender === 'Female'" class="w-3 h-3" />
                <Mars  v-else-if="p.gender === 'Male'" class="w-3 h-3" />
                <CircleHelp v-else class="w-3 h-3" />
                {{ p.gender || '—' }}
              </span>
              <span v-if="p.phone" class="text-slate-300 dark:text-slate-600">•</span>
              <span v-if="p.phone" class="inline-flex items-center gap-1">
                <Phone class="w-3 h-3" /> {{ p.phone }}
              </span>
            </div>
          </div>

          <!-- Blood group pill -->
          <div class="hidden sm:flex flex-shrink-0">
            <span
              v-if="p.blood_group"
              :class="['inline-flex items-center justify-center min-w-[44px] px-2 py-1 rounded-md text-[11px] font-bold tracking-wide',
                bloodPillClass(p.blood_group)]"
            >
              {{ p.blood_group }}
            </span>
            <span v-else class="text-[11px] text-slate-400 dark:text-slate-500 px-2 py-1">—</span>
          </div>

          <!-- Actions -->
          <div class="flex items-center gap-1 flex-shrink-0" @click.stop>
            <button
              @click="goToDetail(p)"
              title="View details"
              class="p-1.5 rounded-md text-slate-500 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-950/40 dark:text-slate-400 dark:hover:text-blue-300 transition-colors"
            >
              <Eye class="w-4 h-4" />
            </button>
            <button
              @click="editPatient(p)"
              title="Edit patient"
              class="p-1.5 rounded-md text-slate-500 hover:text-emerald-600 hover:bg-emerald-50 dark:hover:bg-emerald-950/40 dark:text-slate-400 dark:hover:text-emerald-300 transition-colors"
            >
              <Pencil class="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      <!-- Pagination footer -->
      <div
        v-if="filtered.length > 0"
        class="px-4 py-3 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between text-xs text-slate-500 dark:text-slate-400"
      >
        <span>
          Showing {{ pageStart }} - {{ pageEnd }} of {{ filtered.length }}
        </span>
        <div class="flex items-center gap-2">
          <button
            @click="prevPage"
            :disabled="page === 1"
            class="inline-flex items-center gap-1 px-2.5 py-1 border border-slate-200 dark:border-slate-700 rounded-md text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800/60 disabled:opacity-40 disabled:cursor-not-allowed"
          >
            <ChevronLeft class="w-3.5 h-3.5" /> Prev
          </button>
          <span class="font-semibold text-slate-700 dark:text-slate-200">
            Page {{ page }} of {{ totalPages }}
          </span>
          <button
            @click="nextPage"
            :disabled="page >= totalPages"
            class="inline-flex items-center gap-1 px-2.5 py-1 border border-slate-200 dark:border-slate-700 rounded-md text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800/60 disabled:opacity-40 disabled:cursor-not-allowed"
          >
            Next <ChevronRight class="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </div>

    <!-- Create Modal -->
    <Modal :show="showCreate" title="Register New Patient" size="lg" @close="showCreate = false">
      <PatientForm @submit="handleCreate" @cancel="showCreate = false" />
    </Modal>

    <!-- Edit Modal -->
    <Modal :show="showEdit" title="Edit Patient" size="lg" @close="showEdit = false">
      <PatientForm
        :initial-data="selectedPatient"
        :is-edit="true"
        @submit="handleUpdate"
        @cancel="showEdit = false"
      />
    </Modal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { usePatientStore } from '@/stores'
import Modal from '@/components/common/Modal.vue'
import PatientForm from '@/components/patients/PatientForm.vue'
import {
  UserPlus, Search, Users, Eye, Pencil,
  Cake, Venus, Mars, CircleHelp, Phone,
  ChevronLeft, ChevronRight,
} from 'lucide-vue-next'

const router = useRouter()
const patientStore = usePatientStore()

// ── Local UI state ──
const showCreate = ref(false)
const showEdit = ref(false)
const selectedPatient = ref(null)
const search = ref('')
const page = ref(1)
const PAGE_SIZE = 10

// ── Derived data ──
const filtered = computed(() => {
  const list = patientStore.list || []
  if (!search.value) return list
  const q = search.value.toLowerCase()
  return list.filter(p =>
    (p.patient_name || '').toLowerCase().includes(q) ||
    (p.name || '').toLowerCase().includes(q) ||
    (p.phone || '').toLowerCase().includes(q) ||
    (p.email || '').toLowerCase().includes(q) ||
    (p.blood_group || '').toLowerCase().includes(q)
  )
})

const totalPages = computed(() => Math.max(1, Math.ceil(filtered.value.length / PAGE_SIZE)))
const pageStart = computed(() => filtered.value.length === 0 ? 0 : (page.value - 1) * PAGE_SIZE + 1)
const pageEnd = computed(() => Math.min(page.value * PAGE_SIZE, filtered.value.length))
const paginated = computed(() => {
  const start = (page.value - 1) * PAGE_SIZE
  return filtered.value.slice(start, start + PAGE_SIZE)
})

// Reset to page 1 whenever the search changes
watch(search, () => { page.value = 1 })
// Clamp page if list shrinks
watch(filtered, () => { if (page.value > totalPages.value) page.value = totalPages.value })

// ── Visual helpers ──
const initial = (name) => (name || '?').trim().charAt(0).toUpperCase()

// Deterministic gradient based on first letter so the same patient always has the same colour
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
const avatarGradient = (p) => {
  const idx = ((p.patient_name || '?').charCodeAt(0) || 0) % AVATAR_GRADIENTS.length
  return AVATAR_GRADIENTS[idx]
}

// Blood-group pill colours
const BLOOD_PILL = {
  'A+':  'bg-red-50 text-red-700 dark:bg-red-950/40 dark:text-red-300 ring-1 ring-red-200 dark:ring-red-900/50',
  'A-':  'bg-red-50 text-red-700 dark:bg-red-950/40 dark:text-red-300 ring-1 ring-red-200 dark:ring-red-900/50',
  'B+':  'bg-blue-50 text-blue-700 dark:bg-blue-950/40 dark:text-blue-300 ring-1 ring-blue-200 dark:ring-blue-900/50',
  'B-':  'bg-blue-50 text-blue-700 dark:bg-blue-950/40 dark:text-blue-300 ring-1 ring-blue-200 dark:ring-blue-900/50',
  'AB+': 'bg-purple-50 text-purple-700 dark:bg-purple-950/40 dark:text-purple-300 ring-1 ring-purple-200 dark:ring-purple-900/50',
  'AB-': 'bg-purple-50 text-purple-700 dark:bg-purple-950/40 dark:text-purple-300 ring-1 ring-purple-200 dark:ring-purple-900/50',
  'O+':  'bg-emerald-50 text-emerald-700 dark:bg-emerald-950/40 dark:text-emerald-300 ring-1 ring-emerald-200 dark:ring-emerald-900/50',
  'O-':  'bg-emerald-50 text-emerald-700 dark:bg-emerald-950/40 dark:text-emerald-300 ring-1 ring-emerald-200 dark:ring-emerald-900/50',
}
const bloodPillClass = (bg) => BLOOD_PILL[bg] || 'bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300'

// ── Actions ──
const goToDetail = (row) => router.push(`/patients/${row.name}`)
const editPatient = (row) => { selectedPatient.value = row; showEdit.value = true }
const handleCreate = async (data) => { const r = await patientStore.create(data); if (r) showCreate.value = false }
const handleUpdate = async (data) => { await patientStore.update(selectedPatient.value.name, data); showEdit.value = false }

const prevPage = () => { if (page.value > 1) page.value-- }
const nextPage = () => { if (page.value < totalPages.value) page.value++ }

onMounted(() => patientStore.fetchAll())
</script>
