<template>
  <button
    @click.stop="$emit('toggle')"
    type="button"
    :disabled="disabled"
    :class="[
      'relative inline-flex items-center rounded-full transition-all duration-300 focus:outline-none focus:ring-2 focus:ring-offset-2',
      sizeClass,
      modelValue ? activeColor : inactiveColor,
      disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer',
    ]"
    :title="modelValue ? 'Click to deactivate' : 'Click to activate'"
  >
    <span
      :class="[
        'inline-block transform rounded-full bg-white shadow-md transition-transform duration-300',
        thumbSizeClass,
        modelValue ? translateClass : 'translate-x-0.5',
      ]"
    />
    <!-- Icon inside thumb -->
    <span 
      :class="[
        'absolute text-xs transition-all duration-300',
        modelValue ? 'left-1.5 opacity-100' : 'right-1.5 opacity-100'
      ]"
    >
      {{ modelValue ? '✓' : '✕' }}
    </span>
  </button>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  modelValue: { type: Boolean, default: false },
  disabled: { type: Boolean, default: false },
  size: { type: String, default: 'md' }, // sm, md, lg
  activeColor: { type: String, default: 'bg-green-500' },
  inactiveColor: { type: String, default: 'bg-gray-300' },
})

defineEmits(['toggle', 'update:modelValue'])

const sizeClass = computed(() => ({
  sm: 'h-5 w-9',
  md: 'h-6 w-11',
  lg: 'h-7 w-14',
}[props.size]))

const thumbSizeClass = computed(() => ({
  sm: 'h-4 w-4',
  md: 'h-5 w-5',
  lg: 'h-6 w-6',
}[props.size]))

const translateClass = computed(() => ({
  sm: 'translate-x-4',
  md: 'translate-x-5',
  lg: 'translate-x-7',
}[props.size]))
</script>
