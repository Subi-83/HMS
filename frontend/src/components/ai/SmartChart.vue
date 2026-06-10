<template>
  <div class="rounded-xl border border-slate-200 dark:border-slate-700/60 bg-white dark:bg-slate-800/30 overflow-hidden">

    <!-- Header with chart type toggle -->
    <div class="flex items-center justify-between px-4 py-2.5 bg-slate-50 dark:bg-slate-800/60 border-b border-slate-100 dark:border-slate-700/60">
      <p class="text-[10px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider flex items-center gap-1.5">
        <BarChart3 class="w-3 h-3" />
        Visual
      </p>

      <!-- Chart type toggle -->
      <div class="flex items-center gap-1 bg-slate-100 dark:bg-slate-700/40 rounded-lg p-0.5">
        <button
          v-for="type in availableTypes"
          :key="type.value"
          @click="activeType = type.value"
          :class="['px-2 py-1 rounded-md text-[10px] font-bold uppercase tracking-wider transition-all flex items-center gap-1',
            activeType === type.value
              ? 'bg-white dark:bg-slate-900 text-violet-600 dark:text-violet-400 shadow-sm'
              : 'text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-slate-200']"
          :title="type.label"
        >
          <component :is="type.icon" class="w-3 h-3" />
          {{ type.label }}
        </button>
      </div>
    </div>

    <!-- Chart canvas -->
    <div class="p-4 bg-white dark:bg-slate-900/20" :style="{ height: '320px' }">
      <Bar
        v-if="activeType === 'bar' && chartData"
        :data="chartData"
        :options="chartOptions"
      />
      <Pie
        v-else-if="activeType === 'pie' && chartData"
        :data="chartData"
        :options="pieOptions"
      />
      <Line
        v-else-if="activeType === 'line' && chartData"
        :data="chartData"
        :options="chartOptions"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { Bar, Pie, Line } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale, LinearScale,
  BarElement, LineElement, PointElement, ArcElement,
  Title, Tooltip, Legend, Filler,
} from 'chart.js'
import {
  BarChart3, PieChart, LineChart as LineIcon,
} from 'lucide-vue-next'

ChartJS.register(
  CategoryScale, LinearScale,
  BarElement, LineElement, PointElement, ArcElement,
  Title, Tooltip, Legend, Filler,
)

const props = defineProps({
  // Suggested chart type from intent detection
  preferredType: { type: String, default: 'bar' },   // 'bar' | 'pie' | 'line'
  labels: { type: Array, required: true },           // X-axis labels
  values: { type: Array, required: true },           // Y-axis numeric values
  label: { type: String, default: 'Value' },         // Dataset label
})

// Active chart type (starts with preferred, can be toggled)
const activeType = ref(props.preferredType)

// Update activeType if preferredType changes (e.g., new message)
watch(() => props.preferredType, (val) => {
  if (val) activeType.value = val
})

// Show all three toggles always
const availableTypes = [
  { value: 'bar',  label: 'Bar',  icon: BarChart3 },
  { value: 'pie',  label: 'Pie',  icon: PieChart },
  { value: 'line', label: 'Line', icon: LineIcon },
]

// Professional color palette (works light + dark)
const PALETTE = [
  { bg: 'rgba(139, 92, 246, 0.7)',   border: 'rgba(139, 92, 246, 1)'   },  // violet
  { bg: 'rgba(16, 185, 129, 0.7)',   border: 'rgba(16, 185, 129, 1)'   },  // emerald
  { bg: 'rgba(59, 130, 246, 0.7)',   border: 'rgba(59, 130, 246, 1)'   },  // blue
  { bg: 'rgba(245, 158, 11, 0.7)',   border: 'rgba(245, 158, 11, 1)'   },  // amber
  { bg: 'rgba(236, 72, 153, 0.7)',   border: 'rgba(236, 72, 153, 1)'   },  // pink
  { bg: 'rgba(14, 165, 233, 0.7)',   border: 'rgba(14, 165, 233, 1)'   },  // sky
  { bg: 'rgba(168, 85, 247, 0.7)',   border: 'rgba(168, 85, 247, 1)'   },  // purple
  { bg: 'rgba(34, 197, 94, 0.7)',    border: 'rgba(34, 197, 94, 1)'    },  // green
  { bg: 'rgba(239, 68, 68, 0.7)',    border: 'rgba(239, 68, 68, 1)'    },  // red
  { bg: 'rgba(20, 184, 166, 0.7)',   border: 'rgba(20, 184, 166, 1)'   },  // teal
]

// Get color by index (loop if more bars than palette)
const getColor = (i) => PALETTE[i % PALETTE.length]

// Build chart data — adapts based on chart type
const chartData = computed(() => {
  if (!props.labels?.length || !props.values?.length) return null

  // For pie: each slice needs its own color
  if (activeType.value === 'pie') {
    return {
      labels: props.labels,
      datasets: [{
        label: props.label,
        data: props.values,
        backgroundColor: props.values.map((_, i) => getColor(i).bg),
        borderColor: props.values.map((_, i) => getColor(i).border),
        borderWidth: 2,
      }],
    }
  }

  // For line: single line with violet accent
  if (activeType.value === 'line') {
    return {
      labels: props.labels,
      datasets: [{
        label: props.label,
        data: props.values,
        backgroundColor: 'rgba(139, 92, 246, 0.15)',
        borderColor: 'rgba(139, 92, 246, 1)',
        borderWidth: 2.5,
        fill: true,
        tension: 0.35,
        pointBackgroundColor: 'rgba(139, 92, 246, 1)',
        pointBorderColor: '#fff',
        pointBorderWidth: 2,
        pointRadius: 4,
        pointHoverRadius: 6,
      }],
    }
  }

  // Default: bar — gradient violet
  return {
    labels: props.labels,
    datasets: [{
      label: props.label,
      data: props.values,
      backgroundColor: props.values.map((_, i) => getColor(i).bg),
      borderColor: props.values.map((_, i) => getColor(i).border),
      borderWidth: 1.5,
      borderRadius: 6,
      borderSkipped: false,
    }],
  }
})

// Detect dark mode
const isDark = computed(() =>
  document.documentElement.classList.contains('dark')
)

const gridColor    = computed(() => isDark.value ? 'rgba(148, 163, 184, 0.1)'  : 'rgba(148, 163, 184, 0.15)')
const tickColor    = computed(() => isDark.value ? 'rgba(203, 213, 225, 0.7)'  : 'rgba(71, 85, 105, 0.8)')
const tooltipBg    = computed(() => isDark.value ? 'rgba(15, 23, 42, 0.95)'    : 'rgba(255, 255, 255, 0.98)')
const tooltipText  = computed(() => isDark.value ? '#f1f5f9'                   : '#0f172a')

// Bar / Line shared options
const chartOptions = computed(() => ({
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      display: false,  // single dataset, no legend needed
    },
    tooltip: {
      backgroundColor: tooltipBg.value,
      titleColor: tooltipText.value,
      bodyColor: tooltipText.value,
      borderColor: 'rgba(139, 92, 246, 0.3)',
      borderWidth: 1,
      padding: 12,
      cornerRadius: 8,
      titleFont: { size: 13, weight: '600' },
      bodyFont: { size: 12 },
      callbacks: {
        label: (ctx) => {
          const v = ctx.parsed.y ?? ctx.parsed
          return `${props.label}: ${formatValue(v)}`
        },
      },
    },
  },
  scales: {
    x: {
      grid:  { display: false },
      ticks: { color: tickColor.value, font: { size: 11 } },
      border: { color: gridColor.value },
    },
    y: {
      beginAtZero: true,
      grid:  { color: gridColor.value, drawBorder: false },
      ticks: { color: tickColor.value, font: { size: 11 }, callback: (v) => formatValue(v) },
      border: { display: false },
    },
  },
}))

// Pie-specific options (no scales, with legend)
const pieOptions = computed(() => ({
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      display: true,
      position: 'right',
      labels: {
        color: tickColor.value,
        font: { size: 11 },
        padding: 10,
        usePointStyle: true,
        pointStyle: 'circle',
        boxWidth: 8,
      },
    },
    tooltip: {
      backgroundColor: tooltipBg.value,
      titleColor: tooltipText.value,
      bodyColor: tooltipText.value,
      borderColor: 'rgba(139, 92, 246, 0.3)',
      borderWidth: 1,
      padding: 12,
      cornerRadius: 8,
      callbacks: {
        label: (ctx) => {
          const total = ctx.dataset.data.reduce((a, b) => a + b, 0)
          const pct = total ? ((ctx.parsed / total) * 100).toFixed(1) : 0
          return `${ctx.label}: ${formatValue(ctx.parsed)} (${pct}%)`
        },
      },
    },
  },
}))

// Format helper — handles money + plain numbers
function formatValue(v) {
  if (v === null || v === undefined) return '—'
  if (typeof v !== 'number') return String(v)

  // Money heuristic: integers ≥ 100 (treat as ₹)
  if (Math.abs(v) >= 100 && v % 1 === 0) return `₹${v.toLocaleString('en-IN')}`
  if (v % 1 !== 0) return v.toLocaleString('en-IN', { maximumFractionDigits: 2 })
  return v.toLocaleString('en-IN')
}
</script>
