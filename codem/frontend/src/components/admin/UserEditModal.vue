<template>
  <div
    class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4"
    @click.self="$emit('close')"
  >
    <div class="w-full max-w-md bg-white dark:bg-slate-900 rounded-2xl shadow-2xl border border-slate-200 dark:border-slate-700 overflow-hidden">

      <!-- Header -->
      <div class="px-5 py-4 border-b border-slate-200 dark:border-slate-700 flex items-center justify-between">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 rounded-lg bg-gradient-to-br from-violet-500 to-indigo-600 flex items-center justify-center text-white font-bold flex-shrink-0">
            {{ (user.full_name || user.email).charAt(0).toUpperCase() }}
          </div>
          <div class="min-w-0">
            <h3 class="text-base font-bold text-slate-900 dark:text-slate-100 truncate">
              {{ user.full_name || user.email }}
            </h3>
            <p class="text-xs text-slate-500 dark:text-slate-400 truncate">{{ user.email }}</p>
          </div>
        </div>
        <button @click="$emit('close')" class="text-slate-400 hover:text-slate-700 dark:hover:text-slate-200">
          <X class="w-5 h-5" />
        </button>
      </div>

      <!-- Tabs -->
      <div class="flex border-b border-slate-200 dark:border-slate-700">
        <button
          v-for="t in tabs"
          :key="t.key"
          @click="activeTab = t.key"
          :class="['flex-1 py-2.5 text-xs font-bold uppercase tracking-wider transition-colors',
            activeTab === t.key
              ? 'text-violet-700 dark:text-violet-300 border-b-2 border-violet-600'
              : 'text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-slate-200']"
        >
          <component :is="t.icon" class="w-3.5 h-3.5 inline -mt-0.5 mr-1" />
          {{ t.label }}
        </button>
      </div>

      <!-- Body -->
      <div class="p-5 space-y-4">

        <!-- EMAIL TAB -->
        <div v-if="activeTab === 'email'" class="space-y-3">
          <div>
            <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider mb-1.5">Current Email</label>
            <input
              :value="user.email"
              readonly
              class="w-full px-3 py-2.5 text-sm rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-slate-500 dark:text-slate-400 cursor-not-allowed"
            />
          </div>
          <div>
            <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider mb-1.5">New Email</label>
            <input
              v-model="newEmail"
              type="email"
              placeholder="new.email@example.com"
              class="w-full px-3 py-2.5 text-sm rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 focus:outline-none focus:border-violet-500"
            />
          </div>

          <div class="p-3 bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-900/50 rounded-lg flex items-start gap-2">
            <AlertTriangle class="w-4 h-4 text-amber-600 dark:text-amber-400 flex-shrink-0 mt-0.5" />
            <p class="text-xs text-amber-700 dark:text-amber-300">
              The user will need to use this new email to log in.
            </p>
          </div>

          <button
            @click="saveEmail"
            :disabled="saving || !newEmail || newEmail === user.email"
            class="w-full py-2.5 text-sm font-bold text-white bg-violet-600 hover:bg-violet-700 disabled:opacity-50 disabled:cursor-not-allowed rounded-lg flex items-center justify-center gap-2"
          >
            <Loader2 v-if="saving" class="w-4 h-4 animate-spin" />
            <Check v-else class="w-4 h-4" />
            Update Email
          </button>
        </div>

        <!-- PASSWORD TAB -->
        <div v-if="activeTab === 'password'" class="space-y-3">
          <div>
            <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider mb-1.5">New Password</label>
            <div class="relative">
              <input
                v-model="newPassword"
                :type="showPassword ? 'text' : 'password'"
                placeholder="Min. 6 characters"
                class="w-full px-3 py-2.5 pr-10 text-sm rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 focus:outline-none focus:border-violet-500"
              />
              <button
                type="button"
                @click="showPassword = !showPassword"
                class="absolute right-2 top-1/2 -translate-y-1/2 p-1.5 text-slate-400 hover:text-slate-700 dark:hover:text-slate-200"
              >
                <component :is="showPassword ? EyeOff : Eye" class="w-4 h-4" />
              </button>
            </div>
            <p v-if="newPassword && newPassword.length < 6" class="text-[11px] text-red-600 dark:text-red-400 mt-1">
              Password must be at least 6 characters
            </p>
          </div>

          <div>
            <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider mb-1.5">Confirm Password</label>
            <input
              v-model="confirmPassword"
              :type="showPassword ? 'text' : 'password'"
              placeholder="Re-enter password"
              class="w-full px-3 py-2.5 text-sm rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 focus:outline-none focus:border-violet-500"
            />
            <p v-if="confirmPassword && confirmPassword !== newPassword" class="text-[11px] text-red-600 dark:text-red-400 mt-1">
              Passwords don't match
            </p>
          </div>

          <div class="p-3 bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900/50 rounded-lg flex items-start gap-2">
            <AlertTriangle class="w-4 h-4 text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" />
            <div class="text-xs text-red-700 dark:text-red-300">
              <p class="font-bold mb-0.5">Important</p>
              <p>This will immediately log the user out and require them to log in with the new password. Share it securely.</p>
            </div>
          </div>

          <button
            @click="savePassword"
            :disabled="saving || !canSavePassword"
            class="w-full py-2.5 text-sm font-bold text-white bg-red-600 hover:bg-red-700 disabled:opacity-50 disabled:cursor-not-allowed rounded-lg flex items-center justify-center gap-2"
          >
            <Loader2 v-if="saving" class="w-4 h-4 animate-spin" />
            <KeyRound v-else class="w-4 h-4" />
            Reset Password
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useToast } from 'vue-toastification'
import { adminAPI } from '@/services/api'
import {
  X, Mail, KeyRound, Check, Loader2, Eye, EyeOff, AlertTriangle,
} from 'lucide-vue-next'

const props = defineProps({
  user: { type: Object, required: true },
})

const emit = defineEmits(['close', 'updated'])

const toast = useToast()

const tabs = [
  { key: 'email', label: 'Email', icon: Mail },
  { key: 'password', label: 'Password', icon: KeyRound },
]
const activeTab = ref('email')

const newEmail = ref(props.user.email)
const newPassword = ref('')
const confirmPassword = ref('')
const showPassword = ref(false)
const saving = ref(false)

const canSavePassword = computed(() =>
  newPassword.value.length >= 6 && newPassword.value === confirmPassword.value
)

async function saveEmail() {
  if (!newEmail.value || newEmail.value === props.user.email) return
  saving.value = true
  try {
    const res = await adminAPI.changeEmail(props.user.name, newEmail.value)
    if (res?.success) {
      toast.success('Email updated successfully')
      emit('updated')
    } else {
      toast.error(res?.error || 'Failed to update email')
    }
  } catch (e) {
    toast.error(e?.message || 'Network error')
  } finally {
    saving.value = false
  }
}

async function savePassword() {
  if (!canSavePassword.value) return
  if (!confirm(`Reset password for ${props.user.full_name || props.user.email}?`)) return

  saving.value = true
  try {
    const res = await adminAPI.changePassword(props.user.name, newPassword.value)
    if (res?.success) {
      toast.success('Password reset successfully')
      emit('updated')
    } else {
      toast.error(res?.error || 'Failed to reset password')
    }
  } catch (e) {
    toast.error(e?.message || 'Network error')
  } finally {
    saving.value = false
  }
}
</script>
