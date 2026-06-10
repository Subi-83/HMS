<template>
  <div class="space-y-6 fade-in">
    <div class="flex justify-between items-end pb-4 border-b border-slate-200 dark:border-slate-700">
      <div>
        <h2 class="text-xl font-bold text-slate-900 dark:text-slate-100 tracking-tight">Prescriptions</h2>
        <p class="text-sm text-slate-500 dark:text-slate-400 mt-0.5">Manage patient prescriptions and payments</p>
      </div>
    </div>

    <!-- Filter Cards -->
    <div class="grid grid-cols-4 gap-3">
      <button @click="activeFilter = 'all'" :class="['bg-white dark:bg-slate-900 border rounded-lg p-4 text-left transition-all', activeFilter === 'all' ? 'border-slate-900 dark:border-slate-300 shadow-sm' : 'border-slate-200 dark:border-slate-700 hover:border-slate-400 dark:hover:border-slate-500']">
        <div class="flex items-center justify-between mb-1">
          <p class="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">Total</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm', activeFilter === 'all' ? 'bg-slate-900 text-white' : 'bg-slate-100']">📋</div>
        </div>
        <p class="text-3xl font-bold text-slate-900 dark:text-slate-100 mt-2">{{ prescriptionStore.list.length }}</p>
        <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-1">All prescriptions</p>
      </button>
      <button @click="activeFilter = 'Active'" :class="['bg-white dark:bg-slate-900 border rounded-lg p-4 text-left transition-all', activeFilter === 'Active' ? 'border-amber-600 shadow-sm' : 'border-slate-200 dark:border-slate-700 hover:border-amber-300 dark:hover:border-amber-700']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider', activeFilter === 'Active' ? 'text-amber-700' : 'text-slate-500']">Active</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm', activeFilter === 'Active' ? 'bg-amber-600 text-white' : 'bg-amber-50 text-amber-600']">⏳</div>
        </div>
        <p :class="['text-3xl font-bold mt-2', activeFilter === 'Active' ? 'text-amber-700' : 'text-slate-700']">{{ countByStatus('Active') }}</p>
        <p class="text-[11px] text-slate-500 mt-1">Pending payment</p>
      </button>
      <button @click="activeFilter = 'Completed'" :class="['bg-white dark:bg-slate-900 border rounded-lg p-4 text-left transition-all', activeFilter === 'Completed' ? 'border-emerald-600 shadow-sm' : 'border-slate-200 dark:border-slate-700 hover:border-emerald-300 dark:hover:border-emerald-700']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider', activeFilter === 'Completed' ? 'text-emerald-700' : 'text-slate-500']">Completed</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm', activeFilter === 'Completed' ? 'bg-emerald-600 text-white' : 'bg-emerald-50 text-emerald-600']">✓</div>
        </div>
        <p :class="['text-3xl font-bold mt-2', activeFilter === 'Completed' ? 'text-emerald-700' : 'text-slate-700']">{{ countByStatus('Completed') }}</p>
        <p class="text-[11px] text-slate-500 mt-1">Paid & done</p>
      </button>
      <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg p-4">
        <div class="flex items-center justify-between mb-1">
          <p class="text-[11px] font-bold text-purple-600 dark:text-purple-300 uppercase tracking-wider">Total Value</p>
          <div class="w-8 h-8 rounded-md bg-purple-50 dark:bg-purple-950/50 text-purple-600 dark:text-purple-300 flex items-center justify-center text-sm">💰</div>
        </div>
        <p class="text-2xl font-bold text-slate-900 dark:text-slate-100 mt-2">₹{{ formatNum(totalValue) }}</p>
        <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-1">Combined value</p>
      </div>
    </div>

    <div v-if="activeFilter !== 'all'" class="flex items-center gap-2 px-3 py-2 bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 rounded-lg">
      <span class="text-xs text-slate-600 dark:text-slate-300">Filtering:</span>
      <span :class="['px-2 py-0.5 rounded text-xs font-semibold', activeFilter === 'Active' ? 'bg-amber-100 dark:bg-amber-950/50 text-amber-700 dark:text-amber-300' : 'bg-emerald-100 dark:bg-emerald-950/50 text-emerald-700 dark:text-emerald-300']">{{ activeFilter }}</span>
      <button @click="activeFilter = 'all'" class="ml-auto text-xs text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 font-medium">Clear ✕</button>
    </div>

    <!-- Table -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg overflow-hidden">
      <div class="px-4 py-3 border-b border-slate-200 dark:border-slate-700 flex justify-between items-center">
        <div class="flex items-center gap-2">
          <h3 class="font-bold text-slate-900 dark:text-slate-100 text-sm">{{ activeFilter === 'all' ? 'All' : activeFilter }} Prescriptions</h3>
          <span class="bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 text-[10px] px-2 py-0.5 rounded-full font-bold">{{ filteredPrescriptions.length }}</span>
        </div>
        <div class="relative">
          <input v-model="search" type="text" placeholder="Search..." class="pl-8 pr-3 py-1.5 text-xs border border-slate-300 dark:border-slate-700 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500 w-56 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100" />
          <span class="absolute left-2.5 top-1/2 -translate-y-1/2 text-xs text-slate-400">🔍</span>
        </div>
      </div>

      <div v-if="prescriptionStore.loading" class="p-12 text-center">
        <div class="w-6 h-6 border-2 border-slate-300 border-t-slate-700 rounded-full animate-spin mx-auto"></div>
      </div>

      <div v-else-if="filteredPrescriptions.length === 0" class="p-12 text-center">
        <div class="text-3xl mb-2">📋</div>
        <p class="text-sm font-semibold text-slate-700 dark:text-slate-200">No prescriptions found</p>
      </div>

      <div v-else>
        <div class="grid grid-cols-12 gap-2 px-4 py-3 bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-700 text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">
          <div class="col-span-2">ID</div>
          <div class="col-span-2">Patient</div>
          <div class="col-span-2">Doctor</div>
          <div class="col-span-1">Date</div>
          <div class="col-span-1 text-center">Items</div>
          <div class="col-span-1 text-right">Total</div>
          <div class="col-span-1">Status</div>
          <div class="col-span-2 text-right">Actions</div>
        </div>

        <div class="divide-y divide-slate-100 dark:divide-slate-800">
          <div v-for="pres in filteredPrescriptions" :key="pres.name">
            <!-- Row -->
            <div @click="toggleExpand(pres.name)" :class="['grid grid-cols-12 gap-2 px-4 py-3 items-center cursor-pointer transition-colors', expandedItems.has(pres.name) ? 'bg-purple-50' : 'hover:bg-slate-50']">
              <div class="col-span-2"><span class="font-mono text-xs text-slate-700 dark:text-slate-300">{{ pres.name }}</span></div>
              <div class="col-span-2">
                <div class="flex items-center gap-2">
                  <div class="w-7 h-7 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-md flex items-center justify-center text-white text-[10px] font-bold flex-shrink-0">{{ pres.patient_name?.[0] }}</div>
                  <span class="font-semibold text-slate-900 dark:text-slate-100 text-sm truncate">{{ pres.patient_name }}</span>
                </div>
              </div>
              <div class="col-span-2 text-sm text-slate-700 dark:text-slate-200 truncate">{{ pres.doctor_name }}</div>
              <div class="col-span-1 text-sm text-slate-700 dark:text-slate-200">{{ formatDate(pres.prescription_date) }}</div>
              <div class="col-span-1 text-center">
                <span class="px-2 py-0.5 bg-purple-50 dark:bg-purple-950/50 text-purple-700 dark:text-purple-300 rounded text-xs font-semibold">{{ pres.medicines?.length || 0 }}</span>
              </div>
              <div class="col-span-1 text-right"><span class="font-bold text-purple-600 dark:text-purple-400 text-sm">₹{{ formatNum(pres.total_amount) }}</span></div>
              <div class="col-span-1">
                <StatusBadge :status="pres.status" />
              </div>
              <div class="col-span-2 text-right" @click.stop>
                <button v-if="pres.status === 'Active' || pres.status === 'Partial Payment'" @click="openPaymentModal(pres)"
                  class="px-2.5 py-1 text-[11px] font-semibold text-white bg-emerald-600 hover:bg-emerald-700 rounded transition-colors">
                  Complete & Pay
                </button>
                <span v-else-if="pres.status === 'Partial Payment'" class="text-[11px] text-amber-600 dark:text-amber-400 font-semibold">⏳ Partial</span>
                <span v-else class="text-[11px] text-emerald-600 dark:text-emerald-400 font-semibold">✓ Done</span>
              </div>
            </div>

            <!-- Expanded Medicine Details -->
            <transition enter-active-class="transition-all duration-200" enter-from-class="opacity-0 max-h-0" enter-to-class="opacity-100 max-h-[600px]" leave-active-class="transition-all duration-150" leave-from-class="opacity-100 max-h-[600px]" leave-to-class="opacity-0 max-h-0">
              <div v-if="expandedItems.has(pres.name)" class="bg-gradient-to-br from-slate-50 to-purple-50 dark:from-slate-800/60 dark:to-purple-950/30 border-t border-purple-100 dark:border-purple-900/40 overflow-hidden">
                <div class="px-4 py-4">
                  <div class="flex items-center justify-between mb-3">
                    <span class="text-[11px] font-bold text-purple-700 dark:text-purple-300 uppercase tracking-wider">💊 Prescribed Medicines</span>
                    <span class="text-[11px] text-slate-500 dark:text-slate-400">Total: <strong class="text-purple-700 dark:text-purple-300">₹{{ formatNum(pres.total_amount) }}</strong></span>
                  </div>
                  <div v-if="pres.medicines?.length" class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-md overflow-hidden">
                    <table class="w-full">
                      <thead class="bg-slate-50 dark:bg-slate-800/60 border-b border-slate-100 dark:border-slate-700">
                        <tr>
                          <th class="text-left px-3 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase">Medicine</th>
                          <th class="text-center px-3 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase">Freq</th>
                          <th class="text-center px-3 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase">Days</th>
                          <th class="text-center px-3 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase">Qty</th>
                          <th class="text-right px-3 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase">Amount</th>
                        </tr>
                      </thead>
                      <tbody class="divide-y divide-slate-100 dark:divide-slate-800">
                        <tr v-for="(med, i) in pres.medicines" :key="i" class="hover:bg-purple-50/30 dark:hover:bg-purple-950/20">
                          <td class="px-3 py-2 text-xs font-semibold text-slate-800 dark:text-slate-100">{{ med.medicine }}</td>
                          <td class="px-3 py-2 text-center"><span class="px-1.5 py-0.5 bg-blue-50 dark:bg-blue-950/50 text-blue-700 dark:text-blue-300 rounded text-[10px] font-semibold">{{ med.frequency }}</span></td>
                          <td class="px-3 py-2 text-center text-xs text-slate-700 dark:text-slate-200">{{ med.duration_days }}d</td>
                          <td class="px-3 py-2 text-center text-xs font-bold text-slate-800 dark:text-slate-100">{{ med.quantity }}</td>
                          <td class="px-3 py-2 text-right text-xs font-bold text-purple-600 dark:text-purple-400">₹{{ formatNum(med.amount) }}</td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
            </transition>
          </div>
        </div>
      </div>
    </div>

    <!-- Payment Modal -->
    <Modal :show="showPaymentModal" title="Complete Prescription" size="md" @close="closeModal">
      <div v-if="selectedPres" class="space-y-4">
        <div class="bg-slate-50 border border-slate-200 rounded-lg p-3">
          <div class="flex justify-between items-start">
            <div>
              <p class="text-[11px] text-slate-500 uppercase font-bold tracking-wider">Prescription</p>
              <p class="font-bold text-slate-900 text-sm mt-0.5">{{ selectedPres.patient_name }}</p>
              <p class="text-[11px] text-slate-500 mt-0.5">{{ selectedPres.name }} • {{ selectedPres.medicines?.length || 0 }} medicines</p>
            </div>
            <div class="text-right">
              <p class="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Total</p>
              <p class="font-bold text-purple-600 text-lg mt-0.5">₹{{ formatNum(selectedPres.total_amount) }}</p>
            </div>
          </div>
        </div>

        <div>
          <label class="block text-[11px] font-bold text-slate-600 mb-2 uppercase tracking-wider">💰 Payment Status</label>
          <div class="space-y-2">
            <button type="button" @click="paymentChoice = 'Paid'; partialAmount = selectedPres.total_amount"
              :class="['w-full flex items-center justify-between p-3 rounded-lg border-2 transition-all text-left',
                paymentChoice === 'Paid' ? 'border-emerald-500 bg-emerald-50' : 'border-slate-200 hover:border-emerald-300']">
              <div class="flex items-center gap-3">
                <div :class="['w-9 h-9 rounded-md flex items-center justify-center text-lg', paymentChoice === 'Paid' ? 'bg-emerald-600 text-white' : 'bg-emerald-100']">✅</div>
                <div>
                  <p :class="['font-bold text-sm', paymentChoice === 'Paid' ? 'text-emerald-700' : 'text-slate-700']">Fully Paid</p>
                  <p class="text-[10px] text-slate-500">Complete payment received</p>
                </div>
              </div>
              <span class="font-bold text-emerald-600 text-base">₹{{ formatNum(selectedPres.total_amount) }}</span>
            </button>

            <button type="button" @click="paymentChoice = 'Partial Payment'; partialAmount = Math.round(selectedPres.total_amount / 2)"
              :class="['w-full flex items-center justify-between p-3 rounded-lg border-2 transition-all text-left',
                paymentChoice === 'Partial Payment' ? 'border-amber-500 bg-amber-50' : 'border-slate-200 hover:border-amber-300']">
              <div class="flex items-center gap-3">
                <div :class="['w-9 h-9 rounded-md flex items-center justify-center text-lg', paymentChoice === 'Partial Payment' ? 'bg-amber-600 text-white' : 'bg-amber-100']">⏳</div>
                <div>
                  <p :class="['font-bold text-sm', paymentChoice === 'Partial Payment' ? 'text-amber-700' : 'text-slate-700']">Partially Paid</p>
                  <p class="text-[10px] text-slate-500">Remaining goes to final bill</p>
                </div>
              </div>
            </button>

            <div v-if="paymentChoice === 'Partial Payment'" class="ml-12 bg-amber-50 border border-amber-200 rounded-lg p-3">
              <label class="block text-[10px] font-bold text-amber-800 mb-1.5 uppercase tracking-wider">Amount Paid *</label>
              <input v-model.number="partialAmount" type="number" min="1" :max="selectedPres.total_amount - 1" step="1"
                class="w-full px-3 py-2 text-sm border border-amber-300 rounded-md focus:outline-none focus:ring-2 focus:ring-amber-500 font-bold" />
              <div class="flex justify-between mt-2 text-[11px]">
                <span class="text-amber-700">Paid: <strong>₹{{ formatNum(partialAmount || 0) }}</strong></span>
                <span class="text-red-600">Remaining: <strong>₹{{ formatNum((selectedPres.total_amount || 0) - (partialAmount || 0)) }}</strong></span>
              </div>
            </div>
          </div>
        </div>

        <div v-if="paymentChoice" class="bg-gradient-to-br from-slate-50 to-blue-50 border border-blue-200 rounded-lg p-3">
          <div class="grid grid-cols-3 gap-3 text-center">
            <div>
              <p class="text-[9px] text-slate-500 uppercase font-bold">Total</p>
              <p class="font-bold text-slate-800 text-sm mt-0.5">₹{{ formatNum(selectedPres.total_amount) }}</p>
            </div>
            <div>
              <p class="text-[9px] text-emerald-600 uppercase font-bold">Paid Now</p>
              <p class="font-bold text-emerald-600 text-sm mt-0.5">₹{{ formatNum(partialAmount || 0) }}</p>
            </div>
            <div>
              <p class="text-[9px] text-red-600 uppercase font-bold">To Bill</p>
              <p class="font-bold text-red-600 text-sm mt-0.5">₹{{ formatNum((selectedPres.total_amount || 0) - (partialAmount || 0)) }}</p>
            </div>
          </div>
        </div>

        <div class="bg-blue-50 border border-blue-200 rounded-md p-2 text-[11px] text-blue-800">
          ℹ️ Marks prescription as <strong>Completed</strong> and updates the patient's billing.
        </div>

        <div class="flex justify-end gap-2 pt-3 border-t border-slate-200">
          <button @click="closeModal" class="px-4 py-2 text-xs font-semibold text-slate-700 border border-slate-300 rounded-md hover:bg-slate-50">Cancel</button>
          <button @click="submitPayment" :disabled="submitting || !paymentChoice"
            class="px-4 py-2 text-xs font-semibold text-white bg-emerald-600 hover:bg-emerald-700 rounded-md disabled:opacity-50">
            {{ submitting ? 'Processing...' : '✓ Complete & Record Payment' }}
          </button>
        </div>
      </div>
    </Modal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { usePrescriptionStore } from '@/stores'
import StatusBadge from '@/components/common/StatusBadge.vue'
import Modal from '@/components/common/Modal.vue'
import { useToast } from 'vue-toastification'
import dayjs from 'dayjs'

const router = useRouter()
const prescriptionStore = usePrescriptionStore()
const toast = useToast()

const activeFilter = ref('Active')
const search = ref('')
const submitting = ref(false)
const selectedPres = ref(null)
const showPaymentModal = ref(false)
const paymentChoice = ref('')
const partialAmount = ref(0)
const expandedItems = ref(new Set())

const filteredPrescriptions = computed(() => {
  let list = prescriptionStore.list
  if (activeFilter.value === 'Active') {
    list = list.filter(p => p.status === 'Active' || p.status === 'Partial Payment')
  } else if (activeFilter.value !== 'all') {
    list = list.filter(p => p.status === activeFilter.value)
  }
  if (search.value) {
    const q = search.value.toLowerCase()
    list = list.filter(p => (p.patient_name || '').toLowerCase().includes(q) || (p.doctor_name || '').toLowerCase().includes(q) || (p.name || '').toLowerCase().includes(q))
  }
  return list
})

const totalValue = computed(() => prescriptionStore.list.reduce((s, p) => s + (Number(p.total_amount) || 0), 0))
const countByStatus = (status) => {
  if (status === 'Active') {
    return prescriptionStore.list.filter(p => p.status === 'Active' || p.status === 'Partial Payment').length
  }
  return prescriptionStore.list.filter(p => p.status === status).length
}
const formatNum = (n) => Number(n || 0).toLocaleString('en-IN')
const formatDate = (d) => dayjs(d).format('DD MMM YYYY')

const toggleExpand = (name) => {
  if (expandedItems.value.has(name)) expandedItems.value.delete(name)
  else expandedItems.value.add(name)
  expandedItems.value = new Set(expandedItems.value)
}

const openPaymentModal = (pres) => {
  selectedPres.value = pres
  paymentChoice.value = ''
  partialAmount.value = 0
  showPaymentModal.value = true
}

const closeModal = () => {
  showPaymentModal.value = false
  selectedPres.value = null
  paymentChoice.value = ''
  partialAmount.value = 0
}

const submitPayment = async () => {
  if (!paymentChoice.value) return
  submitting.value = true
  try {
    const paidAmt = paymentChoice.value === 'Paid' 
      ? selectedPres.value.total_amount 
      : partialAmount.value
    const remaining = selectedPres.value.total_amount - paidAmt
    
    const res = await prescriptionStore.updatePayment(
      selectedPres.value.name,
      paymentChoice.value,
      paidAmt
    )
    if (res?.success) {
      closeModal()
      
      if (paymentChoice.value === 'Paid') {
        toast.success('Prescription fully paid! Generate bill from Encounters.')
      } else {
        toast.info(
          'Partial payment recorded (₹' + paidAmt + '). ' +
          'Remaining ₹' + remaining + ' will be in the final bill. ' +
          'Generate bill from Encounters.'
        )
      }
      
      setTimeout(() => {
        router.push('/encounters')
      }, 1000)
    }
  } finally { submitting.value = false }
}

onMounted(() => prescriptionStore.fetchAll())
</script>
