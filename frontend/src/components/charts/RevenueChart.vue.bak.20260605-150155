<template>
  <div class="h-64">
    <Bar v-if="data.length" :data="chartData" :options="options" />
    <div v-else class="h-full flex items-center justify-center text-gray-400 text-sm">No data available</div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { Bar } from 'vue-chartjs'
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend } from 'chart.js'

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend)

const props = defineProps({ data: { type: Array, default: () => [] } })

const chartData = computed(() => ({
  labels: props.data.map(d => d.month),
  datasets: [
    {
      label: 'Revenue',
      data: props.data.map(d => d.total),
      backgroundColor: 'rgba(59, 130, 246, 0.8)',
      borderRadius: 8,
    },
    {
      label: 'Collected',
      data: props.data.map(d => d.collected),
      backgroundColor: 'rgba(34, 197, 94, 0.8)',
      borderRadius: 8,
    },
  ],
}))

const options = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: { legend: { position: 'bottom' } },
  scales: { y: { beginAtZero: true, grid: { color: 'rgba(0,0,0,0.05)' } }, x: { grid: { display: false } } },
}
</script>
