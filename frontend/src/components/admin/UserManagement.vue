<template>
  <div class="space-y-4">

    <!-- Header -->
    <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
      <div>
        <h3 class="text-lg font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
          <ShieldCheck class="w-5 h-5 text-violet-600 dark:text-violet-400" />
          User Management
        </h3>
        <p class="text-sm text-slate-500 dark:text-slate-400 mt-0.5">
          Manage user accounts — change email, reset password, enable/disable
        </p>
      </div>
      <button
        @click="loadUsers"
        :disabled="loading"
        class="px-3 py-2 text-xs font-semibold text-slate-700 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 rounded-lg flex items-center gap-2 disabled:opacity-50"
      >
        <RefreshCw :class="['w-3.5 h-3.5', loading && 'animate-spin']" />
        Refresh
      </button>
    </div>

    <!-- Filters -->
    <div class="flex flex-col sm:flex-row gap-2">
      <div class="relative flex-1">
        <Search class="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
        <input
          v-model="searchQuery"
          @input="onSearchInput"
          type="text"
          placeholder="Search by name or email..."
          class="w-full pl-9 pr-3 py-2.5 text-sm rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 placeholder:text-slate-400 focus:outline-none focus:border-violet-500 dark:focus:border-violet-500"
        />
      </div>
      <select
        v-model="roleFilter"
        @change="loadUsers"
        class="px-3 py-2.5 text-sm rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 focus:outline-none focus:border-violet-500"
      >
        <option value="">All Roles</option>
        <option v-for="r in availableRoles" :key="r" :value="r">{{ r }}</option>
      </select>
    </div>

    <!-- Loading state -->
    <div v-if="loading && users.length === 0" class="py-12 text-center text-sm text-slate-500 dark:text-slate-400">
      <Loader2 class="w-6 h-6 animate-spin mx-auto mb-2" />
      Loading users...
    </div>

    <!-- Empty -->
    <div v-else-if="users.length === 0" class="py-12 text-center text-sm text-slate-500 dark:text-slate-400 border border-dashed border-slate-200 dark:border-slate-700 rounded-lg">
      <Users class="w-8 h-8 mx-auto mb-2 text-slate-400" />
      No users match your filter
    </div>

    <!-- User list -->
    <div v-else class="space-y-2">
      <div
        v-for="user in users"
        :key="user.name"
        :class="['flex items-center gap-3 p-3 rounded-lg border transition-colors',
          user.enabled
            ? 'bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 hover:border-violet-300 dark:hover:border-violet-700'
            : 'bg-slate-50 dark:bg-slate-900/50 border-slate-200 dark:border-slate-700 opacity-70']"
      >
        <!-- Avatar -->
        <div class="w-10 h-10 rounded-lg bg-gradient-to-br from-violet-500 to-indigo-600 flex items-center justify-center text-white font-bold flex-shrink-0">
          {{ initial(user.full_name || user.email) }}
        </div>

        <!-- User info -->
        <div class="flex-1 min-w-0">
          <div class="flex items-center gap-2 flex-wrap">
            <p class="text-sm font-semibold text-slate-900 dark:text-slate-100 truncate">
              {{ user.full_name || user.first_name || user.email }}
            </p>
            <span :class="['text-[10px] font-bold px-1.5 py-0.5 rounded uppercase tracking-wider',
              roleBadgeClasses(user.primary_role)]">
              {{ user.primary_role || 'No Role' }}
            </span>
            <span v-if="!user.enabled" class="text-[10px] font-bold px-1.5 py-0.5 rounded bg-red-100 dark:bg-red-950/40 text-red-700 dark:text-red-300 uppercase tracking-wider">
              Disabled
            </span>
            <span v-if="user.is_self" class="text-[10px] font-bold px-1.5 py-0.5 rounded bg-violet-100 dark:bg-violet-950/40 text-violet-700 dark:text-violet-300 uppercase tracking-wider">
              You
            </span>
          </div>
          <p class="text-xs text-slate-500 dark:text-slate-400 mt-0.5 truncate">
            {{ user.email }}
            <span v-if="user.last_login" class="text-slate-400 dark:text-slate-500">
              · Last login: {{ formatDate(user.last_login) }}
            </span>
          </p>
        </div>

        <!-- Actions -->
        <div class="flex items-center gap-1.5 flex-shrink-0">
          <button
            v-if="!user.is_self"
            @click="openEdit(user)"
            class="px-2.5 py-1.5 text-xs font-semibold text-violet-700 dark:text-violet-300 bg-violet-50 dark:bg-violet-950/40 hover:bg-violet-100 dark:hover:bg-violet-900/40 rounded-md flex items-center gap-1"
            title="Edit email or password"
          >
            <Pencil class="w-3 h-3" /> Edit
          </button>
          <button
            v-if="!user.is_self"
            @click="toggleStatus(user)"
            :class="['px-2.5 py-1.5 text-xs font-semibold rounded-md flex items-center gap-1',
              user.enabled
                ? 'text-amber-700 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/40 hover:bg-amber-100 dark:hover:bg-amber-900/40'
                : 'text-emerald-700 dark:text-emerald-300 bg-emerald-50 dark:bg-emerald-950/40 hover:bg-emerald-100 dark:hover:bg-emerald-900/40']"
            :title="user.enabled ? 'Disable user' : 'Enable user'"
          >
            <component :is="user.enabled ? PowerOff : Power" class="w-3 h-3" />
            {{ user.enabled ? 'Disable' : 'Enable' }}
          </button>
        </div>
      </div>
    </div>

    <!-- Edit modal -->
    <UserEditModal
      v-if="editingUser"
      :user="editingUser"
      @close="editingUser = null"
      @updated="onUserUpdated"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useToast } from 'vue-toastification'
import { adminAPI } from '@/services/api'
import UserEditModal from './UserEditModal.vue'
import {
  ShieldCheck, RefreshCw, Search, Loader2, Users,
  Pencil, Power, PowerOff,
} from 'lucide-vue-next'
import dayjs from 'dayjs'

const toast = useToast()

const users = ref([])
const loading = ref(false)
const searchQuery = ref('')
const roleFilter = ref('')
const editingUser = ref(null)

const availableRoles = computed(() => {
  const set = new Set()
  users.value.forEach(u => u.primary_role && set.add(u.primary_role))
  return [...set].sort()
})

let searchTimer = null
function onSearchInput() {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(loadUsers, 350)  // debounce
}

async function loadUsers() {
  loading.value = true
  try {
    const res = await adminAPI.listUsers(roleFilter.value || null, searchQuery.value || null)
    if (res?.success) {
      users.value = res.users || []
    } else {
      toast.error(res?.error || 'Failed to load users')
    }
  } catch (e) {
    toast.error(e?.message || 'Network error')
  } finally {
    loading.value = false
  }
}

function openEdit(user) {
  editingUser.value = { ...user }
}

function onUserUpdated() {
  editingUser.value = null
  loadUsers()
}

async function toggleStatus(user) {
  const action = user.enabled ? 'disable' : 'enable'
  if (!confirm(`Are you sure you want to ${action} ${user.full_name || user.email}?`)) return

  try {
    const res = await adminAPI.toggleStatus(user.name, !user.enabled)
    if (res?.success) {
      toast.success(`User ${action}d`)
      loadUsers()
    } else {
      toast.error(res?.error || 'Action failed')
    }
  } catch (e) {
    toast.error(e?.message || 'Network error')
  }
}

// ── helpers ──
const initial = (s) => (s || '?').trim().charAt(0).toUpperCase()
const formatDate = (s) => dayjs(s).fromNow ? dayjs(s).format('DD MMM YYYY, HH:mm') : s

function roleBadgeClasses(role) {
  const map = {
    Admin:               'bg-violet-100 dark:bg-violet-950/40 text-violet-700 dark:text-violet-300',
    Doctor:              'bg-blue-100 dark:bg-blue-950/40 text-blue-700 dark:text-blue-300',
    Receptionist:        'bg-emerald-100 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-300',
    'Lab Technician':    'bg-amber-100 dark:bg-amber-950/40 text-amber-700 dark:text-amber-300',
    Pharmacist:          'bg-pink-100 dark:bg-pink-950/40 text-pink-700 dark:text-pink-300',
    'Billing Staff':     'bg-cyan-100 dark:bg-cyan-950/40 text-cyan-700 dark:text-cyan-300',
  }
  return map[role] || 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300'
}

onMounted(loadUsers)
</script>
