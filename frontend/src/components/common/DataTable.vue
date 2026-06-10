<template>
  <div class="card overflow-hidden">
    <div class="flex items-center justify-between p-6 border-b border-gray-100">
      <div class="flex items-center space-x-3">
        <h3 class="font-semibold text-gray-800">{{ title }}</h3>
        <span class="bg-gray-100 text-gray-600 text-xs px-2 py-0.5 rounded-full font-medium">{{ data.length }}</span>
      </div>
      <div class="flex items-center space-x-3">
        <div class="relative">
          <input v-model="search" type="text" :placeholder="`Search...`" class="pl-8 pr-4 py-1.5 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 w-56" />
          <svg class="w-4 h-4 text-gray-400 absolute left-2.5 top-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
        </div>
        <slot name="actions" />
      </div>
    </div>

    <div v-if="loading" class="p-12 flex justify-center">
      <div class="w-8 h-8 border-4 border-primary-500 border-t-transparent rounded-full animate-spin"></div>
    </div>

    <div v-else-if="filtered.length === 0" class="p-12 text-center text-gray-400">
      <div class="text-5xl mb-3">📭</div>
      <p class="font-medium">No records found</p>
    </div>

    <div v-else class="overflow-x-auto">
      <table class="w-full">
        <thead class="bg-gray-50 border-b border-gray-100">
          <tr>
            <th v-for="col in columns" :key="col.key" class="text-left px-6 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wider">{{ col.label }}</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-50">
          <tr v-for="(row, idx) in paginated" :key="row.name || idx" class="hover:bg-blue-50/30 transition-colors cursor-pointer" @click="$emit('row-click', row)">
            <td v-for="col in columns" :key="col.key" class="px-6 py-3 text-sm text-gray-700">
              <slot :name="`cell-${col.key}`" :row="row" :value="row[col.key]">
                {{ row[col.key] || '—' }}
              </slot>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="filtered.length > pageSize" class="flex items-center justify-between px-6 py-3 border-t border-gray-100">
      <p class="text-sm text-gray-500">Showing {{ (page-1)*pageSize + 1 }} - {{ Math.min(page*pageSize, filtered.length) }} of {{ filtered.length }}</p>
      <div class="flex items-center space-x-2">
        <button @click="page--" :disabled="page === 1" class="px-3 py-1 text-sm border rounded disabled:opacity-40 hover:bg-gray-50">← Prev</button>
        <span class="text-sm text-gray-600 px-2">Page {{ page }} of {{ totalPages }}</span>
        <button @click="page++" :disabled="page === totalPages" class="px-3 py-1 text-sm border rounded disabled:opacity-40 hover:bg-gray-50">Next →</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  title: { type: String, default: 'Records' },
  columns: { type: Array, required: true },
  data: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  searchKeys: { type: Array, default: () => [] },
  pageSize: { type: Number, default: 10 },
})

defineEmits(['row-click'])

const search = ref('')
const page = ref(1)

const filtered = computed(() => {
  if (!search.value) return props.data
  const q = search.value.toLowerCase()
  return props.data.filter(row => props.searchKeys.some(k => row[k] && String(row[k]).toLowerCase().includes(q)))
})

const totalPages = computed(() => Math.ceil(filtered.value.length / props.pageSize))
const paginated = computed(() => filtered.value.slice((page.value-1)*props.pageSize, page.value*props.pageSize))
</script>
