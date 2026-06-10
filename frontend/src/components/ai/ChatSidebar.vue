<template>
  <aside :class="['relative flex flex-col h-full bg-slate-50 dark:bg-slate-900/60 border-r border-slate-200 dark:border-slate-700/60 transition-all duration-200',
    collapsed ? 'w-0 overflow-hidden' : 'w-64 flex-shrink-0']">

    <!-- ── Top: New chat button ── -->
    <div class="p-3 flex-shrink-0">
      <button
        @click="$emit('new')"
        class="w-full flex items-center justify-center gap-2 px-3 py-2.5 rounded-xl bg-gradient-to-br from-violet-500 to-fuchsia-600 hover:from-violet-600 hover:to-fuchsia-700 text-white text-sm font-semibold shadow-sm shadow-violet-500/20 hover:shadow-md hover:shadow-violet-500/30 transition-all"
      >
        <Plus class="w-4 h-4" strokeWidth="2.5" />
        New chat
      </button>
    </div>

    <!-- ── History list (scrollable) ── -->
    <div class="flex-1 overflow-y-auto px-2 pb-2 space-y-4 chat-history-scroll">

      <!-- Each date group -->
      <div v-for="group in groupedSessions" :key="group.label">
        <p class="text-[10px] font-bold text-slate-500 dark:text-slate-500 uppercase tracking-[0.12em] px-3 py-1.5 sticky top-0 bg-slate-50 dark:bg-slate-900/60 backdrop-blur z-10">
          {{ group.label }}
        </p>

        <ul class="space-y-0.5">
          <li v-for="item in group.items" :key="item.session.id">
            <button
              @click="$emit('switch', item.idx)"
              :class="['group w-full flex items-center gap-2 px-3 py-2 rounded-lg text-left transition-colors',
                item.idx === activeIdx
                  ? 'bg-violet-100 dark:bg-violet-900/40 text-violet-900 dark:text-violet-100'
                  : 'text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800/60']"
            >
              <MessageSquare :class="['w-3.5 h-3.5 flex-shrink-0',
                item.idx === activeIdx
                  ? 'text-violet-600 dark:text-violet-400'
                  : 'text-slate-400 dark:text-slate-500']" />
              <span class="flex-1 truncate text-[13px] font-medium">{{ item.session.title }}</span>

              <!-- Message count badge -->
              <span v-if="item.session.messages.length"
                :class="['text-[9px] font-bold px-1.5 py-0.5 rounded-full tabular-nums',
                  item.idx === activeIdx
                    ? 'bg-violet-200 dark:bg-violet-800/60 text-violet-700 dark:text-violet-200'
                    : 'bg-slate-200 dark:bg-slate-700 text-slate-500 dark:text-slate-400 group-hover:bg-slate-300 dark:group-hover:bg-slate-600']">
                {{ item.session.messages.length }}
              </span>

              <!-- Delete button (hover-revealed if not the only session) -->
              <span
                v-if="sessions.length > 1"
                @click.stop="confirmDelete(item.idx)"
                :class="['p-0.5 rounded transition-opacity flex-shrink-0',
                  item.idx === activeIdx
                    ? 'opacity-60 hover:opacity-100 hover:bg-violet-200 dark:hover:bg-violet-800/60'
                    : 'opacity-0 group-hover:opacity-60 hover:!opacity-100 hover:bg-red-100 dark:hover:bg-red-900/40 hover:text-red-600 dark:hover:text-red-400']"
                title="Delete chat"
              >
                <X class="w-3 h-3" />
              </span>
            </button>
          </li>
        </ul>
      </div>

      <!-- Empty list state -->
      <div v-if="sessions.length === 0" class="text-center text-xs text-slate-400 dark:text-slate-500 py-8">
        No conversations yet
      </div>
    </div>

    <!-- ── Bottom: actions + model badge ── -->
    <div class="flex-shrink-0 border-t border-slate-200 dark:border-slate-700/60 p-3 space-y-2">
      <!-- Clear all -->
      <button
        v-if="sessions.length > 0"
        @click="$emit('clear-all')"
        class="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-[12px] font-medium text-slate-600 dark:text-slate-400 hover:bg-red-50 dark:hover:bg-red-950/30 hover:text-red-600 dark:hover:text-red-400 transition-colors"
      >
        <Trash2 class="w-3.5 h-3.5" />
        Clear all conversations
      </button>

      <!-- Model + quota row -->
      <div class="flex items-center justify-between px-2 pt-1">
        <span class="text-[10px] font-mono text-slate-500 dark:text-slate-400 truncate" :title="modelLabel">
          {{ modelLabel }}
        </span>
        <span v-if="quotaUsed != null"
          :class="['text-[10px] font-bold tabular-nums px-1.5 py-0.5 rounded',
            quotaUsed >= quotaLimit
              ? 'bg-red-100 dark:bg-red-950/40 text-red-700 dark:text-red-400'
              : 'bg-emerald-100 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-400']">
          {{ quotaUsed }}/{{ quotaLimit }}
        </span>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { computed } from 'vue'
import { Plus, MessageSquare, X, Trash2 } from 'lucide-vue-next'

const props = defineProps({
  sessions:    { type: Array,  required: true },
  activeIdx:   { type: Number, required: true },
  collapsed:   { type: Boolean, default: false },
  modelLabel:  { type: String, default: '' },
  quotaUsed:   { type: Number, default: null },
  quotaLimit:  { type: Number, default: 200 },
})

const emit = defineEmits(['new', 'switch', 'delete', 'clear-all'])

// ─── Group sessions by date (Today / Yesterday / Last 7 days / Older) ───
const groupedSessions = computed(() => {
  if (!props.sessions.length) return []

  const now = Date.now()
  const ONE_DAY = 86_400_000

  const groups = {
    today:     { label: 'Today',           items: [] },
    yesterday: { label: 'Yesterday',       items: [] },
    week:      { label: 'Previous 7 days', items: [] },
    older:     { label: 'Older',           items: [] },
  }

  props.sessions.forEach((session, idx) => {
    // Use last message timestamp, or session id as fallback (sessions are time-based ids)
    const lastMsg = session.messages?.[session.messages.length - 1]
    let ts = lastMsg?.timestamp || extractTimestampFromId(session.id) || now
    if (typeof ts === 'number' && ts < 1e12) ts = ts * 1000  // seconds → ms

    const ageDays = (now - ts) / ONE_DAY

    if (ageDays < 1) groups.today.items.push({ session, idx })
    else if (ageDays < 2) groups.yesterday.items.push({ session, idx })
    else if (ageDays < 7) groups.week.items.push({ session, idx })
    else groups.older.items.push({ session, idx })
  })

  // Reverse each group so newest within group is at top
  Object.values(groups).forEach(g => g.items.reverse())

  // Only return groups with items
  return Object.values(groups).filter(g => g.items.length > 0)
})

// Try to extract a timestamp from session id like "chat-1780989000-abc"
function extractTimestampFromId(id) {
  if (!id) return null
  const m = String(id).match(/(\d{10,13})/)
  return m ? parseInt(m[1]) : null
}

function confirmDelete(idx) {
  const s = props.sessions[idx]
  const count = s?.messages?.length || 0
  if (count > 0) {
    if (!confirm(`Delete "${s.title}" (${count} message${count > 1 ? 's' : ''})?`)) return
  }
  emit('delete', idx)
}
</script>

<style scoped>
/* Subtle custom scrollbar */
.chat-history-scroll::-webkit-scrollbar {
  width: 6px;
}
.chat-history-scroll::-webkit-scrollbar-track {
  background: transparent;
}
.chat-history-scroll::-webkit-scrollbar-thumb {
  background: rgb(203 213 225 / 0.5);
  border-radius: 3px;
}
.dark .chat-history-scroll::-webkit-scrollbar-thumb {
  background: rgb(71 85 105 / 0.5);
}
.chat-history-scroll::-webkit-scrollbar-thumb:hover {
  background: rgb(148 163 184 / 0.8);
}
</style>
