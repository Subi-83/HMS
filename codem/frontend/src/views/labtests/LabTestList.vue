<template>
  <div class="space-y-6 fade-in">
    <!-- Header -->
    <div class="flex justify-between items-end pb-4 border-b border-slate-200">
      <div>
        <h2 class="text-xl font-bold text-slate-900 tracking-tight">Lab Tests</h2>
        <p class="text-sm text-slate-500 mt-0.5">Manage laboratory tests and track payments</p>
      </div>
    </div>

    <!-- Filter Cards -->
    <div class="grid grid-cols-4 gap-3">
      <button @click="activeFilter = 'all'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'all' ? 'border-slate-900 shadow-sm' : 'border-slate-200 hover:border-slate-400']">
        <div class="flex items-center justify-between mb-1">
          <p class="text-[11px] font-bold text-slate-500 uppercase tracking-wider">Total</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm',
            activeFilter === 'all' ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-600']"><Beaker class="w-4 h-4" /></div>
        </div>
        <p :class="['text-3xl font-bold mt-2', activeFilter === 'all' ? 'text-slate-900' : 'text-slate-700']">
          {{ labTestStore.list.length }}
        </p>
        <p class="text-[11px] text-slate-500 mt-1">All tests</p>
      </button>

      <button @click="activeFilter = 'Pending'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'Pending' ? 'border-amber-600 shadow-sm' : 'border-slate-200 hover:border-amber-300']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'Pending' ? 'text-amber-700' : 'text-slate-500']">Pending</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm',
            activeFilter === 'Pending' ? 'bg-amber-600 text-white' : 'bg-amber-50 text-amber-600']"><Hourglass class="w-4 h-4" /></div>
        </div>
        <p :class="['text-3xl font-bold mt-2', activeFilter === 'Pending' ? 'text-amber-700' : 'text-slate-700']">
          {{ countByStatus('Pending') }}
        </p>
        <p class="text-[11px] text-slate-500 mt-1">Awaiting test</p>
      </button>

      <button @click="activeFilter = 'Completed'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'Completed' ? 'border-emerald-600 shadow-sm' : 'border-slate-200 hover:border-emerald-300']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'Completed' ? 'text-emerald-700' : 'text-slate-500']">Completed</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm',
            activeFilter === 'Completed' ? 'bg-emerald-600 text-white' : 'bg-emerald-50 text-emerald-600']"><CheckCircle2 class="w-4 h-4" /></div>
        </div>
        <p :class="['text-3xl font-bold mt-2', activeFilter === 'Completed' ? 'text-emerald-700' : 'text-slate-700']">
          {{ countByStatus('Completed') }}
        </p>
        <p class="text-[11px] text-slate-500 mt-1">Done & paid</p>
      </button>

      <button @click="activeFilter = 'Cancelled'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'Cancelled' ? 'border-red-600 shadow-sm' : 'border-slate-200 hover:border-red-300']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'Cancelled' ? 'text-red-700' : 'text-slate-500']">Cancelled</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm',
            activeFilter === 'Cancelled' ? 'bg-red-600 text-white' : 'bg-red-50 text-red-600']"><XCircle class="w-4 h-4" /></div>
        </div>
        <p :class="['text-3xl font-bold mt-2', activeFilter === 'Cancelled' ? 'text-red-700' : 'text-slate-700']">
          {{ countByStatus('Cancelled') }}
        </p>
        <p class="text-[11px] text-slate-500 mt-1">Cancelled</p>
      </button>
    </div>

    <!-- Filter Indicator -->
    <div v-if="activeFilter !== 'all'" class="flex items-center gap-2 px-3 py-2 bg-slate-50 border border-slate-200 rounded-lg">
      <span class="text-xs text-slate-600">Filtering by:</span>
      <span :class="['px-2 py-0.5 rounded text-xs font-semibold',
        activeFilter === 'Pending' ? 'bg-amber-100 text-amber-700' :
        activeFilter === 'Completed' ? 'bg-emerald-100 text-emerald-700' :
        'bg-red-100 text-red-700']">{{ activeFilter }}</span>
      <button @click="activeFilter = 'all'" class="ml-auto text-xs text-slate-500 hover:text-slate-700 font-medium">
        Clear filter ✕
      </button>
    </div>

    <!-- Table -->
    <div class="bg-white border border-slate-200 rounded-lg overflow-hidden">
      <div class="px-4 py-3 border-b border-slate-200 flex justify-between items-center">
        <div class="flex items-center gap-2">
          <h3 class="font-bold text-slate-900 text-sm">{{ activeFilter === 'all' ? 'All' : activeFilter }} Lab Tests</h3>
          <span class="bg-slate-100 text-slate-600 text-[10px] px-2 py-0.5 rounded-full font-bold">{{ filteredTests.length }}</span>
        </div>
        <div class="relative">
          <input v-model="search" type="text" placeholder="Search lab tests..." 
            class="pl-8 pr-3 py-1.5 text-xs border border-slate-300 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500 w-56" />
          <SearchIcon class="w-3.5 h-3.5 absolute left-2.5 top-1/2 -translate-y-1/2 text-slate-400" />
        </div>
      </div>

      <div v-if="labTestStore.loading" class="p-12 text-center">
        <div class="w-6 h-6 border-2 border-slate-300 border-t-slate-700 rounded-full animate-spin mx-auto"></div>
      </div>

      <div v-else-if="filteredTests.length === 0" class="p-12 text-center">
        <Beaker class="w-10 h-10 mx-auto mb-2 text-slate-300 dark:text-slate-600" />
        <p class="text-sm font-semibold text-slate-700">No lab tests found</p>
      </div>

      <div v-else class="overflow-x-auto">
        <table class="w-full">
          <thead class="bg-slate-50 border-b border-slate-200">
            <tr>
              <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">ID</th>
              <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Patient</th>
              <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Test</th>
              <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Date</th>
              <th class="text-right px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Charges</th>
              <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Status</th>
              <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Payment</th>
              <th class="text-right px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Actions</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100">
            <tr v-for="test in filteredTests" :key="test.name" class="hover:bg-slate-50 transition-colors">
              <td class="px-4 py-3"><span class="font-mono text-xs text-slate-700">{{ test.name }}</span></td>
              <td class="px-4 py-3">
                <div class="flex items-center gap-2">
                  <div class="w-7 h-7 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-md flex items-center justify-center text-white text-[10px] font-bold flex-shrink-0">
                    {{ test.patient_name?.[0] }}
                  </div>
                  <span class="font-semibold text-slate-900 text-sm">{{ test.patient_name }}</span>
                </div>
              </td>
              <td class="px-4 py-3 text-sm text-slate-700">{{ test.test_name }}</td>
              <td class="px-4 py-3 text-sm text-slate-700">{{ formatDate(test.test_date) }}</td>
              <td class="px-4 py-3 text-right">
                <span class="font-bold text-orange-600 text-sm">₹{{ formatNum(test.charges) }}</span>
              </td>
              <td class="px-4 py-3"><StatusBadge :status="test.status" /></td>
              <td class="px-4 py-3"><StatusBadge :status="test.payment_status" /></td>
              <td class="px-4 py-3 text-right">
                <div class="flex items-center justify-end gap-1.5">
                  <button v-if="test.status === 'Pending' || test.status === 'In Progress'" 
                    @click="openPaymentModal(test)" 
                    class="px-2.5 py-1 text-[11px] font-semibold text-white bg-emerald-600 hover:bg-emerald-700 rounded transition-colors">
                    Complete & Pay
                  </button>
                  <button v-if="test.status === 'Pending' || test.status === 'In Progress'"
                    @click="cancelTest(test)"
                    class="px-2.5 py-1 text-[11px] font-semibold text-red-600 bg-red-50 hover:bg-red-100 rounded transition-colors">
                    Cancel
                  </button>
                  <span v-if="test.status === 'Completed' || test.status === 'Cancelled'" class="text-[11px] text-slate-400">—</span>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Payment Modal (Replaces old status modal) -->
    <Modal :show="showPaymentModal" title="Complete Lab Test" size="md" @close="closeModal">
      <div v-if="selectedTest" class="space-y-4">
        <!-- Test Info -->
        <div class="bg-slate-50 border border-slate-200 rounded-lg p-3">
          <div class="flex justify-between items-start">
            <div>
              <p class="text-[11px] text-slate-500 uppercase font-bold tracking-wider">Test</p>
              <p class="font-bold text-slate-900 text-sm mt-0.5">{{ selectedTest.test_name }}</p>
              <p class="text-[11px] text-slate-500 mt-0.5">{{ selectedTest.patient_name }} • {{ selectedTest.name }}</p>
            </div>
            <div class="text-right">
              <p class="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Total Charges</p>
              <p class="font-bold text-orange-600 text-lg mt-0.5">₹{{ formatNum(selectedTest.charges) }}</p>
            </div>
          </div>
        </div>

        <!-- Payment Options -->
        <div>
          <label class="block text-[11px] font-bold text-slate-600 mb-2 uppercase tracking-wider inline-flex items-center gap-1.5">
            <CircleDollarSign class="w-3.5 h-3.5" /> How was the payment made?
          </label>
          
          <div class="space-y-2">
            <!-- Fully Paid -->
            <button type="button" @click="paymentChoice = 'Paid'; partialAmount = selectedTest.charges"
              :class="['w-full flex items-center justify-between p-3 rounded-lg border-2 transition-all text-left',
                paymentChoice === 'Paid' ? 'border-emerald-500 bg-emerald-50' : 'border-slate-200 hover:border-emerald-300']">
              <div class="flex items-center gap-3">
                <div :class="['w-9 h-9 rounded-md flex items-center justify-center',
                  paymentChoice === 'Paid' ? 'bg-emerald-600 text-white' : 'bg-emerald-100 text-emerald-700']">
                  <CheckCheck class="w-5 h-5" />
                </div>
                <div>
                  <p :class="['font-bold text-sm', paymentChoice === 'Paid' ? 'text-emerald-700' : 'text-slate-700']">
                    Fully Paid
                  </p>
                  <p class="text-[10px] text-slate-500">Complete payment received</p>
                </div>
              </div>
              <span class="font-bold text-emerald-600 text-base">₹{{ formatNum(selectedTest.charges) }}</span>
            </button>

            <!-- Partially Paid -->
            <button type="button" @click="paymentChoice = 'Partial Payment'; partialAmount = Math.round(selectedTest.charges / 2)"
              :class="['w-full flex items-center justify-between p-3 rounded-lg border-2 transition-all text-left',
                paymentChoice === 'Partial Payment' ? 'border-amber-500 bg-amber-50' : 'border-slate-200 hover:border-amber-300']">
              <div class="flex items-center gap-3">
                <div :class="['w-9 h-9 rounded-md flex items-center justify-center',
                  paymentChoice === 'Partial Payment' ? 'bg-amber-600 text-white' : 'bg-amber-100 text-amber-700']">
                  <Hourglass class="w-5 h-5" />
                </div>
                <div>
                  <p :class="['font-bold text-sm', paymentChoice === 'Partial Payment' ? 'text-amber-700' : 'text-slate-700']">
                    Partially Paid
                  </p>
                  <p class="text-[10px] text-slate-500">Remaining will go to final bill</p>
                </div>
              </div>
            </button>

            <!-- Partial Amount Input -->
            <div v-if="paymentChoice === 'Partial Payment'" class="ml-12 bg-amber-50 border border-amber-200 rounded-lg p-3">
              <label class="block text-[10px] font-bold text-amber-800 mb-1.5 uppercase tracking-wider">Amount Paid *</label>
              <input v-model.number="partialAmount" type="number" min="1" :max="selectedTest.charges - 1" step="1"
                class="w-full px-3 py-2 text-sm border border-amber-300 rounded-md focus:outline-none focus:ring-2 focus:ring-amber-500 font-bold" />
              <div class="flex justify-between mt-2 text-[11px]">
                <span class="text-amber-700">Paid: <strong>₹{{ formatNum(partialAmount || 0) }}</strong></span>
                <span class="text-red-600">Remaining: <strong>₹{{ formatNum((selectedTest.charges || 0) - (partialAmount || 0)) }}</strong> → Goes to Bill</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Summary -->
        <div v-if="paymentChoice" class="bg-gradient-to-br from-slate-50 to-blue-50 border border-blue-200 rounded-lg p-3">
          <div class="grid grid-cols-3 gap-3 text-center">
            <div>
              <p class="text-[9px] text-slate-500 uppercase font-bold tracking-wider">Total</p>
              <p class="font-bold text-slate-800 text-sm mt-0.5">₹{{ formatNum(selectedTest.charges) }}</p>
            </div>
            <div>
              <p class="text-[9px] text-emerald-600 uppercase font-bold tracking-wider">Paid Now</p>
              <p class="font-bold text-emerald-600 text-sm mt-0.5">₹{{ formatNum(partialAmount || 0) }}</p>
            </div>
            <div>
              <p class="text-[9px] text-red-600 uppercase font-bold tracking-wider">To Bill</p>
              <p class="font-bold text-red-600 text-sm mt-0.5">₹{{ formatNum((selectedTest.charges || 0) - (partialAmount || 0)) }}</p>
            </div>
          </div>
        </div>

        <!-- Info -->
        <div class="bg-blue-50 border border-blue-200 rounded-md p-2 text-[11px] text-blue-800 flex items-start gap-1.5">
          <Info class="w-3.5 h-3.5 flex-shrink-0 mt-0.5" />
          <span>This will mark the test as <strong>Completed</strong> and update the patient's billing.</span>
        </div>

        <div class="flex justify-end gap-2 pt-3 border-t border-slate-200">
          <button type="button" @click="closeModal" 
            class="px-4 py-2 text-xs font-semibold text-slate-700 border border-slate-300 rounded-md hover:bg-slate-50">
            Cancel
          </button>
          <button type="button" @click="submitPayment" :disabled="submitting || !paymentChoice" 
            class="px-4 py-2 text-xs font-semibold text-white bg-emerald-600 hover:bg-emerald-700 rounded-md disabled:opacity-50 inline-flex items-center gap-1.5">
            <template v-if="submitting">Processing...</template><template v-else><CheckCircle2 class="w-3.5 h-3.5" />Complete &amp; Record Payment</template>
          </button>
        </div>
      </div>
    </Modal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useLabTestStore } from '@/stores'
import { labTestAPI } from '@/services/api'
import StatusBadge from '@/components/common/StatusBadge.vue'
import Modal from '@/components/common/Modal.vue'
import { useToast } from 'vue-toastification'
import dayjs from 'dayjs'

// ─── Lucide icons (Phase 1.7) ───
import {
  Beaker,            // TOTAL / empty state — lab work
  Hourglass,         // PENDING
  CheckCircle2,      // COMPLETED / submit
  XCircle,           // CANCELLED
  CircleDollarSign,  // "How was payment made?" header
  CheckCheck,        // Fully paid choice
  Wallet,            // (unused but available)
  Info,              // info banner
  Search as SearchIcon,
} from 'lucide-vue-next'

const labTestStore = useLabTestStore()
const toast = useToast()

const activeFilter = ref('Pending')
const search = ref('')
const submitting = ref(false)
const selectedTest = ref(null)
const showPaymentModal = ref(false)
const paymentChoice = ref('')
const partialAmount = ref(0)

const filteredTests = computed(() => {
  let list = labTestStore.list
  
  if (activeFilter.value !== 'all') {
    list = list.filter(t => t.status === activeFilter.value)
  }
  
  if (search.value) {
    const q = search.value.toLowerCase()
    list = list.filter(t => 
      (t.patient_name || '').toLowerCase().includes(q) ||
      (t.test_name || '').toLowerCase().includes(q) ||
      (t.name || '').toLowerCase().includes(q)
    )
  }
  
  return list
})

const countByStatus = (status) => labTestStore.list.filter(t => t.status === status).length
const formatDate = (d) => dayjs(d).format('DD MMM YYYY')
const formatNum = (n) => Number(n || 0).toLocaleString('en-IN')

const openPaymentModal = (test) => {
  selectedTest.value = test
  paymentChoice.value = ''
  partialAmount.value = 0
  showPaymentModal.value = true
}

const closeModal = () => {
  showPaymentModal.value = false
  selectedTest.value = null
  paymentChoice.value = ''
  partialAmount.value = 0
}

const submitPayment = async () => {
  if (!paymentChoice.value) return
  
  submitting.value = true
  try {
    const res = await labTestStore.updateStatus(
      selectedTest.value.name,
      'Completed',
      paymentChoice.value,
      paymentChoice.value === 'Paid' ? selectedTest.value.charges : partialAmount.value
    )
    
    if (res?.success) {
      closeModal()
    }
  } finally {
    submitting.value = false
  }
}

const cancelTest = async (test) => {
  const confirmed = window.confirm(
    'Cancel lab test "' + test.test_name + '" for ' + test.patient_name + '?\n\nThis will remove it from billing.'
  )
  if (!confirmed) return
  await labTestStore.cancelTest(test.name)
}

onMounted(() => labTestStore.fetchAll())
</script>
