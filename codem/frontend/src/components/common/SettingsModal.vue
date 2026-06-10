<template>
  <Teleport to="body">
    <transition name="settings-modal">
      <div
        v-if="show"
        class="fixed inset-0 z-50 overflow-y-auto"
        @click.self="close"
      >
        <!-- Backdrop -->
        <div class="fixed inset-0 bg-slate-900/70 backdrop-blur-sm" @click="close" />

        <!-- Modal container -->
        <div class="flex min-h-full items-center justify-center p-4">
          <div
            class="relative bg-white dark:bg-slate-900 rounded-2xl shadow-2xl w-full max-w-2xl my-6 overflow-hidden border border-slate-200 dark:border-slate-700"
            @click.stop
          >
            <!-- ─────────── Header ─────────── -->
            <div class="flex items-center justify-between px-6 py-4 border-b border-slate-200 dark:border-slate-700">
              <div class="flex items-center gap-3">
                <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center shadow-md">
                  <SettingsIcon class="w-5 h-5 text-white" />
                </div>
                <div>
                  <h2 class="text-base font-bold text-slate-900 dark:text-slate-100">Settings</h2>
                  <p class="text-[11px] text-slate-500 dark:text-slate-400">Manage your account</p>
                </div>
              </div>
              <button
                type="button"
                @click="close"
                class="w-8 h-8 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800 flex items-center justify-center text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 transition-colors"
                aria-label="Close"
              >
                <X class="w-4 h-4" />
              </button>
            </div>

            <!-- ─────────── Body (scrollable) ─────────── -->
            <div class="p-6 space-y-6 max-h-[70vh] overflow-y-auto">

              <!-- ┄┄┄┄┄┄ Profile Section ┄┄┄┄┄┄ -->
              <section>
                <div class="flex items-center gap-2 mb-3">
                  <User class="w-4 h-4 text-blue-600 dark:text-blue-400" />
                  <h3 class="text-sm font-bold text-slate-900 dark:text-slate-100">Profile Information</h3>
                </div>
                <p class="text-xs text-slate-500 dark:text-slate-400 mb-4">Your account details (read-only)</p>

                <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
                  <div>
                    <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1.5 uppercase tracking-wider">Name</label>
                    <input
                      :value="authStore.user?.full_name || authStore.user?.first_name || '—'"
                      readonly
                      class="w-full px-3 py-2 border border-slate-200 dark:border-slate-700 rounded-lg bg-slate-50 dark:bg-slate-800 text-sm text-slate-700 dark:text-slate-200"
                    />
                  </div>
                  <div>
                    <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1.5 uppercase tracking-wider">Email</label>
                    <input
                      :value="authStore.user?.email || '—'"
                      readonly
                      class="w-full px-3 py-2 border border-slate-200 dark:border-slate-700 rounded-lg bg-slate-50 dark:bg-slate-800 text-sm font-mono text-slate-700 dark:text-slate-200"
                    />
                  </div>
                  <div>
                    <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1.5 uppercase tracking-wider">Role</label>
                    <input
                      :value="authStore.role || '—'"
                      readonly
                      class="w-full px-3 py-2 border border-slate-200 dark:border-slate-700 rounded-lg bg-slate-50 dark:bg-slate-800 text-sm text-slate-700 dark:text-slate-200"
                    />
                  </div>
                  <div v-if="authStore.doctorId">
                    <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1.5 uppercase tracking-wider">Doctor ID</label>
                    <input
                      :value="authStore.doctorId"
                      readonly
                      class="w-full px-3 py-2 border border-slate-200 dark:border-slate-700 rounded-lg bg-slate-50 dark:bg-slate-800 text-sm font-mono text-slate-700 dark:text-slate-200"
                    />
                  </div>
                </div>

                <div class="mt-3 p-2.5 bg-blue-50 dark:bg-blue-950/40 border border-blue-200 dark:border-blue-900/50 rounded-lg flex items-start gap-2">
                  <Info class="w-3.5 h-3.5 text-blue-600 dark:text-blue-300 flex-shrink-0 mt-0.5" />
                  <p class="text-[11px] text-blue-800 dark:text-blue-200">
                    To change your name or email, please contact your administrator.
                  </p>
                </div>
              </section>

              <!-- ┄┄┄┄┄┄ Divider ┄┄┄┄┄┄ -->
              <div class="border-t border-slate-200 dark:border-slate-700"></div>

              <!-- ┄┄┄┄┄┄ Change Password Section ┄┄┄┄┄┄ -->
              <section>
                <div class="flex items-center gap-2 mb-3">
                  <Lock class="w-4 h-4 text-amber-600 dark:text-amber-400" />
                  <h3 class="text-sm font-bold text-slate-900 dark:text-slate-100">Change Password</h3>
                </div>
                <p class="text-xs text-slate-500 dark:text-slate-400 mb-4">Update your account password</p>

                <form @submit.prevent="handleChangePassword" class="space-y-3">
                  <!-- Current password -->
                  <div>
                    <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1.5 uppercase tracking-wider">Current Password</label>
                    <div class="relative">
                      <input
                        v-model="form.current"
                        :type="show.current ? 'text' : 'password'"
                        required
                        autocomplete="current-password"
                        class="w-full px-3 py-2 pr-10 border border-slate-300 dark:border-slate-700 rounded-lg bg-white dark:bg-slate-900 text-sm text-slate-900 dark:text-slate-100 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                      <button
                        type="button"
                        @click="show.current = !show.current"
                        class="absolute right-2 top-1/2 -translate-y-1/2 p-1 text-slate-500 hover:text-slate-700 dark:hover:text-slate-200"
                        aria-label="Toggle visibility"
                      >
                        <component :is="show.current ? EyeOff : Eye" class="w-4 h-4" />
                      </button>
                    </div>
                  </div>

                  <!-- New password -->
                  <div>
                    <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1.5 uppercase tracking-wider">New Password</label>
                    <div class="relative">
                      <input
                        v-model="form.next"
                        :type="show.next ? 'text' : 'password'"
                        required
                        minlength="6"
                        autocomplete="new-password"
                        class="w-full px-3 py-2 pr-10 border border-slate-300 dark:border-slate-700 rounded-lg bg-white dark:bg-slate-900 text-sm text-slate-900 dark:text-slate-100 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                      <button
                        type="button"
                        @click="show.next = !show.next"
                        class="absolute right-2 top-1/2 -translate-y-1/2 p-1 text-slate-500 hover:text-slate-700 dark:hover:text-slate-200"
                        aria-label="Toggle visibility"
                      >
                        <component :is="show.next ? EyeOff : Eye" class="w-4 h-4" />
                      </button>
                    </div>
                    <p class="mt-1 text-[11px] text-slate-500 dark:text-slate-400">At least 6 characters. Must differ from current.</p>
                  </div>

                  <!-- Confirm password -->
                  <div>
                    <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1.5 uppercase tracking-wider">Confirm New Password</label>
                    <input
                      v-model="form.confirm"
                      type="password"
                      required
                      minlength="6"
                      autocomplete="new-password"
                      class="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-lg bg-white dark:bg-slate-900 text-sm text-slate-900 dark:text-slate-100 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                    <p
                      v-if="form.confirm && form.next && form.confirm !== form.next"
                      class="mt-1 text-[11px] text-red-600 dark:text-red-400 font-semibold inline-flex items-center gap-1"
                    >
                      <AlertTriangle class="w-3 h-3" /> Passwords do not match
                    </p>
                  </div>

                  <!-- Inline messages -->
                  <div
                    v-if="error"
                    class="p-2.5 bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900/50 rounded-lg flex items-start gap-2"
                  >
                    <XCircle class="w-4 h-4 text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" />
                    <p class="text-sm text-red-700 dark:text-red-300">{{ error }}</p>
                  </div>
                  <div
                    v-if="success"
                    class="p-2.5 bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-900/50 rounded-lg flex items-start gap-2"
                  >
                    <CheckCircle2 class="w-4 h-4 text-emerald-600 dark:text-emerald-400 flex-shrink-0 mt-0.5" />
                    <p class="text-sm text-emerald-700 dark:text-emerald-300">{{ success }}</p>
                  </div>

                  <div class="flex justify-end gap-2 pt-1">
                    <button
                      type="button"
                      @click="resetForm"
                      class="px-4 py-2 text-xs font-bold text-slate-700 dark:text-slate-200 bg-white dark:bg-slate-900 border border-slate-300 dark:border-slate-700 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-800"
                    >
                      Reset
                    </button>
                    <button
                      type="submit"
                      :disabled="loading || !canSubmit"
                      class="inline-flex items-center gap-1.5 px-5 py-2 text-xs font-bold text-white bg-blue-600 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      <Lock class="w-3.5 h-3.5" />
                      {{ loading ? 'Updating...' : 'Update Password' }}
                    </button>
                  </div>
                </form>
              </section>
            </div>
          </div>
        </div>
      </div>
    </transition>
  </Teleport>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useToast } from 'vue-toastification'
import { useAuthStore } from '@/stores/auth'
import { authAPI } from '@/services/api'
import {
  Settings as SettingsIcon,
  X,
  User,
  Lock,
  Info,
  Eye,
  EyeOff,
  AlertTriangle,
  XCircle,
  CheckCircle2,
} from 'lucide-vue-next'

const props = defineProps({
  show: { type: Boolean, default: false },
})
const emit = defineEmits(['close'])
const close = () => {
  console.log('🔴 [MODAL] close() called at', new Date().toISOString())
  emit('close')
  console.log('🔴 [MODAL] emit close fired')
}

const toast = useToast()
const authStore = useAuthStore()

// ── Password change form ──
const loading = ref(false)
const error = ref('')
const success = ref('')
const form = ref({ current: '', next: '', confirm: '' })
const show = ref({ current: false, next: false })

const canSubmit = computed(() => {
  return (
    form.value.current &&
    form.value.next &&
    form.value.confirm &&
    form.value.next === form.value.confirm &&
    form.value.next !== form.value.current &&
    form.value.next.length >= 6
  )
})

const resetForm = () => {
  form.value = { current: '', next: '', confirm: '' }
  show.value = { current: false, next: false }
  error.value = ''
  success.value = ''
}

// Reset the form every time the modal is freshly opened.
watch(
  () => props.show,
  (open) => {
    if (open) resetForm()
  }
)

const handleChangePassword = async () => {
  error.value = ''
  success.value = ''

  if (form.value.next !== form.value.confirm) {
    error.value = 'New password and confirmation do not match.'
    return
  }
  if (form.value.next === form.value.current) {
    error.value = 'New password must be different from current password.'
    return
  }
  if (form.value.next.length < 6) {
    error.value = 'New password must be at least 6 characters.'
    return
  }

  loading.value = true
  try {
    const res = await authAPI.changePassword(form.value.current, form.value.next)
    if (res?.success) {
      success.value = res.message || 'Password updated successfully.'
      toast.success('Password updated successfully')
      form.value = { current: '', next: '', confirm: '' }
    } else {
      error.value = res?.error || 'Failed to update password.'
    }
  } catch (e) {
    error.value = e?.message || 'Network error. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.settings-modal-enter-active,
.settings-modal-leave-active {
  transition: opacity 0.2s ease;
}
.settings-modal-enter-from,
.settings-modal-leave-to {
  opacity: 0;
}
</style>
