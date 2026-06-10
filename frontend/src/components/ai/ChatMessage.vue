<template>
  <div class="space-y-6">

    <!-- ═══════ USER QUESTION (right-aligned bubble) ═══════ -->
    <div class="flex justify-end items-start gap-3">
      <div class="max-w-[80%] bg-violet-600 dark:bg-violet-600 text-white rounded-2xl rounded-tr-md px-4 py-2.5 shadow-sm">
        <p class="text-sm leading-relaxed whitespace-pre-wrap">{{ message.question }}</p>
      </div>
      <div class="w-8 h-8 rounded-full bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center text-white text-xs font-bold flex-shrink-0 shadow-sm">
        {{ userInitial }}
      </div>
    </div>

    <!-- ═══════ AI RESPONSE ═══════ -->
    <div class="flex items-start gap-3">
      <!-- AI avatar -->
      <div class="w-8 h-8 rounded-full bg-gradient-to-br from-violet-500 via-fuchsia-500 to-indigo-600 flex items-center justify-center flex-shrink-0 shadow-sm">
        <Sparkles class="w-4 h-4 text-white" />
      </div>

      <div class="flex-1 min-w-0 space-y-3">

        <!-- LOADING STATE -->
        <div v-if="message.loading" class="flex items-center gap-2 py-2">
          <div class="flex gap-1">
            <span class="w-2 h-2 rounded-full bg-slate-400 dark:bg-slate-500 animate-bounce" style="animation-delay: 0ms"></span>
            <span class="w-2 h-2 rounded-full bg-slate-400 dark:bg-slate-500 animate-bounce" style="animation-delay: 150ms"></span>
            <span class="w-2 h-2 rounded-full bg-slate-400 dark:bg-slate-500 animate-bounce" style="animation-delay: 300ms"></span>
          </div>
          <span class="text-xs text-slate-500 dark:text-slate-400">Thinking...</span>
        </div>

        <!-- ERROR STATE -->
        <div v-else-if="!message.success" class="rounded-xl border border-red-200 dark:border-red-900/50 bg-red-50/60 dark:bg-red-950/30 p-4">
          <div class="flex items-start gap-2">
            <XCircle class="w-4 h-4 text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" />
            <div class="flex-1 min-w-0">
              <p class="text-xs font-bold text-red-700 dark:text-red-300 uppercase tracking-wider mb-1">Error</p>
              <p class="text-sm text-red-700 dark:text-red-300 break-words">{{ message.error }}</p>
              <div v-if="message.sql" class="mt-3 pt-3 border-t border-red-200 dark:border-red-900/50">
                <p class="text-[10px] font-bold text-red-600 dark:text-red-400 uppercase tracking-wider mb-1.5">Attempted SQL</p>
                <pre class="text-[11px] font-mono text-red-700 dark:text-red-300 whitespace-pre-wrap break-all">{{ message.sql }}</pre>
              </div>
            </div>
          </div>
        </div>

        <!-- SUCCESS STATE -->
        <template v-else>

          <!-- ── ANSWER (always visible, prominent) ── -->
          <div v-if="answerValue !== null" class="rounded-xl bg-gradient-to-br from-emerald-50 to-emerald-100/60 dark:from-emerald-950/40 dark:to-emerald-900/20 border border-emerald-200/60 dark:border-emerald-800/40 px-5 py-4">
            <p class="text-[10px] font-bold text-emerald-700 dark:text-emerald-400 uppercase tracking-[0.15em] mb-1.5 flex items-center gap-1.5">
              <CheckCircle2 class="w-3 h-3" /> Answer
            </p>
            <p class="text-2xl md:text-3xl font-bold text-emerald-900 dark:text-emerald-100 tabular-nums tracking-tight">
              {{ answerValue }}
            </p>
            <p v-if="answerLabel" class="text-[11px] text-emerald-700/80 dark:text-emerald-400/80 uppercase tracking-wider mt-1 font-bold">
              {{ answerLabel }}
            </p>
          </div>

          <!-- ── SMART CHART (auto-detected for stats questions) ── -->
          <SmartChart
            v-if="chartIntent.shouldChart"
            :preferred-type="chartIntent.chartType"
            :labels="chartIntent.labels"
            :values="chartIntent.values"
            :label="chartIntent.label"
          />

          <!-- ── DATA TABLE (if rows > 1 or columns > 1) ── -->
          <div v-if="showTable" class="rounded-xl border border-slate-200 dark:border-slate-700/60 bg-white dark:bg-slate-800/30 overflow-hidden">
            <div class="flex items-center justify-between px-4 py-2.5 bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-700/60">
              <p class="text-[10px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider flex items-center gap-1.5">
                <TableIcon class="w-3 h-3" />
                Data
              </p>
              <p class="text-[10px] text-slate-500 dark:text-slate-400 tabular-nums">
                {{ message.row_count }} {{ message.row_count === 1 ? 'row' : 'rows' }} · {{ message.columns.length }} {{ message.columns.length === 1 ? 'col' : 'cols' }}
              </p>
            </div>
            <div class="overflow-x-auto max-h-96">
              <table class="w-full text-sm">
                <thead class="bg-slate-50/60 dark:bg-slate-800/40 sticky top-0">
                  <tr>
                    <th v-for="col in message.columns" :key="col"
                      class="text-left text-[10px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider px-4 py-2.5 whitespace-nowrap">
                      {{ col }}
                    </th>
                  </tr>
                </thead>
                <tbody class="divide-y divide-slate-100 dark:divide-slate-700/40">
                  <tr v-for="(row, ri) in message.rows" :key="ri" class="hover:bg-slate-50 dark:hover:bg-slate-700/30 transition-colors">
                    <td v-for="col in message.columns" :key="col"
                      class="px-4 py-2.5 text-slate-700 dark:text-slate-200 whitespace-nowrap">
                      {{ formatCell(row[col]) }}
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- ── SQL (collapsible, subtle) ── -->
          <div class="rounded-xl border border-slate-200 dark:border-slate-700/60 bg-slate-50 dark:bg-slate-800/30 overflow-hidden">
            <button @click="sqlOpen = !sqlOpen"
              class="w-full flex items-center justify-between px-4 py-2.5 hover:bg-slate-100 dark:hover:bg-slate-700/30 transition-colors">
              <div class="flex items-center gap-2">
                <FileCode class="w-3.5 h-3.5 text-slate-500 dark:text-slate-400" />
                <span class="text-[11px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider">
                  {{ sqlOpen ? 'Hide SQL' : 'View SQL' }}
                </span>
              </div>
              <div class="flex items-center gap-2">
                <button v-if="sqlOpen"
                  @click.stop="$emit('copy', message.sql, 'SQL')"
                  class="text-[10px] flex items-center gap-1 px-2 py-1 rounded-md text-slate-500 dark:text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-700 hover:text-slate-700 dark:hover:text-slate-200 transition-colors">
                  <Copy class="w-3 h-3" /> Copy
                </button>
                <svg :class="['w-3.5 h-3.5 text-slate-400 transition-transform', sqlOpen && 'rotate-180']"
                     fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="2.5">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M19 9l-7 7-7-7" />
                </svg>
              </div>
            </button>
            <div v-if="sqlOpen" class="px-4 py-3 border-t border-slate-200 dark:border-slate-700/60 bg-slate-900 dark:bg-slate-950">
              <pre class="text-[12px] font-mono text-slate-100 dark:text-slate-200 whitespace-pre-wrap break-all leading-relaxed">{{ message.sql }}</pre>
            </div>
          </div>

          <!-- ── META (timing, model) — subtle footer ── -->
          <div class="flex items-center justify-between text-[10px] text-slate-400 dark:text-slate-500 px-1">
            <div class="flex items-center gap-3 tabular-nums">
              <span v-if="message.timing_ms?.llm" class="flex items-center gap-1">
                <Clock class="w-2.5 h-2.5" /> LLM {{ message.timing_ms.llm }}ms
              </span>
              <span v-if="message.timing_ms?.sql_exec">· SQL {{ message.timing_ms.sql_exec }}ms</span>
              <span v-if="message.timing_ms?.total">· Total {{ message.timing_ms.total }}ms</span>
            </div>
            <span v-if="message.model" class="font-mono">{{ message.model }}</span>
          </div>

        </template>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import {
  Sparkles, CheckCircle2, XCircle, FileCode, Copy, Clock,
  Table as TableIcon,
} from 'lucide-vue-next'
import SmartChart from './SmartChart.vue'
import { detectChartIntent } from './composables/useChartIntent.js'

const props = defineProps({
  message: { type: Object, required: true },
  userInitial: { type: String, default: 'A' },
})

// ─── Chart intent detection ───
const chartIntent = computed(() => {
  if (!props.message.success || !props.message.rows?.length) {
    return { shouldChart: false }
  }
  return detectChartIntent(
    props.message.question,
    props.message.columns || [],
    props.message.rows || []
  )
})

defineEmits(['copy'])

// SQL collapsed by default (ChatGPT-style minimal noise)
const sqlOpen = ref(false)

// Show the data table ONLY if there's more than just a single scalar answer
const showTable = computed(() => {
  if (!props.message.rows?.length) return false
  if (props.message.rows.length === 1 && props.message.columns?.length === 1) return false  // single scalar → answer card handles it
  return true
})

// Extract a "headline" answer for single-scalar queries (e.g., SUM, COUNT)
const answerValue = computed(() => {
  if (!props.message.rows?.length) return null
  if (props.message.rows.length !== 1) return null
  if (props.message.columns?.length !== 1) return null
  const col = props.message.columns[0]
  const v = props.message.rows[0][col]
  return formatCell(v)
})

const answerLabel = computed(() => {
  if (answerValue.value === null) return ''
  return props.message.columns[0]
})

// Cell formatter — money, numbers, nulls
function formatCell(v) {
  if (v === null || v === undefined) return '—'
  if (typeof v === 'number') {
    // Heuristic: large numbers with .00 → looks like money
    if (Math.abs(v) >= 100 && v % 1 === 0) return `₹${v.toLocaleString('en-IN')}`
    if (v % 1 !== 0) return `₹${v.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
    return v.toLocaleString('en-IN')
  }
  return String(v)
}
</script>
