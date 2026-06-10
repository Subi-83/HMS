<template>
  <div class="flex flex-col items-center justify-center h-full px-6 py-12 max-w-3xl mx-auto">
    
    <!-- Logo / Mark -->
    <div class="w-14 h-14 rounded-2xl bg-gradient-to-br from-violet-500 via-fuchsia-500 to-indigo-600 flex items-center justify-center shadow-lg shadow-violet-500/30 mb-6">
      <Sparkles class="w-7 h-7 text-white" />
    </div>

    <!-- Greeting -->
    <h1 class="text-3xl md:text-4xl font-semibold text-slate-900 dark:text-slate-100 tracking-tight text-center">
      {{ greeting }}{{ userName ? ', ' + userName : '' }}
    </h1>
    <p class="text-base text-slate-500 dark:text-slate-400 mt-3 text-center max-w-md">
      What would you like to discover about your hospital today?
    </p>

    <!-- Suggestion cards (2×2 grid) -->
    <div class="grid grid-cols-1 md:grid-cols-2 gap-3 mt-10 w-full">
      <button
        v-for="(s, i) in suggestions"
        :key="i"
        @click="$emit('pick', s.prompt)"
        class="group text-left p-4 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800/40 hover:border-violet-400 dark:hover:border-violet-500 hover:bg-violet-50/40 dark:hover:bg-violet-900/20 hover:shadow-md hover:shadow-violet-100 dark:hover:shadow-violet-900/10 transition-all"
      >
        <div class="flex items-start gap-3">
          <div :class="['w-9 h-9 rounded-lg flex items-center justify-center flex-shrink-0 transition-transform group-hover:scale-110', s.iconBg]">
            <component :is="s.icon" :class="['w-4 h-4', s.iconColor]" />
          </div>
          <div class="flex-1 min-w-0">
            <p class="text-sm font-medium text-slate-900 dark:text-slate-100 leading-snug">
              {{ s.title }}
            </p>
            <p class="text-xs text-slate-500 dark:text-slate-400 mt-1">
              {{ s.subtitle }}
            </p>
          </div>
        </div>
      </button>
    </div>

    <!-- Footer hint -->
    <p class="text-[11px] text-slate-400 dark:text-slate-500 mt-8 text-center">
      AI generates SQL based on your hospital schema · Always verify critical numbers
    </p>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import {
  Sparkles,
  TrendingUp,
  Users,
  Stethoscope,
  Calendar,
} from 'lucide-vue-next'

defineProps({
  userName: { type: String, default: '' },
})

defineEmits(['pick'])

// Time-aware greeting (matches Dashboard pattern)
const greeting = computed(() => {
  const h = new Date().getHours()
  if (h < 12) return 'Good morning'
  if (h < 17) return 'Good afternoon'
  return 'Good evening'
})

// 4 starter suggestions — feel free to customize
const suggestions = [
  {
    icon: TrendingUp,
    iconBg: 'bg-emerald-100 dark:bg-emerald-900/40',
    iconColor: 'text-emerald-600 dark:text-emerald-400',
    title: 'Top doctors by revenue',
    subtitle: 'Which doctor generated the most revenue?',
    prompt: 'Which doctors have generated the highest revenue?',
  },
  {
    icon: Users,
    iconBg: 'bg-blue-100 dark:bg-blue-900/40',
    iconColor: 'text-blue-600 dark:text-blue-400',
    title: 'Patient overview',
    subtitle: 'How many active patients do we have?',
    prompt: 'How many active patients do we have?',
  },
  {
    icon: Calendar,
    iconBg: 'bg-violet-100 dark:bg-violet-900/40',
    iconColor: 'text-violet-600 dark:text-violet-400',
    title: "Today's appointments",
    subtitle: 'Show me all appointments scheduled today',
    prompt: 'Show me all appointments scheduled today',
  },
  {
    icon: Stethoscope,
    iconBg: 'bg-amber-100 dark:bg-amber-900/40',
    iconColor: 'text-amber-600 dark:text-amber-400',
    title: 'Pending bills',
    subtitle: 'List all unpaid bills sorted by amount',
    prompt: 'List all unpaid bills sorted by amount',
  },
]
</script>
