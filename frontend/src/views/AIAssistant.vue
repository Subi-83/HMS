<template>
  <div class="flex h-full w-full bg-white dark:bg-slate-950 fade-in overflow-hidden">

    <!-- ═══════════════════════════════════════════════════════════
         LEFT SIDEBAR — chat history
    ═══════════════════════════════════════════════════════════ -->
    <ChatSidebar
      :sessions="sessions"
      :active-idx="activeSessionIdx"
      :collapsed="sidebarCollapsed"
      :model-label="modelLabel"
      :quota-used="quotaUsed"
      :quota-limit="quotaLimit"
      @new="newSession"
      @switch="switchSession"
      @delete="deleteSession"
      @clear-all="clearChatHistory"
    />

    <!-- ═══════════════════════════════════════════════════════════
         MAIN PANE
    ═══════════════════════════════════════════════════════════ -->
    <div class="flex-1 flex flex-col min-w-0 relative">

      <!-- Top bar (sidebar toggle + title) -->
      <header class="flex items-center justify-between px-4 py-3 border-b border-slate-200 dark:border-slate-800 flex-shrink-0">
        <div class="flex items-center gap-3">
          <button
            @click="sidebarCollapsed = !sidebarCollapsed"
            class="p-2 -ml-2 rounded-lg text-slate-500 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
            :title="sidebarCollapsed ? 'Show sidebar' : 'Hide sidebar'"
          >
            <PanelLeft class="w-4 h-4" />
          </button>
          <div class="flex items-center gap-2.5">
            <div class="w-7 h-7 rounded-lg bg-gradient-to-br from-violet-500 via-fuchsia-500 to-indigo-600 flex items-center justify-center shadow-sm">
              <Sparkles class="w-3.5 h-3.5 text-white" />
            </div>
            <h1 class="text-sm font-semibold text-slate-900 dark:text-slate-100 tracking-tight">
              {{ currentSession?.title || 'AI Assistant' }}
            </h1>
          </div>
        </div>

        <!-- ── Model Selector ── -->
        <div class="flex items-center gap-2">
          <!-- Selector dropdown -->
          <div class="relative">
            <button
              @click="modelDropdownOpen = !modelDropdownOpen"
              class="flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg border text-xs font-medium transition-all
                border-slate-200 dark:border-slate-700
                bg-white dark:bg-slate-800
                text-slate-700 dark:text-slate-300
                hover:border-violet-400 dark:hover:border-violet-500
                hover:bg-violet-50 dark:hover:bg-violet-900/20"
              :title="currentModelInfo?.description || ''"
            >
              <!-- Provider dot -->
              <span :class="[
                'w-1.5 h-1.5 rounded-full flex-shrink-0',
                currentModelInfo?.type === 'local'
                  ? 'bg-emerald-400'
                  : 'bg-blue-400'
              ]" />
              <span class="max-w-[120px] truncate">{{ currentModelInfo?.label || modelLabel }}</span>
              <ChevronDown class="w-3 h-3 text-slate-400 flex-shrink-0" :class="{ 'rotate-180': modelDropdownOpen }" />
            </button>

            <!-- Dropdown panel -->
            <Transition
              enter-active-class="transition ease-out duration-100"
              enter-from-class="opacity-0 scale-95"
              enter-to-class="opacity-100 scale-100"
              leave-active-class="transition ease-in duration-75"
              leave-from-class="opacity-100 scale-100"
              leave-to-class="opacity-0 scale-95"
            >
              <div
                v-if="modelDropdownOpen"
                v-click-outside="() => modelDropdownOpen = false"
                class="absolute right-0 top-full mt-1.5 w-72 rounded-xl border border-slate-200 dark:border-slate-700
                       bg-white dark:bg-slate-800 shadow-lg shadow-slate-200/60 dark:shadow-slate-900/60 z-50 overflow-hidden"
              >
                <!-- Header -->
                <div class="px-3 py-2 border-b border-slate-100 dark:border-slate-700/60">
                  <p class="text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-widest">
                    Select AI Model
                  </p>
                </div>

                <!-- Model list -->
                <div class="p-1.5 space-y-0.5 max-h-72 overflow-y-auto">
                  <button
                    v-for="m in availableModels"
                    :key="m.id"
                    @click="selectModel(m)"
                    :disabled="!m.available || modelSwitching"
                    :class="[
                      'w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-left transition-colors',
                      m.is_current
                        ? 'bg-violet-100 dark:bg-violet-900/40'
                        : m.available
                          ? 'hover:bg-slate-50 dark:hover:bg-slate-700/60'
                          : 'opacity-40 cursor-not-allowed',
                    ]"
                  >
                    <!-- Provider icon -->
                    <div :class="[
                      'w-7 h-7 rounded-lg flex items-center justify-center flex-shrink-0 text-[10px] font-bold',
                      m.type === 'local'
                        ? 'bg-emerald-100 dark:bg-emerald-900/40 text-emerald-700 dark:text-emerald-300'
                        : 'bg-blue-100 dark:bg-blue-900/40 text-blue-700 dark:text-blue-300'
                    ]">
                      {{ m.type === 'local' ? 'L' : 'AI' }}
                    </div>

                    <div class="flex-1 min-w-0">
                      <div class="flex items-center gap-1.5">
                        <span class="text-sm font-medium text-slate-900 dark:text-slate-100 truncate">
                          {{ m.label }}
                        </span>
                        <span v-if="m.is_default"
                          class="text-[9px] font-bold px-1.5 py-0.5 rounded bg-amber-100 dark:bg-amber-900/40 text-amber-700 dark:text-amber-300">
                          DEFAULT
                        </span>
                        <span v-if="m.is_current"
                          class="text-[9px] font-bold px-1.5 py-0.5 rounded bg-violet-100 dark:bg-violet-900/40 text-violet-700 dark:text-violet-300">
                          ACTIVE
                        </span>
                      </div>
                      <p class="text-[11px] text-slate-500 dark:text-slate-400 truncate mt-0.5">
                        {{ m.description }}
                      </p>
                    </div>

                    <!-- Check if current -->
                    <CheckCircle2 v-if="m.is_current"
                      class="w-4 h-4 text-violet-500 flex-shrink-0" />
                  </button>
                </div>

                <!-- Footer note if no OpenAI key -->
                <div v-if="!openaiKeySet"
                  class="px-3 py-2 border-t border-slate-100 dark:border-slate-700/60 bg-amber-50 dark:bg-amber-950/20">
                  <p class="text-[11px] text-amber-700 dark:text-amber-400 flex items-center gap-1.5">
                    <span>⚠️</span>
                    <span>Set <code class="font-mono">OPENAI_API_KEY</code> to enable cloud models</span>
                  </p>
                </div>
              </div>
            </Transition>
          </div>

          <!-- Switching spinner -->
          <Loader2 v-if="modelSwitching" class="w-3.5 h-3.5 text-violet-500 animate-spin" />
        </div>
      </header>

      <!-- ═══════════════════════════════════════════════════════════
           CONVERSATION AREA (scrollable)
      ═══════════════════════════════════════════════════════════ -->
      <div ref="scrollRef" class="flex-1 overflow-y-auto chat-scroll">

        <!-- Empty state: centered welcome -->
        <EmptyState
          v-if="currentMessages.length === 0"
          :user-name="authStore.displayName"
          @pick="onPickSuggestion"
        />

        <!-- Messages -->
        <div v-else class="max-w-3xl mx-auto px-4 py-8 space-y-8">
          <ChatMessage
            v-for="(msg, idx) in currentMessages"
            :key="idx"
            :message="msg"
            :user-initial="userInitial"
            @copy="copy"
          />
        </div>
      </div>

      <!-- ═══════════════════════════════════════════════════════════
           BOTTOM: COMPOSER
      ═══════════════════════════════════════════════════════════ -->
      <div class="flex-shrink-0 border-t border-slate-100 dark:border-slate-800/60 bg-white dark:bg-slate-950 pt-3">
        <ChatComposer
          v-model="input"
          :sending="sending"
          :quota-used="quotaUsed"
          :quota-limit="quotaLimit"
          :show-clear="currentMessages.length > 0"
          @send="send"
          @clear="clearCurrentSession"
        />
      </div>
    </div>
  </div>
</template>



<script setup>
import { ref, computed, nextTick, onMounted, watch } from 'vue'
import { useToast } from 'vue-toastification'
import { useAuthStore } from '@/stores/auth'
import { aiAPI } from '@/services/api'
import ChatSidebar from '@/components/ai/ChatSidebar.vue'
import ChatMessage from '@/components/ai/ChatMessage.vue'
import ChatComposer from '@/components/ai/ChatComposer.vue'
import EmptyState from '@/components/ai/EmptyState.vue'
import { PanelLeft, ChevronDown } from 'lucide-vue-next' 

// Conversation session - persists across page loads in this browser tab
const SESSION_ID = (() => {
  let sid = sessionStorage.getItem('ai_chat_session_id')
  if (!sid) {
    sid = `chat-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`
    sessionStorage.setItem('ai_chat_session_id', sid)
  }
  return sid
})()

import {
  Sparkles, Send, Loader2, XCircle, CheckCircle2,
  FileCode, Copy, Clock, Trash2, Lightbulb,
  BarChart3, PieChart as PieIcon, LineChart as LineIcon,
  Table as TableIcon, X, MessageSquare, Plus,
} from 'lucide-vue-next'
import { Bar, Pie, Line } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale, LinearScale,
  BarElement, LineElement, PointElement, ArcElement,
  Title, Tooltip, Legend, Filler,
} from 'chart.js'

ChartJS.register(
  CategoryScale, LinearScale,
  BarElement, LineElement, PointElement, ArcElement,
  Title, Tooltip, Legend, Filler,
)

const toast = useToast()
const authStore = useAuthStore()

// ── Session storage ─────────────────────────────────────────────
const STORAGE_KEY = 'hms-ai-sessions'
const MAX_SESSIONS = 10
const MAX_MESSAGES_PER_SESSION = 50

function makeSession(title = 'New Chat') {
  return { id: Date.now(), title, messages: [], createdAt: new Date().toISOString() }
}

function loadSessions() {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY)
    if (!raw) return [makeSession()]
    const parsed = JSON.parse(raw)
    if (!Array.isArray(parsed) || parsed.length === 0) return [makeSession()]
    parsed.forEach(s => {
      s.messages.forEach(m => {
        if (!m.chartTypes) m.chartTypes = {}
        m.hiddenSet = new Set()
      })
    })
    return parsed
  } catch {
    return [makeSession()]
  }
}

function saveSessions() {
  try {
    const toSave = sessions.value.map(s => ({
      ...s,
      messages: s.messages.map(m => {
        const { hiddenSet, ...rest } = m
        return rest
      }),
    }))
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(toSave))
  } catch { /* quota exceeded — ignore */ }
}

// ── State ───────────────────────────────────────────────────────
const sessions = ref(loadSessions())
const activeSessionIdx = ref(0)
const input = ref('')
const sending = ref(false)
const scrollRef = ref(null)
const inputRef = ref(null)
const quotaUsed = ref(null)
const quotaLimit = ref(200)
const modelLabel      = ref('gemma4:31b-cloud')
const modelDropdownOpen = ref(false)
const modelSwitching    = ref(false)
const availableModels   = ref([])
const openaiKeySet      = ref(false)
const MAX_CHARTS = 4

// Computed: current model info object
const currentModelInfo = computed(() =>
  availableModels.value.find(m => m.is_current) || null
)

// Click-outside directive (inline, no extra package needed)
const vClickOutside = {
  mounted(el, binding) {
    el._clickOutside = (e) => {
      if (!el.contains(e.target)) binding.value(e)
    }
    document.addEventListener('mousedown', el._clickOutside)
  },
  unmounted(el) {
    document.removeEventListener('mousedown', el._clickOutside)
  },
}

const examples = [
  'How many patients are there in total?',
  'List the top 5 doctors by number of appointments.',
  'Show appointment counts grouped by status.',
  'Which department has the most doctors?',
  'Group billing revenue by payment status.',
  'List all unpaid bills.',
]

const chartTypes = [
  { id: 'bar',  label: 'Bar',  icon: BarChart3 },
  { id: 'pie',  label: 'Pie',  icon: PieIcon },
  { id: 'line', label: 'Line', icon: LineIcon },
]

// ── Computed ────────────────────────────────────────────────────
const currentSession  = computed(() => sessions.value[activeSessionIdx.value])
const currentMessages = computed(() => currentSession.value?.messages ?? [])

const userInitial = computed(() => {
  const name = authStore.user?.full_name || authStore.user?.first_name || authStore.userName || 'U'
  return String(name).trim().charAt(0).toUpperCase() || 'U'
})

const quotaExhausted = computed(() =>
  quotaUsed.value != null && quotaUsed.value >= quotaLimit.value
)

const canSend = computed(() =>
  !sending.value && input.value.trim().length > 0 && !quotaExhausted.value
)

// ── Session actions ─────────────────────────────────────────────
function newSession() {
  if (sessions.value.length >= MAX_SESSIONS) {
    toast.info('Maximum ' + MAX_SESSIONS + ' sessions. Delete one first.')
    return
  }
  sessions.value.push(makeSession())
  activeSessionIdx.value = sessions.value.length - 1
  saveSessions()
}

function switchSession(idx) {
  activeSessionIdx.value = idx
  nextTick(scrollToBottom)
}

function deleteSession(idx) {
  if (sessions.value.length === 1) {
    sessions.value[0].messages = []
    sessions.value[0].title = 'New Chat'
    saveSessions()
    return
  }
  sessions.value.splice(idx, 1)
  if (activeSessionIdx.value >= sessions.value.length) {
    activeSessionIdx.value = sessions.value.length - 1
  }
  saveSessions()
}

function clearCurrentSession() {
  currentSession.value.messages = []
  currentSession.value.title = 'New Chat'
  saveSessions()
}

function autoTitle(question) {
  if (currentSession.value.title !== 'New Chat') return
  currentSession.value.title = question.length > 32
    ? question.slice(0, 30) + '...'
    : question
}

// ── Chart helpers ───────────────────────────────────────────────
const isSingleScalar = (msg) =>
  msg.success && msg.row_count === 1 && msg.columns.length === 1

const getSingleScalar = (msg) => msg.rows[0][msg.columns[0]]

const formatScalar = (val) => {
  if (val == null) return '-'
  if (typeof val === 'number') {
    return Number.isInteger(val)
      ? val.toLocaleString('en-IN')
      : val.toLocaleString('en-IN', { maximumFractionDigits: 2 })
  }
  return String(val)
}

const formatCell = (val) => {
  if (val == null) return '-'
  if (typeof val === 'number') return val.toLocaleString('en-IN')
  return String(val)
}

const isNumericColumn = (msg, col) => {
  if (!msg.rows.length) return false
  return msg.rows.every(r => {
    const v = r[col]
    return v == null || typeof v === 'number' || (!isNaN(Number(v)) && v !== '')
  })
}

const getLabelCol = (msg) => {
  for (const c of msg.columns) {
    if (!isNumericColumn(msg, c)) return c
  }
  return msg.columns[0]
}

const chartableColumns = (msg) => {
  if (!msg.success || msg.row_count < 2 || msg.columns.length < 2) return []
  const labelCol = getLabelCol(msg)
  const numericCols = msg.columns.filter(c => c !== labelCol && isNumericColumn(msg, c))
  if (!numericCols.length) return []
  const visible = numericCols.filter(c => !msg.hiddenSet?.has(c))
  return visible.slice(0, MAX_CHARTS)
}

const hiddenChartCols = (msg) => {
  if (!msg.success || msg.row_count < 2 || msg.columns.length < 2) return []
  const labelCol = getLabelCol(msg)
  return msg.columns.filter(
    c => c !== labelCol && isNumericColumn(msg, c) && msg.hiddenSet?.has(c)
  )
}

const getChartType = (msg, col) => msg.chartTypes?.[col] || 'bar'
const setChartType = (msg, col, type) => {
  if (!msg.chartTypes) msg.chartTypes = {}
  msg.chartTypes[col] = type
}
const hideChart = (msg, col) => {
  if (!msg.hiddenSet) msg.hiddenSet = new Set()
  msg.hiddenSet.add(col)
}
const showChart = (msg, col) => { msg.hiddenSet?.delete(col) }

const PALETTE = [
  '#8b5cf6','#3b82f6','#10b981','#f59e0b',
  '#ef4444','#06b6d4','#ec4899','#84cc16',
  '#6366f1','#f97316','#14b8a6','#a855f7',
]

const buildChartData = (msg, numericCol) => {
  const labelCol = getLabelCol(msg)
  const labels = msg.rows.map(r => String(r[labelCol] ?? '-'))
  const values = msg.rows.map(r => Number(r[numericCol]) || 0)
  const chartType = getChartType(msg, numericCol)
  const isPie = chartType === 'pie'
  const isLine = chartType === 'line'
  return {
    labels,
    datasets: [{
      label: numericCol,
      data: values,
      backgroundColor: isPie
        ? labels.map((_, i) => PALETTE[i % PALETTE.length])
        : isLine ? 'rgba(139,92,246,0.15)' : labels.map((_, i) => PALETTE[i % PALETTE.length]),
      borderColor: isLine ? '#8b5cf6' : (isPie ? '#ffffff' : 'rgba(0,0,0,0)'),
      borderWidth: isPie ? 2 : isLine ? 2 : 0,
      borderRadius: chartType === 'bar' ? 6 : 0,
      fill: isLine,
      tension: isLine ? 0.35 : 0,
      pointRadius: isLine ? 4 : 0,
      pointBackgroundColor: '#8b5cf6',
    }],
  }
}

const buildChartOptions = (msg, numericCol) => {
  const isPie = getChartType(msg, numericCol) === 'pie'
  return {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: isPie, position: 'bottom', labels: { font: { size: 11 }, padding: 12 } },
      tooltip: {
        backgroundColor: 'rgba(15,23,42,0.95)',
        padding: 10, cornerRadius: 8,
        titleFont: { size: 12, weight: '700' }, bodyFont: { size: 12 },
      },
    },
    scales: isPie ? {} : {
      x: {
        grid: { display: false },
        ticks: {
          font: { size: 11 },
          callback(value) {
            const lbl = this.getLabelForValue(value)
            return lbl.length > 18 ? lbl.slice(0, 17) + '...' : lbl
          },
        },
      },
      y: {
        beginAtZero: true,
        grid: { color: 'rgba(148,163,184,0.15)' },
        ticks: { font: { size: 11 } },
      },
    },
  }
}

const chartComponent = (type) => {
  if (type === 'pie') return Pie
  if (type === 'line') return Line
  return Bar
}

// ── Misc ────────────────────────────────────────────────────────
const scrollToBottom = () => {
  nextTick(() => {
    if (scrollRef.value) scrollRef.value.scrollTop = scrollRef.value.scrollHeight
  })
}

const useExample = (text) => {
  input.value = text
  inputRef.value?.focus()
}

const copy = async (text, label = 'Text') => {
  try {
    await navigator.clipboard.writeText(text)
    toast.success(label + ' copied')
  } catch {
    toast.error('Copy failed')
  }
}

// ── Send ────────────────────────────────────────────────────────
function onPickSuggestion(text) {
  input.value = text
  nextTick(() => {
    if (canSend.value) send()
  })
}

const send = async () => {
  if (!canSend.value) return
  const question = input.value.trim()
  input.value = ''
  sending.value = true
  autoTitle(question)

  if (currentSession.value.messages.length >= MAX_MESSAGES_PER_SESSION) {
    currentSession.value.messages.splice(0, 2)
  }

  const msg = {
    question,
    loading: true,
    success: false,
    sql: '',
    columns: [],
    rows: [],
    row_count: 0,
    model: '',
    timing_ms: { llm: 0, sql_exec: 0, total: 0 },
    error: '',
    chartTypes: {},
    hiddenSet: new Set(),
  }
  currentSession.value.messages.push(msg)
  // ✅ Re-acquire the REACTIVE proxy from the array (not the raw local `msg`)
  const msgIdx = currentSession.value.messages.length - 1
  const rxMsg = currentSession.value.messages[msgIdx]
  scrollToBottom()

  try {
    const res = await aiAPI.ask(question, SESSION_ID)
    rxMsg.loading = false
    if (res?.success) {
      rxMsg.success   = true
      rxMsg.sql       = res.sql || ''
      rxMsg.columns   = res.columns || []
      rxMsg.rows      = res.rows || []
      rxMsg.row_count = res.row_count || 0
      rxMsg.model     = res.model || ''
      rxMsg.timing_ms = res.timing_ms || { llm: 0, sql_exec: 0, total: 0 }
      if (res.quota_used  != null) quotaUsed.value  = res.quota_used
      if (res.quota_limit != null) quotaLimit.value = res.quota_limit
      if (res.model) modelLabel.value = res.model
    } else {
      rxMsg.success = false
      rxMsg.error   = res?.error || 'Unknown error'
      rxMsg.sql     = res?.sql || ''
      if (res?.quota_used  != null) quotaUsed.value  = res.quota_used
      if (res?.quota_limit != null) quotaLimit.value = res.quota_limit
    }
  } catch (e) {
    rxMsg.loading = false
    rxMsg.success = false
    rxMsg.error   = e?.message || 'Network error'
  } finally {
    sending.value = false
    saveSessions()
    scrollToBottom()
  }
}

watch(sessions, saveSessions, { deep: true })

// ── Fetch available models ────────────────────────────────────────
async function fetchModels() {
  try {
    const res = await aiAPI.getModels()
    if (res?.models) {
      availableModels.value = res.models
      openaiKeySet.value    = res.openai_key_set || false
      // Sync label with active model
      const active = res.models.find(m => m.is_current)
      if (active) modelLabel.value = active.label
    }
  } catch (e) {
    console.warn('Could not fetch AI models:', e.message)
  }
}

// ── Switch model ─────────────────────────────────────────────────
async function selectModel(m) {
  if (!m.available || m.is_current || modelSwitching.value) return
  modelDropdownOpen.value = false
  modelSwitching.value    = true
  try {
    const res = await aiAPI.setModel(m.id)
    if (res?.success) {
      // Update local state optimistically
      availableModels.value.forEach(model => {
        model.is_current = model.id === m.id
      })
      modelLabel.value = m.label
      toast.success(`Switched to ${m.label}`)
    } else {
      toast.error(res?.error || 'Could not switch model')
    }
  } catch (e) {
    toast.error('Model switch failed: ' + e.message)
  } finally {
    modelSwitching.value = false
  }
}

onMounted(async () => {
  try {
    const res = await aiAPI.health()
    if (res?.model) modelLabel.value = res.model
  } catch { /* best-effort */ }
  await fetchModels()
  scrollToBottom()
})

async function clearChatHistory() {
  try {
    await aiAPI.clearChat(SESSION_ID)
    // Generate new session for fresh start
    const newSid = `chat-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`
    sessionStorage.setItem('ai_chat_session_id', newSid)
    location.reload()  // Reload to get fresh session
  } catch (err) {
    console.error('Failed to clear chat:', err)
  }
}

</script>

<style scoped>
.chat-scroll::-webkit-scrollbar { width: 8px; }
.chat-scroll::-webkit-scrollbar-track { background: transparent; }
.chat-scroll::-webkit-scrollbar-thumb {
  background: rgb(203 213 225 / 0.4);
  border-radius: 4px;
}
.dark .chat-scroll::-webkit-scrollbar-thumb {
  background: rgb(71 85 105 / 0.4);
}
.chat-scroll::-webkit-scrollbar-thumb:hover {
  background: rgb(148 163 184 / 0.7);
}
.fade-in {
  animation: fadeIn 220ms ease-out;
}
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(4px); }
  to   { opacity: 1; transform: translateY(0); }
}
</style>
