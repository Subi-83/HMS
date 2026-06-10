<template>
  <Teleport to="body">
    <transition name="modal">
      <div v-if="show" class="fixed inset-0 z-50 overflow-y-auto" @click.self="$emit('close')">
        <div class="fixed inset-0 bg-black/50 backdrop-blur-sm" />
        <div class="flex min-h-full items-center justify-center p-4">
          <div :class="['relative bg-white rounded-2xl shadow-2xl w-full', sizeClasses]">
            <div class="flex items-center justify-between p-6 border-b border-gray-100">
              <h2 class="text-xl font-bold text-gray-800">{{ title }}</h2>
              <button @click="$emit('close')" class="w-8 h-8 rounded-lg hover:bg-gray-100 flex items-center justify-center text-gray-400 hover:text-gray-700">✕</button>
            </div>
            <div class="p-6 max-h-[70vh] overflow-y-auto">
              <slot />
            </div>
            <div v-if="$slots.footer" class="px-6 py-4 border-t border-gray-100 bg-gray-50 rounded-b-2xl">
              <slot name="footer" />
            </div>
          </div>
        </div>
      </div>
    </transition>
  </Teleport>
</template>

<script setup>
import { computed } from 'vue'
const props = defineProps({ show: Boolean, title: String, size: { type: String, default: 'md' } })
defineEmits(['close'])
const sizeClasses = computed(() => ({ sm: 'max-w-md', md: 'max-w-2xl', lg: 'max-w-4xl', xl: 'max-w-6xl' }[props.size]))
</script>

<style scoped>
.modal-enter-active, .modal-leave-active { transition: opacity 0.2s; }
.modal-enter-from, .modal-leave-to { opacity: 0; }
</style>
