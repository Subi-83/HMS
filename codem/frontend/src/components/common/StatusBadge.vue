<template>
  <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold" :class="badgeClass">
    <span class="w-1.5 h-1.5 rounded-full mr-1.5" :class="dotClass" />
    {{ status }}
  </span>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({ status: String })

const config = {
  'Active': { bg: 'bg-green-100 text-green-800', dot: 'bg-green-500' },
  'Scheduled': { bg: 'bg-blue-100 text-blue-800', dot: 'bg-blue-500' },
  'Completed': { bg: 'bg-gray-100 text-gray-800', dot: 'bg-gray-500' },
  'Cancelled': { bg: 'bg-red-100 text-red-800', dot: 'bg-red-500' },
  'Open': { bg: 'bg-yellow-100 text-yellow-800', dot: 'bg-yellow-500' },
  'In Progress': { bg: 'bg-blue-100 text-blue-800', dot: 'bg-blue-500' },
  'Pending': { bg: 'bg-orange-100 text-orange-800', dot: 'bg-orange-500' },
  'Paid': { bg: 'bg-green-100 text-green-800', dot: 'bg-green-500' },
  'Unpaid': { bg: 'bg-red-100 text-red-800', dot: 'bg-red-500' },
  'Partial Payment': { bg: 'bg-amber-100 text-yellow-800', dot: 'bg-yellow-500' },
  'Inactive': { bg: 'bg-gray-100 text-gray-800', dot: 'bg-gray-500' },
  'No Show': { bg: 'bg-red-100 text-red-800', dot: 'bg-red-500' },
   'In Stock': { bg: 'bg-green-100 text-green-800', dot: 'bg-green-500' },
   'Out of Stock': { bg: 'bg-red-100 text-red-800', dot: 'bg-red-500' },
   'Low Stock': { bg: 'bg-amber-100 text-amber-800', dot: 'bg-amber-500' },
}

const badgeClass = computed(() => config[props.status]?.bg || 'bg-gray-100 text-gray-800')
const dotClass = computed(() => config[props.status]?.dot || 'bg-gray-400')
</script>
