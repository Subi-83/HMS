<template>
  <div class="min-h-screen flex bg-white dark:bg-slate-950 fade-in">

    <!-- ═══════════════════════════════════════════════════════════════
         LEFT PANEL — Branding (Clinical Calm)
    ═══════════════════════════════════════════════════════════════ -->
    <aside class="hidden lg:flex flex-col justify-between relative overflow-hidden w-3/5 p-12
                  bg-gradient-to-br from-teal-50 via-cyan-50 to-blue-50
                  dark:from-slate-900 dark:via-teal-950/30 dark:to-slate-900">

      <!-- Decorative shapes (subtle medical motif) -->
      <div class="absolute -top-24 -right-24 w-96 h-96 rounded-full bg-teal-200/30 dark:bg-teal-500/10 blur-3xl"></div>
      <div class="absolute -bottom-32 -left-16 w-80 h-80 rounded-full bg-cyan-200/30 dark:bg-cyan-500/10 blur-3xl"></div>

      <!-- Subtle grid pattern (clinical feel) -->
      <div class="absolute inset-0 opacity-[0.025] dark:opacity-[0.04]"
           style="background-image: linear-gradient(rgba(15, 118, 110, 0.5) 1px, transparent 1px), linear-gradient(90deg, rgba(15, 118, 110, 0.5) 1px, transparent 1px); background-size: 32px 32px;">
      </div>

      <!-- TOP: Logo + Brand -->
      <div class="relative z-10">
        <div class="flex items-center gap-3">
          <div class="w-12 h-12 rounded-xl bg-gradient-to-br from-teal-500 to-cyan-600 flex items-center justify-center shadow-lg shadow-teal-500/30">
            <Plus class="w-6 h-6 text-white" stroke-width="3" />
          </div>
          <div>
            <h1 class="text-xl font-bold text-slate-900 dark:text-white tracking-tight">Star Hospital</h1>
            <p class="text-[11px] text-teal-700 dark:text-teal-300 font-medium tracking-wider uppercase">Management System</p>
          </div>
        </div>
      </div>

      <!-- MIDDLE: Tagline + Trust indicators -->
      <div class="relative z-10 max-w-md">
        <h2 class="text-4xl xl:text-5xl font-bold text-slate-900 dark:text-white tracking-tight leading-tight">
          Care, <span class="text-teal-600 dark:text-teal-400">simplified.</span>
        </h2>
        <p class="text-base text-slate-600 dark:text-slate-300 mt-4 leading-relaxed">
          Smart hospital management for modern healthcare — from patient records to billing, all in one place.
        </p>

        <!-- Trust badges -->
        <div class="mt-8 space-y-3">
          <div class="flex items-center gap-3 text-sm text-slate-700 dark:text-slate-200">
            <div class="w-8 h-8 rounded-lg bg-teal-100 dark:bg-teal-900/40 flex items-center justify-center flex-shrink-0">
              <ShieldCheck class="w-4 h-4 text-teal-600 dark:text-teal-400" />
            </div>
            <span class="font-medium">Secure encrypted sessions</span>
          </div>
          <div class="flex items-center gap-3 text-sm text-slate-700 dark:text-slate-200">
            <div class="w-8 h-8 rounded-lg bg-teal-100 dark:bg-teal-900/40 flex items-center justify-center flex-shrink-0">
              <Lock class="w-4 h-4 text-teal-600 dark:text-teal-400" />
            </div>
            <span class="font-medium">Role-based access control</span>
          </div>
          <div class="flex items-center gap-3 text-sm text-slate-700 dark:text-slate-200">
            <div class="w-8 h-8 rounded-lg bg-teal-100 dark:bg-teal-900/40 flex items-center justify-center flex-shrink-0">
              <HeartPulse class="w-4 h-4 text-teal-600 dark:text-teal-400" />
            </div>
            <span class="font-medium">Built for healthcare workflows</span>
          </div>
        </div>
      </div>

      <!-- BOTTOM: Version + copyright -->
      <div class="relative z-10 text-[11px] text-slate-500 dark:text-slate-500 font-medium">
        Star Hospital Management System · v1.0
      </div>
    </aside>

    <!-- ═══════════════════════════════════════════════════════════════
         RIGHT PANEL — Login Form
    ═══════════════════════════════════════════════════════════════ -->
    <main class="flex-1 flex flex-col">

      <!-- Top bar (theme toggle) -->
      <div class="flex justify-end p-4">
        <button @click="toggleTheme"
          class="w-9 h-9 rounded-lg flex items-center justify-center text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
          :title="isDark ? 'Switch to light mode' : 'Switch to dark mode'">
          <Sun v-if="isDark" class="w-4 h-4" />
          <Moon v-else class="w-4 h-4" />
        </button>
      </div>

      <!-- Form (centered vertically) -->
      <div class="flex-1 flex items-center justify-center px-6 pb-12">
        <div class="w-full max-w-sm">

          <!-- Mobile-only logo (hidden on lg+) -->
          <div class="lg:hidden flex items-center gap-3 mb-8">
            <div class="w-11 h-11 rounded-xl bg-gradient-to-br from-teal-500 to-cyan-600 flex items-center justify-center shadow-md">
              <Plus class="w-5 h-5 text-white" stroke-width="3" />
            </div>
            <div>
              <h1 class="text-lg font-bold text-slate-900 dark:text-white tracking-tight">Star Hospital</h1>
              <p class="text-[10px] text-teal-700 dark:text-teal-300 font-medium uppercase tracking-wider">Management System</p>
            </div>
          </div>

          <!-- Heading -->
          <h2 class="text-2xl font-bold text-slate-900 dark:text-white tracking-tight">Welcome back</h2>
          <p class="text-sm text-slate-500 dark:text-slate-400 mt-1">Sign in to your account to continue</p>

          <!-- Form -->
          <form @submit.prevent="handleLogin" class="mt-7 space-y-4">

            <!-- Email -->
            <div>
              <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider mb-1.5">
                Email
              </label>
              <div class="relative">
                <Mail class="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 pointer-events-none" />
                <input v-model="email" type="email" required autocomplete="email"
                  placeholder="you@hospital.com"
                  class="w-full pl-10 pr-3 py-2.5 text-sm rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 placeholder:text-slate-400 focus:outline-none focus:border-teal-500 dark:focus:border-teal-500 focus:ring-2 focus:ring-teal-500/20 transition-all" />
              </div>
            </div>

            <!-- Password -->
            <div>
              <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider mb-1.5">
                Password
              </label>
              <div class="relative">
                <Lock class="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 pointer-events-none" />
                <input v-model="password" :type="showPassword ? 'text' : 'password'" required autocomplete="current-password"
                  placeholder="••••••••"
                  class="w-full pl-10 pr-10 py-2.5 text-sm rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 placeholder:text-slate-400 focus:outline-none focus:border-teal-500 dark:focus:border-teal-500 focus:ring-2 focus:ring-teal-500/20 transition-all" />
                <button type="button" @click="showPassword = !showPassword"
                  class="absolute right-2 top-1/2 -translate-y-1/2 p-1.5 text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 rounded-md hover:bg-slate-100 dark:hover:bg-slate-800">
                  <component :is="showPassword ? EyeOff : Eye" class="w-4 h-4" />
                </button>
              </div>
            </div>

            <!-- Error message -->
            <div v-if="error" class="p-3 bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900/50 rounded-lg flex items-start gap-2">
              <AlertCircle class="w-4 h-4 text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" />
              <p class="text-xs text-red-700 dark:text-red-300">{{ error }}</p>
            </div>

            <!-- Sign in button -->
            <button type="submit" :disabled="loading"
              class="w-full py-2.5 bg-teal-600 hover:bg-teal-700 active:scale-[0.98] text-white text-sm font-bold rounded-lg shadow-md shadow-teal-600/20 transition-all disabled:opacity-60 disabled:cursor-not-allowed flex items-center justify-center gap-2">
              <Loader2 v-if="loading" class="w-4 h-4 animate-spin" />
              <span>{{ loading ? 'Signing in...' : 'Sign In' }}</span>
            </button>

            <!-- Forgot password (placeholder link) -->
            <div class="text-center">
              <a href="#" class="text-xs text-slate-500 dark:text-slate-400 hover:text-teal-600 dark:hover:text-teal-400 transition-colors">
                Forgot your password?
              </a>
            </div>
          </form>

          <!-- ═══════════════════════════════════════════════════════
               DEMO ACCOUNTS — Collapsible accordion (separate section)
          ═══════════════════════════════════════════════════════ -->
          <div class="mt-8 pt-6 border-t border-slate-200 dark:border-slate-800">

            <button @click="demoOpen = !demoOpen"
              class="w-full flex items-center justify-between px-3 py-2 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-800/40 transition-colors group">
              <div class="flex items-center gap-2">
                <FlaskConical class="w-3.5 h-3.5 text-slate-500 dark:text-slate-400" />
                <span class="text-[11px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider">
                  Demo Accounts
                </span>
                <span class="text-[10px] text-slate-400 dark:text-slate-500 font-medium normal-case tracking-normal">· for testing</span>
              </div>
              <ChevronDown :class="['w-4 h-4 text-slate-400 transition-transform duration-200', demoOpen && 'rotate-180']" />
            </button>

            <div v-if="demoOpen" class="mt-3 grid grid-cols-3 gap-2 demo-fade">
              <button v-for="d in demoAccounts" :key="d.email"
                @click="quickLogin(d.email, d.password)"
                :disabled="loading"
                :class="['group/d p-2.5 text-center rounded-lg border bg-white dark:bg-slate-900 transition-all disabled:opacity-50',
                  d.colorRing]">
                <div :class="['w-7 h-7 rounded-md mx-auto flex items-center justify-center transition-transform group-hover/d:scale-110', d.iconBg]">
                  <component :is="d.icon" :class="['w-3.5 h-3.5', d.iconColor]" />
                </div>
                <p class="text-[10.5px] font-bold text-slate-700 dark:text-slate-200 mt-1.5">{{ d.label }}</p>
              </button>
            </div>
          </div>

          <!-- Secure footer -->
          <div class="mt-6 flex items-center justify-center gap-1.5 text-[10.5px] text-slate-400 dark:text-slate-500">
            <Shield class="w-3 h-3" />
            <span>Secure session · End-to-end encrypted</span>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import {
  Plus, ShieldCheck, Shield, Lock, HeartPulse, Mail,
  Eye, EyeOff, AlertCircle, Loader2, ChevronDown, FlaskConical,
  Sun, Moon,
  Crown, ClipboardList, Stethoscope, Pill, Receipt,
} from 'lucide-vue-next'

const router = useRouter()
const authStore = useAuthStore()

const email = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)
const showPassword = ref(false)
const demoOpen = ref(false)

// ── Demo accounts (data-driven now, professional icons) ──
const demoAccounts = [
  {
    email: 'admin@a2bhospital.com', password: 'admin@123',
    label: 'Admin', icon: Crown,
    iconBg: 'bg-violet-100 dark:bg-violet-900/40',
    iconColor: 'text-violet-600 dark:text-violet-300',
    colorRing: 'border-slate-200 dark:border-slate-700 hover:border-violet-400 dark:hover:border-violet-500 hover:bg-violet-50/40 dark:hover:bg-violet-900/20',
  },
  {
    email: 'reception@a2bhospital.com', password: 'reception@123',
    label: 'Reception', icon: ClipboardList,
    iconBg: 'bg-emerald-100 dark:bg-emerald-900/40',
    iconColor: 'text-emerald-600 dark:text-emerald-300',
    colorRing: 'border-slate-200 dark:border-slate-700 hover:border-emerald-400 dark:hover:border-emerald-500 hover:bg-emerald-50/40 dark:hover:bg-emerald-900/20',
  },
  {
    email: 'dr.rajesh@a2bhospital.com', password: 'doctor@123',
    label: 'Doctor', icon: Stethoscope,
    iconBg: 'bg-blue-100 dark:bg-blue-900/40',
    iconColor: 'text-blue-600 dark:text-blue-300',
    colorRing: 'border-slate-200 dark:border-slate-700 hover:border-blue-400 dark:hover:border-blue-500 hover:bg-blue-50/40 dark:hover:bg-blue-900/20',
  },
  {
    email: 'lab@a2bhospital.com', password: 'lab@123',
    label: 'Lab Tech', icon: FlaskConical,
    iconBg: 'bg-amber-100 dark:bg-amber-900/40',
    iconColor: 'text-amber-600 dark:text-amber-300',
    colorRing: 'border-slate-200 dark:border-slate-700 hover:border-amber-400 dark:hover:border-amber-500 hover:bg-amber-50/40 dark:hover:bg-amber-900/20',
  },
  {
    email: 'pharmacy@a2bhospital.com', password: 'pharmacy@123',
    label: 'Pharmacy', icon: Pill,
    iconBg: 'bg-pink-100 dark:bg-pink-900/40',
    iconColor: 'text-pink-600 dark:text-pink-300',
    colorRing: 'border-slate-200 dark:border-slate-700 hover:border-pink-400 dark:hover:border-pink-500 hover:bg-pink-50/40 dark:hover:bg-pink-900/20',
  },
  {
    email: 'billing@a2bhospital.com', password: 'billing@123',
    label: 'Billing', icon: Receipt,
    iconBg: 'bg-cyan-100 dark:bg-cyan-900/40',
    iconColor: 'text-cyan-600 dark:text-cyan-300',
    colorRing: 'border-slate-200 dark:border-slate-700 hover:border-cyan-400 dark:hover:border-cyan-500 hover:bg-cyan-50/40 dark:hover:bg-cyan-900/20',
  },
]

// ── Theme toggle (uses Tailwind dark class on <html>) ──
const isDark = ref(false)

onMounted(() => {
  // Read current theme state
  isDark.value = document.documentElement.classList.contains('dark')
})

function toggleTheme() {
  isDark.value = !isDark.value
  document.documentElement.classList.toggle('dark', isDark.value)
  // Persist (optional — uses your existing theme key if you have one)
  try {
    localStorage.setItem('theme', isDark.value ? 'dark' : 'light')
  } catch {}
}

// ── Login handler (unchanged logic — preserved exactly) ──
const handleLogin = async () => {
  error.value = ''
  loading.value = true
  try {
    const res = await authStore.login(email.value, password.value)
    if (res?.success) {
      router.push(authStore.homeRoute || '/')
    } else {
      error.value = res?.error || 'Login failed. Please check your credentials.'
    }
  } catch (e) {
    error.value = e?.message || 'Login failed. Please try again.'
  } finally {
    loading.value = false
  }
}

const quickLogin = (e, p) => {
  email.value = e
  password.value = p
  handleLogin()
}
</script>

<style scoped>
.fade-in {
  animation: fadeIn 250ms ease-out;
}
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(6px); }
  to   { opacity: 1; transform: translateY(0); }
}

.demo-fade {
  animation: demoFade 200ms ease-out;
}
@keyframes demoFade {
  from { opacity: 0; transform: translateY(-4px); }
  to   { opacity: 1; transform: translateY(0); }
}
</style>
