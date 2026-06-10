<template>
  <div
    class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4"
    @click.self="$emit('close')"
  >
    <div class="w-full max-w-lg bg-white dark:bg-slate-900 rounded-2xl shadow-2xl border border-slate-200 dark:border-slate-700 overflow-hidden max-h-[90vh] flex flex-col">

      <!-- Header -->
      <div class="px-5 py-4 border-b border-slate-200 dark:border-slate-700 flex items-center gap-3 flex-shrink-0">
        <div class="w-12 h-12 rounded-xl bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center text-white font-bold text-lg flex-shrink-0">
          {{ initial }}
        </div>
        <div class="flex-1 min-w-0">
          <h3 class="text-base font-bold text-slate-900 dark:text-slate-100 truncate">
            {{ form.doctor_name || doctor.doctor_name }}
          </h3>
          <p class="text-xs text-slate-500 dark:text-slate-400 truncate">
            {{ doctor.specialization || 'Doctor' }} · {{ doctor.name }}
          </p>
        </div>
        <span v-if="isAdmin"
          class="text-[9px] font-bold px-1.5 py-0.5 rounded bg-violet-100 dark:bg-violet-950/40 text-violet-700 dark:text-violet-300 uppercase tracking-wider">
          Admin
        </span>
        <button @click="$emit('close')"
          class="text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 p-1 -mr-1">
          <X class="w-5 h-5" />
        </button>
      </div>

      <!-- Body -->
      <div class="flex-1 overflow-y-auto p-5 space-y-4">

        <!-- EDITABLE FIELDS (Admin only) -->
        <div v-if="isAdmin" class="space-y-3 p-4 rounded-xl border border-violet-200 dark:border-violet-900/50 bg-violet-50/40 dark:bg-violet-950/20">
          <p class="text-[10px] font-bold text-violet-700 dark:text-violet-300 uppercase tracking-[0.15em] flex items-center gap-1.5">
            <Pencil class="w-3 h-3" /> Editable Fields
          </p>

          <div>
            <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider mb-1.5">
              Doctor Name
            </label>
            <input
              v-model="form.doctor_name"
              type="text"
              class="w-full px-3 py-2.5 text-sm rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-900 dark:text-slate-100 focus:outline-none focus:border-violet-500 focus:ring-1 focus:ring-violet-500"
              placeholder="Dr. John Doe"
            />
          </div>

          <div>
            <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider mb-1.5">
              Phone
            </label>
            <input
              v-model="form.phone"
              type="tel"
              class="w-full px-3 py-2.5 text-sm rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 text-slate-900 dark:text-slate-100 focus:outline-none focus:border-violet-500 focus:ring-1 focus:ring-violet-500"
              placeholder="+91 9876543210"
            />
          </div>

          <!-- Status messages -->
          <div v-if="error" class="p-2.5 bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900/50 rounded-lg flex items-start gap-2">
            <XCircle class="w-3.5 h-3.5 text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" />
            <p class="text-xs text-red-700 dark:text-red-300">{{ error }}</p>
          </div>
          <div v-if="success" class="p-2.5 bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-900/50 rounded-lg flex items-start gap-2">
            <CheckCircle2 class="w-3.5 h-3.5 text-emerald-600 dark:text-emerald-400 flex-shrink-0 mt-0.5" />
            <p class="text-xs text-emerald-700 dark:text-emerald-300">{{ success }}</p>
          </div>
        </div>

        <!-- READ-ONLY FIELDS (inline) -->
        <div class="space-y-3">
          <p class="text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-[0.15em]">
            {{ isAdmin ? 'Read-only Information' : 'Doctor Information' }}
          </p>

          <!-- For non-admins, show name+phone here too (read-only) -->
          <template v-if="!isAdmin">
            <div class="flex items-start justify-between gap-3 py-1.5">
              <span class="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider flex-shrink-0">Doctor Name</span>
              <span class="text-xs text-slate-700 dark:text-slate-200 text-right">{{ doctor.doctor_name || '—' }}</span>
            </div>
            <div class="flex items-start justify-between gap-3 py-1.5">
              <span class="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider flex-shrink-0">Phone</span>
              <span class="text-xs text-slate-700 dark:text-slate-200 text-right">{{ doctor.phone || '—' }}</span>
            </div>
          </template>

          <div class="flex items-start justify-between gap-3 py-1.5">
            <span class="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider flex-shrink-0">Email</span>
            <span class="text-xs text-slate-700 dark:text-slate-200 text-right font-mono">{{ doctor.email || '—' }}</span>
          </div>

          <div class="flex items-start justify-between gap-3 py-1.5">
            <span class="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider flex-shrink-0">Specialization</span>
            <span class="text-xs text-slate-700 dark:text-slate-200 text-right">{{ doctor.specialization || '—' }}</span>
          </div>

          <div class="flex items-start justify-between gap-3 py-1.5">
            <span class="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider flex-shrink-0">Department</span>
            <span class="text-xs text-slate-700 dark:text-slate-200 text-right">{{ doctor.department || '—' }}</span>
          </div>

          <div class="flex items-start justify-between gap-3 py-1.5">
            <span class="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider flex-shrink-0">Consultation Fee</span>
            <span class="text-xs text-slate-700 dark:text-slate-200 text-right">{{ formatFee(doctor.consultation_fee) }}</span>
          </div>

          <div class="flex items-start justify-between gap-3 py-1.5">
            <span class="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider flex-shrink-0">Experience</span>
            <span class="text-xs text-slate-700 dark:text-slate-200 text-right">{{ doctor.experience_years ? `${doctor.experience_years} years` : '—' }}</span>
          </div>

          <div class="flex items-start justify-between gap-3 py-1.5">
            <span class="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider flex-shrink-0">Qualification</span>
            <span class="text-xs text-slate-700 dark:text-slate-200 text-right">{{ doctor.qualification || '—' }}</span>
          </div>

          <div class="flex items-start justify-between gap-3 py-1.5">
            <span class="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider flex-shrink-0">Status</span>
            <span :class="['text-[10px] font-bold px-1.5 py-0.5 rounded uppercase tracking-wider',
              doctor.status === 'Active'
                ? 'bg-emerald-100 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-300'
                : 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400']">
              {{ doctor.status || 'Unknown' }}
            </span>
          </div>
        </div>

        <!-- INFO BOX (non-admins) -->
        <div v-if="!isAdmin" class="p-2.5 bg-blue-50 dark:bg-blue-950/40 border border-blue-200 dark:border-blue-900/50 rounded-lg flex items-start gap-2">
          <Info class="w-3.5 h-3.5 text-blue-600 dark:text-blue-400 flex-shrink-0 mt-0.5" />
          <p class="text-[11px] text-blue-700 dark:text-blue-300">
            To edit doctor details, please contact your administrator.
          </p>
        </div>
      </div>

      <!-- Footer (admin can save) -->
      <div v-if="isAdmin" class="px-5 py-3 border-t border-slate-200 dark:border-slate-700 flex items-center justify-end gap-2 flex-shrink-0 bg-slate-50 dark:bg-slate-800/40">
        <button @click="$emit('close')"
          class="px-4 py-2 text-xs font-semibold text-slate-700 dark:text-slate-200 bg-white dark:bg-slate-900 border border-slate-300 dark:border-slate-700 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-800">
          Cancel
        </button>
        <button @click="save"
          :disabled="saving || !hasChanges"
          class="px-4 py-2 text-xs font-bold text-white bg-violet-600 hover:bg-violet-700 disabled:opacity-50 disabled:cursor-not-allowed rounded-lg flex items-center gap-1.5">
          <Loader2 v-if="saving" class="w-3.5 h-3.5 animate-spin" />
          <Check v-else class="w-3.5 h-3.5" />
          {{ saving ? 'Saving...' : 'Save Changes' }}
        </button>
      </div>

      <div v-else class="px-5 py-3 border-t border-slate-200 dark:border-slate-700 flex items-center justify-end flex-shrink-0">
        <button @click="$emit('close')"
          class="px-4 py-2 text-xs font-semibold text-slate-700 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 rounded-lg">
          Close
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useToast } from 'vue-toastification'
import { useAuthStore } from '@/stores/auth'
import { doctorAPI } from '@/services/api'
import {
  X, Pencil, Check, Loader2, XCircle, CheckCircle2, Info,
} from 'lucide-vue-next'

const props = defineProps({
  doctor: { type: Object, required: true },
})

const emit = defineEmits(['close', 'updated'])

const toast = useToast()
const authStore = useAuthStore()

const isAdmin = computed(() => authStore.isAdmin)

const form = ref({
  doctor_name: props.doctor.doctor_name || '',
  phone: props.doctor.phone || '',
})

const saving = ref(false)
const error = ref('')
const success = ref('')

const initial = computed(() => {
  const n = (form.value.doctor_name || props.doctor.doctor_name || '?').trim()
  const clean = n.replace(/^\s*Dr\.?\s*/i, '')
  return clean.charAt(0).toUpperCase() || '?'
})

const hasChanges = computed(() =>
  form.value.doctor_name !== (props.doctor.doctor_name || '') ||
  form.value.phone !== (props.doctor.phone || '')
)

async function save() {
  error.value = ''
  success.value = ''

  if (!form.value.doctor_name || form.value.doctor_name.trim().length < 2) {
    error.value = 'Doctor name must be at least 2 characters.'
    return
  }

  saving.value = true
  try {
    const payload = {}
    if (form.value.doctor_name !== props.doctor.doctor_name) {
      payload.doctor_name = form.value.doctor_name.trim()
    }
    if (form.value.phone !== props.doctor.phone) {
      payload.phone = form.value.phone.trim()
    }

    const res = await doctorAPI.adminUpdate(props.doctor.name, payload)

    if (res?.success) {
      success.value = res.message || 'Updated successfully.'
      toast.success('Doctor updated')
      emit('updated', res.data)
      // Use requestAnimationFrame instead of setTimeout to avoid leaks during unmount
      emit('close')
    } else {
      error.value = res?.error || 'Update failed.'
      toast.error(error.value)
    }
  } catch (e) {
    error.value = e?.message || 'Network error.'
    toast.error(error.value)
  } finally {
    saving.value = false
  }
}

function formatFee(v) {
  if (v === null || v === undefined || v === '') return '—'
  const n = Number(v)
  if (isNaN(n)) return v
  return `₹${n.toLocaleString('en-IN')}`
}
</script>
