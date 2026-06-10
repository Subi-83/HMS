<template>
  <div class="w-full max-w-3xl mx-auto px-4 pb-4">

    <!-- ── Quota warning (only when close to limit) ── -->
    <div v-if="showQuotaWarning"
      class="mb-2 flex items-center justify-center gap-2 text-[11px] text-amber-700 dark:text-amber-400">
      <AlertCircle class="w-3.5 h-3.5" />
      <span>{{ quotaRemaining }} {{ quotaRemaining === 1 ? 'query' : 'queries' }} remaining today</span>
    </div>

    <!-- ── Composer pill (button positioned absolutely INSIDE the pill) ── -->
    <div :class="['relative rounded-3xl border-2 bg-white dark:bg-slate-800 shadow-xl shadow-slate-300/30 dark:shadow-black/50 transition-all',
      focused
        ? 'border-violet-500 dark:border-violet-500 ring-4 ring-violet-100 dark:ring-violet-500/20'
        : 'border-slate-300 dark:border-slate-600 hover:border-slate-400 dark:hover:border-slate-500']">

      <!-- Textarea (with right padding to make room for absolute button) -->
      <textarea
        ref="textareaRef"
        :value="modelValue"
        @input="onInput"
        @keydown="onKeydown"
        @focus="focused = true"
        @blur="focused = false"
        :disabled="sending || quotaExhausted"
        :placeholder="placeholder"
        rows="1"
        class="block w-full resize-none bg-transparent pl-5 pr-14 py-3.5 text-[15px] text-slate-900 dark:text-slate-100 placeholder:text-slate-400 dark:placeholder:text-slate-400 focus:outline-none disabled:opacity-50 max-h-48 overflow-y-auto leading-relaxed rounded-3xl"
      ></textarea>

      <!-- Send button — absolutely positioned bottom-right inside pill -->
      <button
        @click="onSend"
        :disabled="!canSend"
        :class="['absolute bottom-2 right-2 w-9 h-9 rounded-xl flex items-center justify-center transition-all',
          canSend
            ? 'bg-slate-900 hover:bg-slate-700 dark:bg-white dark:hover:bg-slate-200 text-white dark:text-slate-900 shadow-md hover:scale-105 active:scale-95'
            : 'bg-transparent text-slate-300 dark:text-slate-600 cursor-not-allowed']"
        :title="sendButtonTitle"
      >
        <Loader2 v-if="sending" class="w-4 h-4 animate-spin" />
        <ArrowUp v-else class="w-4 h-4" stroke-width="2.5" />
      </button>
    </div>

    <!-- ── Disclaimer + clear button ── -->
    <div class="flex items-center justify-between mt-2 px-2">
      <p class="text-[10.5px] text-slate-400 dark:text-slate-500">
        AI generates SQL · Verify critical numbers before decisions
      </p>
      <button
        v-if="showClear"
        @click="$emit('clear')"
        class="text-[10.5px] text-slate-400 dark:text-slate-500 hover:text-red-500 dark:hover:text-red-400 transition-colors flex items-center gap-1"
      >
        <Trash2 class="w-3 h-3" /> Clear
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick, onMounted } from 'vue'
import { ArrowUp, Loader2, AlertCircle, Trash2 } from 'lucide-vue-next'

const props = defineProps({
  modelValue:     { type: String,  default: '' },
  sending:        { type: Boolean, default: false },
  quotaUsed:      { type: Number,  default: 0 },
  quotaLimit:     { type: Number,  default: 200 },
  placeholder:    { type: String,  default: 'Message AI Assistant...' },
  showClear:      { type: Boolean, default: false },
})

const emit = defineEmits(['update:modelValue', 'send', 'clear'])

const textareaRef = ref(null)
const focused = ref(false)

// Quota logic
const quotaExhausted = computed(() => props.quotaUsed >= props.quotaLimit)
const quotaRemaining = computed(() => Math.max(0, props.quotaLimit - props.quotaUsed))
const showQuotaWarning = computed(() => quotaRemaining.value > 0 && quotaRemaining.value <= 10)

const canSend = computed(() =>
  !props.sending &&
  !quotaExhausted.value &&
  props.modelValue.trim().length > 0
)

const sendButtonTitle = computed(() => {
  if (quotaExhausted.value) return 'Daily quota reached'
  if (props.sending) return 'Sending...'
  if (!props.modelValue.trim()) return 'Type a question first'
  return 'Send (Enter)'
})

function onInput(e) {
  emit('update:modelValue', e.target.value)
  autoGrow()
}

function onKeydown(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    if (canSend.value) onSend()
  }
}

function onSend() {
  if (!canSend.value) return
  emit('send')
  nextTick(() => {
    if (textareaRef.value) textareaRef.value.style.height = 'auto'
  })
}

function autoGrow() {
  const ta = textareaRef.value
  if (!ta) return
  ta.style.height = 'auto'
  ta.style.height = Math.min(ta.scrollHeight, 192) + 'px'
}

watch(() => props.modelValue, () => {
  nextTick(autoGrow)
})

onMounted(() => {
  nextTick(() => {
    autoGrow()
    textareaRef.value?.focus()
  })
})

defineExpose({
  focus: () => textareaRef.value?.focus(),
})
</script>
