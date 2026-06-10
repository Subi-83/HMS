<template>
  <div class="card card-hover p-6 cursor-pointer" @click="$emit('click')">
    <div class="flex items-center justify-between">
      <div>
        <p class="text-sm text-gray-500 font-medium">{{ label }}</p>
        <p class="text-3xl font-bold text-gray-900 mt-2">{{ formattedValue }}</p>
        <div v-if="trend !== undefined" class="flex items-center mt-2 space-x-1">
          <span :class="trend >= 0 ? 'text-green-600' : 'text-red-600'" class="text-xs font-semibold">
            {{ trend >= 0 ? '↑' : '↓' }} {{ Math.abs(trend) }}%
          </span>
          <span class="text-gray-400 text-xs">vs last month</span>
        </div>
      </div>
      <div :class="`w-14 h-14 rounded-xl flex items-center justify-center text-2xl ${bgColor}`">
        {{ icon }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  label: String,
  value: [Number, String],
  icon: String,
  color: { type: String, default: 'blue' },
  trend: Number,
})

defineEmits(['click'])

const formattedValue = computed(() => {
  if (typeof props.value === 'number') return props.value.toLocaleString()
  return props.value
})

const bgColor = computed(() => ({
  blue: 'bg-blue-50',
  green: 'bg-green-50',
  purple: 'bg-purple-50',
  orange: 'bg-orange-50',
  pink: 'bg-pink-50',
  yellow: 'bg-yellow-50',
  red: 'bg-red-50',
  cyan: 'bg-cyan-50',
}[props.color]))
</script>
