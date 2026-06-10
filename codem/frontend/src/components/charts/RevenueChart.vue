<template>
  <div class="h-72 w-full">
    <Bar
      v-if="hasData"
      :key="renderKey"
      :data="chartData"
      :options="options"
    />
    <div v-else class="h-full flex flex-col items-center justify-center text-slate-400 dark:text-slate-500">
      <div class="text-3xl mb-2 opacity-50">📊</div>
      <p class="text-sm font-semibold">No revenue data yet</p>
      <p class="text-xs mt-1">Data will appear as bills are generated</p>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { Bar } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js'
import dayjs from 'dayjs'

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend)

const props = defineProps({
  data: { type: Array, default: () => [] },
})

// ────────────────────────────────────────────────────────────
//  Dark-mode reactivity
//  Watches for `class="dark"` on <html> and re-renders chart
// ────────────────────────────────────────────────────────────
const isDark = ref(false)
const renderKey = ref(0)

const detectTheme = () => {
  const dark = document.documentElement.classList.contains('dark')
  if (dark !== isDark.value) {
    isDark.value = dark
    renderKey.value++   // force chart re-mount with fresh options
  }
}

let mutationObserver = null
onMounted(() => {
  detectTheme()
  mutationObserver = new MutationObserver(detectTheme)
  mutationObserver.observe(document.documentElement, {
    attributes: true,
    attributeFilter: ['class'],
  })
})
onUnmounted(() => {
  if (mutationObserver) mutationObserver.disconnect()
})

// ────────────────────────────────────────────────────────────
//  Helpers
// ────────────────────────────────────────────────────────────
const hasData = computed(() => Array.isArray(props.data) && props.data.length > 0)

const formatCurrency = (val) => {
  const n = Number(val) || 0
  if (n >= 10000000) return '₹' + (n / 10000000).toFixed(1) + 'Cr'
  if (n >= 100000)   return '₹' + (n / 100000).toFixed(1) + 'L'
  if (n >= 1000)     return '₹' + (n / 1000).toFixed(1) + 'K'
  return '₹' + n.toLocaleString('en-IN')
}

const formatCurrencyFull = (val) => {
  return '₹' + Number(val || 0).toLocaleString('en-IN', { maximumFractionDigits: 0 })
}

// Parse "2026-06" → "Jun '26"  (gracefully handles other formats too)
const formatMonth = (raw) => {
  if (!raw) return ''
  // Try YYYY-MM first
  const m1 = dayjs(raw, 'YYYY-MM', true)
  if (m1.isValid()) return m1.format("MMM 'YY")
  // Try YYYY-MM-DD
  const m2 = dayjs(raw)
  if (m2.isValid()) return m2.format("MMM 'YY")
  return String(raw)
}

// ────────────────────────────────────────────────────────────
//  Chart data
// ────────────────────────────────────────────────────────────
const chartData = computed(() => {
  const labels = props.data.map(d => formatMonth(d.month))
  const revenueValues = props.data.map(d => Number(d.total) || 0)
  const collectedValues = props.data.map(d => Number(d.collected) || 0)

  return {
    labels,
    datasets: [
      {
        label: 'Revenue',
        data: revenueValues,
        backgroundColor: isDark.value
          ? 'rgba(96, 165, 250, 0.85)'   // blue-400 in dark
          : 'rgba(59, 130, 246, 0.9)',   // blue-500 in light
        hoverBackgroundColor: isDark.value
          ? 'rgba(147, 197, 253, 1)'     // blue-300
          : 'rgba(37, 99, 235, 1)',      // blue-600
        borderRadius: { topLeft: 6, topRight: 6, bottomLeft: 0, bottomRight: 0 },
        borderSkipped: false,
        barPercentage: 0.6,
        categoryPercentage: 0.55,
      },
      {
        label: 'Collected',
        data: collectedValues,
        backgroundColor: isDark.value
          ? 'rgba(52, 211, 153, 0.85)'   // emerald-400 in dark
          : 'rgba(16, 185, 129, 0.9)',   // emerald-500 in light
        hoverBackgroundColor: isDark.value
          ? 'rgba(110, 231, 183, 1)'     // emerald-300
          : 'rgba(5, 150, 105, 1)',      // emerald-600
        borderRadius: { topLeft: 6, topRight: 6, bottomLeft: 0, bottomRight: 0 },
        borderSkipped: false,
        barPercentage: 0.6,
        categoryPercentage: 0.55,
      },
    ],
  }
})

// ────────────────────────────────────────────────────────────
//  Chart options
// ────────────────────────────────────────────────────────────
const options = computed(() => {
  const textColor    = isDark.value ? '#cbd5e1' : '#475569'   // slate-300 / slate-600
  const mutedColor   = isDark.value ? '#94a3b8' : '#64748b'   // slate-400 / slate-500
  const gridColor    = isDark.value ? 'rgba(148, 163, 184, 0.12)' : 'rgba(100, 116, 139, 0.10)'
  const tooltipBg    = isDark.value ? 'rgba(15, 23, 42, 0.95)' : 'rgba(15, 23, 42, 0.96)'
  const tooltipColor = '#f1f5f9'
  const tooltipBorder = isDark.value ? 'rgba(71, 85, 105, 0.5)' : 'rgba(148, 163, 184, 0.3)'

  return {
    responsive: true,
    maintainAspectRatio: false,
    interaction: {
      mode: 'index',
      intersect: false,
    },
    animation: {
      duration: 800,
      easing: 'easeOutQuart',
    },
    plugins: {
      legend: {
        display: false,   // Dashboard.vue already shows custom legend pills
      },
      title: { display: false },
      tooltip: {
        backgroundColor: tooltipBg,
        titleColor: tooltipColor,
        bodyColor: tooltipColor,
        borderColor: tooltipBorder,
        borderWidth: 1,
        padding: 12,
        cornerRadius: 8,
        displayColors: true,
        boxPadding: 6,
        usePointStyle: true,
        titleFont: { size: 12, weight: '700' },
        bodyFont: { size: 12, weight: '500' },
        callbacks: {
          title: (items) => items[0]?.label || '',
          label: (ctx) => {
            const value = ctx.parsed.y
            const labelName = ctx.dataset.label || ''
            return `  ${labelName}: ${formatCurrencyFull(value)}`
          },
          afterBody: (items) => {
            if (items.length < 2) return []
            const revenue = items.find(i => i.dataset.label === 'Revenue')?.parsed.y || 0
            const collected = items.find(i => i.dataset.label === 'Collected')?.parsed.y || 0
            if (revenue <= 0) return []
            const rate = Math.round((collected / revenue) * 100)
            return [`  Collection: ${rate}%`]
          },
        },
      },
    },
    scales: {
      x: {
        grid: { display: false, drawBorder: false },
        ticks: {
          color: textColor,
          font: { size: 11, weight: '600' },
          padding: 8,
        },
        border: { display: false },
      },
      y: {
        beginAtZero: true,
        grid: {
          color: gridColor,
          drawBorder: false,
          lineWidth: 1,
        },
        ticks: {
          color: mutedColor,
          font: { size: 11, weight: '500' },
          padding: 8,
          maxTicksLimit: 6,
          callback: (value) => formatCurrency(value),
        },
        border: { display: false },
      },
    },
  }
})
</script>
