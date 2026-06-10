<template>
  <div class="max-w-2xl mx-auto fade-in">

    <!-- ─────────── Page Header ─────────── -->
    <div class="mb-6">
      <div class="flex items-center gap-3">
        <div class="w-11 h-11 rounded-xl bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center shadow-md">
          <SettingsIcon class="w-5 h-5 text-white" />
        </div>
        <div>
          <h2 class="text-2xl font-bold text-slate-900 dark:text-slate-100 tracking-tight">Settings</h2>
          <p class="text-sm text-slate-500 dark:text-slate-400">Manage your account and preferences</p>
        </div>
      </div>
    </div>

    <!-- Animated transition between list view and detail view -->
    <transition :name="transitionName" mode="out-in">

      <!-- ═══════════════════════════════════════════════════════
           VIEW 1: MASTER LIST (default landing)
      ═══════════════════════════════════════════════════════ -->
      <div v-if="activeSection === null" key="list"
        class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl overflow-hidden">

        <button v-for="(item, idx) in menuItems" :key="item.id"
          @click="onItemClick(item)"
          :class="['w-full flex items-center gap-4 px-5 py-4 text-left transition-colors',
            'hover:bg-slate-50 dark:hover:bg-slate-800/60',
            idx < menuItems.length - 1 ? 'border-b border-slate-100 dark:border-slate-800' : '',
            item.destructive ? 'hover:bg-red-50 dark:hover:bg-red-950/30' : '']">

          <!-- Icon chip -->
          <div :class="['w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0', item.iconBg]">
            <component :is="item.icon" :class="['w-5 h-5', item.iconColor]" />
          </div>

          <!-- Label + description -->
          <div class="flex-1 min-w-0">
            <p :class="['text-sm font-semibold',
              item.destructive
                ? 'text-red-700 dark:text-red-300'
                : 'text-slate-900 dark:text-slate-100']">
              {{ item.label }}
            </p>
            <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">{{ resolveDescription(item) }}</p>
          </div>

          <!-- Right-side hint -->
          <ChevronRight class="w-4 h-4 text-slate-400 dark:text-slate-500 flex-shrink-0" />
        </button>
      </div>

      <!-- ═══════════════════════════════════════════════════════
           VIEW 2: PROFILE DETAIL
      ═══════════════════════════════════════════════════════ -->
      <div v-else-if="activeSection === 'profile'" key="profile"
        class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl overflow-hidden">

        <DetailHeader title="Profile Information"
          subtitle="Your account details (read-only)"
          :icon="User" icon-bg="bg-blue-50 dark:bg-blue-950/40"
          icon-color="text-blue-600 dark:text-blue-300"
          @back="back" />

        <div class="p-6 space-y-4">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1.5 uppercase tracking-wider">Name</label>
              <input :value="authStore.user?.full_name || authStore.user?.first_name || '—'" readonly
                class="w-full px-4 py-2.5 border border-slate-200 dark:border-slate-700 rounded-lg bg-slate-50 dark:bg-slate-800 text-sm text-slate-700 dark:text-slate-200" />
            </div>
            <div>
              <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1.5 uppercase tracking-wider">Email</label>
              <input :value="authStore.user?.email || '—'" readonly
                class="w-full px-4 py-2.5 border border-slate-200 dark:border-slate-700 rounded-lg bg-slate-50 dark:bg-slate-800 text-sm font-mono text-slate-700 dark:text-slate-200" />
            </div>
            <div>
              <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1.5 uppercase tracking-wider">Role</label>
              <input :value="authStore.role || '—'" readonly
                class="w-full px-4 py-2.5 border border-slate-200 dark:border-slate-700 rounded-lg bg-slate-50 dark:bg-slate-800 text-sm text-slate-700 dark:text-slate-200" />
            </div>
            <div v-if="authStore.doctorId">
              <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1.5 uppercase tracking-wider">Doctor ID</label>
              <input :value="authStore.doctorId" readonly
                class="w-full px-4 py-2.5 border border-slate-200 dark:border-slate-700 rounded-lg bg-slate-50 dark:bg-slate-800 text-sm font-mono text-slate-700 dark:text-slate-200" />
            </div>
          </div>

          <div class="p-2.5 bg-blue-50 dark:bg-blue-950/40 border border-blue-200 dark:border-blue-900/50 rounded-lg flex items-start gap-2">
            <Info class="w-4 h-4 text-blue-600 dark:text-blue-300 flex-shrink-0 mt-0.5" />
            <p class="text-[11px] text-blue-800 dark:text-blue-200">
              To change your name or email, please contact your administrator.
            </p>
          </div>
        </div>
      </div>

      <!-- ═══════════════════════════════════════════════════════
           VIEW 3: CHANGE PASSWORD DETAIL
      ═══════════════════════════════════════════════════════ -->
      <div v-else-if="activeSection === 'password'" key="password"
        class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl overflow-hidden">

        <DetailHeader title="Change Password"
          subtitle="Update your account password"
          :icon="Lock" icon-bg="bg-amber-50 dark:bg-amber-950/40"
          icon-color="text-amber-600 dark:text-amber-300"
          @back="back" />

        <form @submit.prevent="handleChangePassword" class="p-6 space-y-4">

          <!-- Current -->
          <div>
            <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1.5 uppercase tracking-wider">
              Current Password
            </label>
            <div class="relative">
              <input v-model="form.current" :type="show.current ? 'text' : 'password'" required
                autocomplete="current-password"
                class="w-full px-4 py-2.5 pr-12 border border-slate-300 dark:border-slate-700 rounded-lg bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm" />
              <button type="button" @click="show.current = !show.current"
                class="absolute right-2 top-1/2 -translate-y-1/2 p-1.5 text-slate-500 hover:text-slate-700 dark:hover:text-slate-200 rounded-md hover:bg-slate-100 dark:hover:bg-slate-800">
                <component :is="show.current ? EyeOff : Eye" class="w-4 h-4" />
              </button>
            </div>
          </div>

          <!-- New -->
          <div>
            <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1.5 uppercase tracking-wider">
              New Password
            </label>
            <div class="relative">
              <input v-model="form.next" :type="show.next ? 'text' : 'password'" required minlength="6"
                autocomplete="new-password"
                class="w-full px-4 py-2.5 pr-12 border border-slate-300 dark:border-slate-700 rounded-lg bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm" />
              <button type="button" @click="show.next = !show.next"
                class="absolute right-2 top-1/2 -translate-y-1/2 p-1.5 text-slate-500 hover:text-slate-700 dark:hover:text-slate-200 rounded-md hover:bg-slate-100 dark:hover:bg-slate-800">
                <component :is="show.next ? EyeOff : Eye" class="w-4 h-4" />
              </button>
            </div>
            <p class="mt-1 text-[11px] text-slate-500 dark:text-slate-400">At least 6 characters. Must differ from current.</p>
          </div>

          <!-- Confirm -->
          <div>
            <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1.5 uppercase tracking-wider">
              Confirm New Password
            </label>
            <input v-model="form.confirm" type="password" required minlength="6"
              autocomplete="new-password"
              class="w-full px-4 py-2.5 border border-slate-300 dark:border-slate-700 rounded-lg bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm" />
            <p v-if="form.confirm && form.next && form.confirm !== form.next"
              class="mt-1 text-[11px] text-red-600 dark:text-red-400 font-semibold inline-flex items-center gap-1">
              <AlertTriangle class="w-3 h-3" /> Passwords do not match
            </p>
          </div>

          <!-- Inline messages -->
          <div v-if="error" class="p-3 bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900/50 rounded-lg flex items-start gap-2">
            <XCircle class="w-4 h-4 text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" />
            <p class="text-sm text-red-700 dark:text-red-300">{{ error }}</p>
          </div>
          <div v-if="success" class="p-3 bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-900/50 rounded-lg flex items-start gap-2">
            <CheckCircle2 class="w-4 h-4 text-emerald-600 dark:text-emerald-400 flex-shrink-0 mt-0.5" />
            <p class="text-sm text-emerald-700 dark:text-emerald-300">{{ success }}</p>
          </div>

          <div class="flex justify-end gap-3 pt-2">
            <button type="button" @click="reset"
              class="px-4 py-2 text-sm font-bold text-slate-700 dark:text-slate-200 bg-white dark:bg-slate-900 border border-slate-300 dark:border-slate-700 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-800">
              Reset
            </button>
            <button type="submit" :disabled="loading || !canSubmit"
              class="inline-flex items-center gap-1.5 px-5 py-2 text-sm font-bold text-white bg-blue-600 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed">
              <Lock class="w-4 h-4" />
              {{ loading ? 'Updating...' : 'Update Password' }}
            </button>
          </div>
        </form>
      </div>

      <!-- ═══════════════════════════════════════════════════════
           VIEW 4: APPEARANCE DETAIL
      ═══════════════════════════════════════════════════════ -->
      <div v-else-if="activeSection === 'appearance'" key="appearance"
        class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl overflow-hidden">

        <DetailHeader title="Appearance"
          subtitle="Choose how the app looks"
          :icon="Palette" icon-bg="bg-purple-50 dark:bg-purple-950/40"
          icon-color="text-purple-600 dark:text-purple-300"
          @back="back" />

        <div class="p-6 space-y-5">
          <!-- Theme cards -->
          <div class="grid grid-cols-2 gap-3">
            <button type="button" @click="themeStore.setTheme('light')"
              :class="['relative p-4 rounded-xl border-2 transition-all text-left',
                themeStore.isLight
                  ? 'border-blue-500 bg-blue-50 dark:bg-blue-950/40'
                  : 'border-slate-200 dark:border-slate-700 hover:border-slate-400 dark:hover:border-slate-500']">
              <div class="aspect-video bg-white rounded-md border border-slate-300 mb-3 p-2 flex flex-col gap-1.5 shadow-sm">
                <div class="h-1.5 bg-slate-300 rounded w-1/2"></div>
                <div class="h-1.5 bg-slate-200 rounded w-3/4"></div>
                <div class="flex gap-1 mt-auto">
                  <div class="h-2 w-2 bg-blue-400 rounded"></div>
                  <div class="h-2 w-2 bg-emerald-400 rounded"></div>
                  <div class="h-2 w-2 bg-amber-400 rounded"></div>
                </div>
              </div>
              <div class="flex items-center justify-center gap-1.5">
                <Sun class="w-4 h-4 text-amber-500" />
                <span :class="['text-sm font-semibold', themeStore.isLight ? 'text-blue-700 dark:text-blue-300' : 'text-slate-700 dark:text-slate-200']">
                  Light
                </span>
              </div>
              <div v-if="themeStore.isLight"
                class="absolute top-2 right-2 w-5 h-5 bg-blue-600 rounded-full flex items-center justify-center shadow-md">
                <Check class="w-3 h-3 text-white" />
              </div>
            </button>

            <button type="button" @click="themeStore.setTheme('dark')"
              :class="['relative p-4 rounded-xl border-2 transition-all text-left',
                themeStore.isDark
                  ? 'border-blue-500 bg-blue-50 dark:bg-blue-950/40'
                  : 'border-slate-200 dark:border-slate-700 hover:border-slate-400 dark:hover:border-slate-500']">
              <div class="aspect-video bg-slate-900 rounded-md border border-slate-700 mb-3 p-2 flex flex-col gap-1.5 shadow-sm">
                <div class="h-1.5 bg-slate-600 rounded w-1/2"></div>
                <div class="h-1.5 bg-slate-700 rounded w-3/4"></div>
                <div class="flex gap-1 mt-auto">
                  <div class="h-2 w-2 bg-blue-500 rounded"></div>
                  <div class="h-2 w-2 bg-emerald-500 rounded"></div>
                  <div class="h-2 w-2 bg-amber-500 rounded"></div>
                </div>
              </div>
              <div class="flex items-center justify-center gap-1.5">
                <Moon class="w-4 h-4 text-indigo-400" />
                <span :class="['text-sm font-semibold', themeStore.isDark ? 'text-blue-700 dark:text-blue-300' : 'text-slate-700 dark:text-slate-200']">
                  Dark
                </span>
              </div>
              <div v-if="themeStore.isDark"
                class="absolute top-2 right-2 w-5 h-5 bg-blue-600 rounded-full flex items-center justify-center shadow-md">
                <Check class="w-3 h-3 text-white" />
              </div>
            </button>
          </div>

          <!-- Quick toggle -->
          <div class="pt-4 border-t border-slate-200 dark:border-slate-700">
            <button type="button" @click="themeStore.toggleTheme()"
              class="w-full flex items-center justify-between p-3 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-800/60 transition-colors border border-slate-200 dark:border-slate-700">
              <div class="flex items-center gap-3">
                <component :is="themeStore.isDark ? Moon : Sun" class="w-5 h-5 text-slate-700 dark:text-slate-200" />
                <div class="text-left">
                  <p class="text-sm font-bold text-slate-800 dark:text-slate-100">Current Theme</p>
                  <p class="text-[11px] text-slate-500 dark:text-slate-400">{{ themeStore.isDark ? 'Dark Mode' : 'Light Mode' }}</p>
                </div>
              </div>
              <div :class="['relative w-11 h-6 rounded-full transition-colors',
                themeStore.isDark ? 'bg-blue-600' : 'bg-slate-300 dark:bg-slate-600']">
                <div :class="['absolute top-0.5 w-5 h-5 bg-white rounded-full shadow transition-all duration-300',
                  themeStore.isDark ? 'left-[22px]' : 'left-0.5']"></div>
              </div>
            </button>
          </div>
        </div>
      </div>

    </transition>
  </div>
</template>

<script setup>
import { ref, computed, h } from 'vue'
import { useRouter } from 'vue-router'
import { useToast } from 'vue-toastification'
import { useAuthStore } from '@/stores/auth'
import { useThemeStore } from '@/stores/theme'
import { authAPI } from '@/services/api'
import {
  Settings as SettingsIcon,
  User,
  Lock,
  Palette,
  LogOut,
  ChevronRight,
  ChevronLeft,
  Info,
  Eye,
  EyeOff,
  AlertTriangle,
  XCircle,
  CheckCircle2,
  Sun,
  Moon,
  Check,
} from 'lucide-vue-next'

const router = useRouter()
const toast = useToast()
const authStore = useAuthStore()
const themeStore = useThemeStore()

// ── Master-detail navigation state ──
// null = list view; otherwise the id of the active section ('profile' | 'password' | 'appearance')
const activeSection = ref(null)
const transitionName = ref('slide-forward')

// ── Menu definition ──
const menuItems = [
  {
    id: 'profile',
    label: 'Profile Information',
    description: 'View your account details',
    icon: User,
    iconBg: 'bg-blue-50 dark:bg-blue-950/40',
    iconColor: 'text-blue-600 dark:text-blue-300',
  },
  {
    id: 'password',
    label: 'Change Password',
    description: 'Update your account password',
    icon: Lock,
    iconBg: 'bg-amber-50 dark:bg-amber-950/40',
    iconColor: 'text-amber-600 dark:text-amber-300',
  },
  {
    id: 'appearance',
    label: 'Appearance',
    // Dynamic description below shows "Currently: Light/Dark mode"
    icon: Palette,
    iconBg: 'bg-purple-50 dark:bg-purple-950/40',
    iconColor: 'text-purple-600 dark:text-purple-300',
  },
  {
    id: 'logout',
    label: 'Sign Out',
    description: 'End your current session',
    icon: LogOut,
    iconBg: 'bg-red-50 dark:bg-red-950/40',
    iconColor: 'text-red-600 dark:text-red-300',
    destructive: true,
    instant: true,  // doesn't go to a detail view
  },
]

// Dynamic description (e.g. show current theme on the Appearance row)
const resolveDescription = (item) => {
  if (item.id === 'appearance') {
    return `Currently: ${themeStore.isDark ? 'Dark mode' : 'Light mode'}`
  }
  return item.description
}

const onItemClick = (item) => {
  if (item.instant && item.id === 'logout') {
    return handleLogout()
  }
  transitionName.value = 'slide-forward'
  activeSection.value = item.id
}

const back = () => {
  transitionName.value = 'slide-backward'
  activeSection.value = null
  // Reset password form state when leaving so it's clean next time
  reset()
}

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

const reset = () => {
  form.value = { current: '', next: '', confirm: '' }
  show.value = { current: false, next: false }
  error.value = ''
  success.value = ''
}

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

// ── Logout (instant action from list) ──
const handleLogout = async () => {
  if (window.confirm('Are you sure you want to log out?')) {
    await authStore.logout()
    router.push('/login')
  }
}

// ── Detail-view header component (inline, no separate file) ──
const DetailHeader = {
  name: 'DetailHeader',
  props: {
    title: String,
    subtitle: String,
    icon: { type: [Object, Function], required: true },
    iconBg: String,
    iconColor: String,
  },
  emits: ['back'],
  setup(props, { emit }) {
    return () =>
      h('div', { class: 'px-6 py-4 border-b border-slate-200 dark:border-slate-700 flex items-center gap-3' }, [
        h('button', {
          type: 'button',
          onClick: () => emit('back'),
          class: 'w-8 h-8 rounded-md flex items-center justify-center text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-slate-100 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors',
          'aria-label': 'Back to Settings',
        }, [
          h(ChevronLeft, { class: 'w-5 h-5' }),
        ]),
        h('div', { class: ['w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0', props.iconBg] }, [
          h(props.icon, { class: ['w-5 h-5', props.iconColor] }),
        ]),
        h('div', { class: 'min-w-0' }, [
          h('h3', { class: 'text-base font-bold text-slate-900 dark:text-slate-100 truncate' }, props.title),
          h('p', { class: 'text-xs text-slate-500 dark:text-slate-400 truncate' }, props.subtitle),
        ]),
      ])
  },
}
</script>

<style scoped>
/* Forward navigation (list → detail) */
.slide-forward-enter-active,
.slide-forward-leave-active {
  transition: all 0.25s ease;
}
.slide-forward-enter-from {
  opacity: 0;
  transform: translateX(20px);
}
.slide-forward-leave-to {
  opacity: 0;
  transform: translateX(-20px);
}

/* Backward navigation (detail → list) */
.slide-backward-enter-active,
.slide-backward-leave-active {
  transition: all 0.25s ease;
}
.slide-backward-enter-from {
  opacity: 0;
  transform: translateX(-20px);
}
.slide-backward-leave-to {
  opacity: 0;
  transform: translateX(20px);
}

/* Respect reduced motion */
@media (prefers-reduced-motion: reduce) {
  .slide-forward-enter-active,
  .slide-forward-leave-active,
  .slide-backward-enter-active,
  .slide-backward-leave-active {
    transition: none !important;
  }
}
</style>
