<template>
  <div v-if="bill" class="space-y-4 fade-in">
    <!-- Top Bar -->
    <div class="flex justify-between items-center pb-3 border-b border-slate-200">
      <div class="flex items-center gap-3">
        <button @click="$router.push('/billing')" class="p-1.5 hover:bg-slate-100 rounded-md">←</button>
        <div>
          <h2 class="text-lg font-bold text-slate-900">Bill Details</h2>
          <p class="text-xs text-slate-500">{{ bill.name }} • {{ formatDate(bill.billing_date) }}</p>
        </div>
      </div>
      <div class="flex items-center gap-2">
        <StatusBadge :status="bill.payment_status" />
        <button v-if="bill.payment_status !== 'Paid'" @click="showPayment = true" 
          class="px-3.5 py-1.5 text-xs font-semibold text-white bg-emerald-600 hover:bg-emerald-700 rounded-md">
          💰 Record Payment
        </button>
        <button @click="printBill" 
          class="px-3.5 py-1.5 text-xs font-semibold text-slate-700 bg-slate-100 hover:bg-slate-200 rounded-md flex items-center gap-1">
          🖨️ Print
        </button>
        <button @click="downloadPDF" 
          class="px-3.5 py-1.5 text-xs font-semibold text-white bg-blue-600 hover:bg-blue-700 rounded-md flex items-center gap-1">
          📄 Download PDF
        </button>
      </div>
    </div>

    <div class="grid grid-cols-12 gap-4">
      <!-- LEFT: Bill Summary -->
      <div class="col-span-4 space-y-3">
        <!-- Patient Card -->
        <div class="bg-white border border-slate-200 rounded-lg p-4">
          <div class="flex items-center gap-3 mb-4">
            <div class="w-12 h-12 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-md flex items-center justify-center text-white text-sm font-bold">
              {{ bill.patient_details?.patient_name?.[0] }}
            </div>
            <div>
              <h3 class="font-bold text-slate-900 text-sm">{{ bill.patient_details?.patient_name }}</h3>
              <p class="text-xs text-slate-500">{{ bill.patient }}</p>
            </div>
          </div>
          <div class="space-y-1.5 text-xs">
            <div class="flex justify-between"><span class="text-slate-500">Age</span><span class="font-medium">{{ bill.patient_details?.age }}</span></div>
            <div class="flex justify-between"><span class="text-slate-500">Gender</span><span class="font-medium">{{ bill.patient_details?.gender }}</span></div>
            <div class="flex justify-between"><span class="text-slate-500">Blood</span><span class="font-bold text-red-600">{{ bill.patient_details?.blood_group || '—' }}</span></div>
            <div class="flex justify-between"><span class="text-slate-500">Phone</span><span class="font-medium">{{ bill.patient_details?.phone }}</span></div>
          </div>
        </div>

        <!-- Doctor Card -->
        <div v-if="bill.doctor_details" class="bg-white border border-slate-200 rounded-lg p-4">
          <h4 class="text-[11px] font-bold text-slate-500 uppercase tracking-wider mb-2">Attending Doctor</h4>
          <p class="font-bold text-slate-900 text-sm">{{ bill.doctor_details.doctor_name }}</p>
          <p class="text-xs text-slate-500 mt-0.5">{{ bill.doctor_details.specialization }}</p>
          <p class="text-xs text-slate-500 mt-1">Fee: <span class="font-bold text-slate-700">₹{{ bill.doctor_details.consultation_fee }}</span></p>
        </div>

        <!-- Encounter Info -->
        <div v-if="bill.encounter_details" class="bg-white border border-slate-200 rounded-lg p-4">
          <h4 class="text-[11px] font-bold text-slate-500 uppercase tracking-wider mb-2">Encounter</h4>
          <p class="font-mono text-xs text-slate-700">{{ bill.encounter_details.name }}</p>
          <p class="text-[11px] text-slate-500 mt-0.5">{{ formatDate(bill.encounter_details.encounter_date) }}</p>
          <div v-if="bill.encounter_details.chief_complaint" class="mt-3 pt-3 border-t border-slate-100">
            <p class="text-[10px] text-slate-500 uppercase font-semibold">Chief Complaint</p>
            <p class="text-xs text-slate-700 mt-1">{{ bill.encounter_details.chief_complaint }}</p>
          </div>
          <div v-if="bill.encounter_details.diagnosis" class="mt-2">
            <p class="text-[10px] text-slate-500 uppercase font-semibold">Diagnosis</p>
            <p class="text-xs text-slate-700 mt-1">{{ bill.encounter_details.diagnosis }}</p>
          </div>
        </div>
      </div>

      <!-- RIGHT: Bill Details -->
      <div class="col-span-8 space-y-4">
        <!-- Amount Summary -->
        <div class="bg-gradient-to-br from-slate-900 to-blue-900 rounded-lg p-5 text-white shadow-lg">
          <div class="grid grid-cols-3 gap-6">
            <div>
              <p class="text-[10px] text-blue-300 uppercase tracking-wider font-bold">Total Amount</p>
              <p class="text-2xl font-bold mt-1">₹{{ formatNum(bill.total_amount) }}</p>
            </div>
            <div>
              <p class="text-[10px] text-emerald-300 uppercase tracking-wider font-bold">Amount Paid</p>
              <p class="text-2xl font-bold mt-1 text-emerald-300">₹{{ formatNum(bill.amount_paid) }}</p>
            </div>
            <div>
              <p class="text-[10px] text-red-300 uppercase tracking-wider font-bold">Pending</p>
              <p class="text-2xl font-bold mt-1 text-red-300">₹{{ formatNum(bill.pending_amount) }}</p>
            </div>
          </div>
          
          <!-- Progress Bar -->
          <div class="mt-4">
            <div class="h-2 bg-white/10 rounded-full overflow-hidden">
              <div class="h-full bg-gradient-to-r from-emerald-400 to-emerald-300 transition-all duration-500"
                :style="{ width: `${(bill.amount_paid / bill.total_amount * 100) || 0}%` }"></div>
            </div>
            <p class="text-[11px] text-blue-200 mt-1.5 text-right">
              {{ Math.round((bill.amount_paid / bill.total_amount * 100) || 0) }}% collected
            </p>
          </div>
        </div>

        <!-- Charges Breakdown -->
        <div class="bg-white border border-slate-200 rounded-lg overflow-hidden">
          <div class="px-4 py-2.5 bg-slate-50 border-b border-slate-200">
            <h3 class="font-bold text-slate-900 text-sm">Charges Breakdown</h3>
          </div>
          <div class="divide-y divide-slate-100">
            <div class="px-4 py-3 flex justify-between items-center">
              <div class="flex items-center gap-3">
                <div class="w-8 h-8 bg-blue-50 rounded-md flex items-center justify-center text-sm">🩺</div>
                <div>
                  <p class="text-sm font-semibold text-slate-800">Consultation Fee</p>
                  <p class="text-[11px] text-slate-500">Doctor consultation charges</p>
                </div>
              </div>
              <p class="font-bold text-slate-900">₹{{ formatNum(bill.consultation_fee) }}</p>
            </div>

            <div class="px-4 py-3 flex justify-between items-center">
              <div class="flex items-center gap-3">
                <div class="w-8 h-8 bg-purple-50 rounded-md flex items-center justify-center text-sm">💊</div>
                <div>
                  <p class="text-sm font-semibold text-slate-800">Medicine Charges</p>
                  <p class="text-[11px] text-slate-500">
                    {{ bill.prescription_details?.medicines?.length || 0 }} medicines prescribed
                  </p>
                </div>
              </div>
              <p class="font-bold text-purple-600">₹{{ formatNum(bill.medicine_charges) }}</p>
            </div>

            <div class="px-4 py-3 flex justify-between items-center">
              <div class="flex items-center gap-3">
                <div class="w-8 h-8 bg-orange-50 rounded-md flex items-center justify-center text-sm">🧪</div>
                <div>
                  <p class="text-sm font-semibold text-slate-800">Lab Tests</p>
                  <p class="text-[11px] text-slate-500">
                    {{ bill.lab_tests?.length || 0 }} tests ordered
                  </p>
                </div>
              </div>
              <p class="font-bold text-orange-600">₹{{ formatNum(bill.lab_charges) }}</p>
            </div>

            <div v-if="bill.other_charges > 0" class="px-4 py-3 flex justify-between items-center">
              <div class="flex items-center gap-3">
                <div class="w-8 h-8 bg-slate-100 rounded-md flex items-center justify-center text-sm">📋</div>
                <p class="text-sm font-semibold text-slate-800">Other Charges</p>
              </div>
              <p class="font-bold text-slate-700">₹{{ formatNum(bill.other_charges) }}</p>
            </div>

            <div v-if="bill.discount > 0" class="px-4 py-3 flex justify-between items-center bg-emerald-50">
              <div class="flex items-center gap-3">
                <div class="w-8 h-8 bg-emerald-100 rounded-md flex items-center justify-center text-sm">🎁</div>
                <p class="text-sm font-semibold text-emerald-700">Discount</p>
              </div>
              <p class="font-bold text-emerald-600">-₹{{ formatNum(bill.discount) }}</p>
            </div>

            <div class="px-4 py-3 flex justify-between items-center bg-slate-50">
              <p class="text-sm font-bold text-slate-900 uppercase tracking-wider">Grand Total</p>
              <p class="font-bold text-slate-900 text-lg">₹{{ formatNum(bill.total_amount) }}</p>
            </div>
          </div>
        </div>

        <!-- Medicines List -->
        <div v-if="bill.prescription_details?.medicines?.length" 
          class="bg-white border border-slate-200 rounded-lg overflow-hidden">
          <div class="px-4 py-2.5 bg-slate-50 border-b border-slate-200 flex items-center justify-between">
            <h3 class="font-bold text-slate-900 text-sm flex items-center gap-2">
              <span>💊</span> Prescribed Medicines
            </h3>
            <span class="text-[10px] bg-purple-100 text-purple-700 px-1.5 py-0.5 rounded font-semibold">
              {{ bill.prescription_details.medicines.length }}
            </span>
          </div>
          <div class="divide-y divide-slate-100">
            <div v-for="(med, i) in bill.prescription_details.medicines" :key="i" 
              class="px-4 py-2.5 flex items-center justify-between text-xs">
              <div class="flex-1">
                <p class="font-semibold text-slate-800">{{ med.medicine }}</p>
                <p class="text-[10px] text-slate-500 mt-0.5">
                  {{ med.dosage }} • {{ med.frequency }} • {{ med.duration_days }} days
                  <span v-if="med.timing">• {{ med.timing }}</span>
                </p>
              </div>
              <div class="text-right ml-4">
                <p class="text-[10px] text-slate-500">{{ med.quantity }} × ₹{{ med.unit_price }}</p>
                <p class="font-bold text-purple-600">₹{{ formatNum(med.amount) }}</p>
              </div>
            </div>
          </div>
        </div>

        <!-- Lab Tests List -->
        <div v-if="bill.lab_tests?.length" 
          class="bg-white border border-slate-200 rounded-lg overflow-hidden">
          <div class="px-4 py-2.5 bg-slate-50 border-b border-slate-200 flex items-center justify-between">
            <h3 class="font-bold text-slate-900 text-sm flex items-center gap-2">
              <span>🧪</span> Lab Tests
            </h3>
            <span class="text-[10px] bg-orange-100 text-orange-700 px-1.5 py-0.5 rounded font-semibold">
              {{ bill.lab_tests.length }}
            </span>
          </div>
          <div class="divide-y divide-slate-100">
            <div v-for="(test, i) in bill.lab_tests" :key="i" 
              class="px-4 py-2.5 flex items-center justify-between text-xs">
              <div class="flex-1">
                <p class="font-semibold text-slate-800">{{ test.test_name }}</p>
                <p class="text-[10px] text-slate-500 mt-0.5">{{ formatDate(test.test_date) }}</p>
              </div>
              <div class="flex items-center gap-2">
                <StatusBadge :status="test.status" />
                <p class="font-bold text-orange-600 ml-2">₹{{ formatNum(test.charges) }}</p>
              </div>
            </div>
          </div>
        </div>

        <!-- Payment History -->
        <div class="bg-white border border-slate-200 rounded-lg overflow-hidden">
          <div class="px-4 py-2.5 bg-slate-50 border-b border-slate-200 flex items-center justify-between">
            <h3 class="font-bold text-slate-900 text-sm flex items-center gap-2">
              <span>💳</span> Payment History
            </h3>
            <span class="text-[10px] bg-emerald-100 text-emerald-700 px-1.5 py-0.5 rounded font-semibold">
              {{ bill.payments?.length || 0 }}
            </span>
          </div>
          <div v-if="!bill.payments?.length" class="p-6 text-center text-xs text-slate-400">
            No payments recorded yet
          </div>
          <div v-else class="divide-y divide-slate-100">
            <div v-for="(pay, i) in bill.payments" :key="i" 
              class="px-4 py-2.5 flex items-center justify-between text-xs">
              <div class="flex items-center gap-3">
                <div class="w-8 h-8 bg-emerald-50 rounded-md flex items-center justify-center text-sm">
                  {{ getPaymentIcon(pay.mode) }}
                </div>
                <div>
                  <p class="font-semibold text-slate-800">{{ pay.mode }}</p>
                  <p class="text-[10px] text-slate-500 mt-0.5">
                    {{ formatDate(pay.payment_date) }}
                    <span v-if="pay.remarks">• {{ pay.remarks }}</span>
                  </p>
                </div>
              </div>
              <p class="font-bold text-emerald-600">+₹{{ formatNum(pay.amount) }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Payment Modal -->
    <Modal :show="showPayment" title="Record Payment" size="sm" @close="showPayment = false">
      <div class="space-y-4">
        <div class="grid grid-cols-3 gap-2">
          <div class="text-center p-2 bg-slate-50 rounded">
            <p class="text-[9px] text-slate-500 uppercase">Total</p>
            <p class="font-bold text-slate-900 text-sm">₹{{ formatNum(bill.total_amount) }}</p>
          </div>
          <div class="text-center p-2 bg-emerald-50 rounded">
            <p class="text-[9px] text-emerald-600 uppercase">Paid</p>
            <p class="font-bold text-emerald-700 text-sm">₹{{ formatNum(bill.amount_paid) }}</p>
          </div>
          <div class="text-center p-2 bg-red-50 rounded">
            <p class="text-[9px] text-red-600 uppercase">Pending</p>
            <p class="font-bold text-red-700 text-sm">₹{{ formatNum(bill.pending_amount) }}</p>
          </div>
        </div>

        <form @submit.prevent="recordPayment" class="space-y-3">
          <div>
            <label class="block text-[11px] font-bold text-slate-600 mb-1 uppercase tracking-wider">Amount *</label>
            <input v-model.number="payment.amount" type="number" required min="0.01" 
              :max="bill.pending_amount" step="0.01" 
              class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-emerald-500" />
            <button type="button" @click="payment.amount = bill.pending_amount" 
              class="text-[10px] text-blue-600 hover:underline mt-1">
              Pay full pending amount
            </button>
          </div>
          <div>
            <label class="block text-[11px] font-bold text-slate-600 mb-1 uppercase tracking-wider">Payment Mode *</label>
            <select v-model="payment.mode" required 
              class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-emerald-500">
              <option value="">Select</option>
              <option>Cash</option>
              <option>Card</option>
              <option>Online Transfer</option>
              <option>Cheque</option>
              <option>Insurance</option>
            </select>
          </div>
          <div>
            <label class="block text-[11px] font-bold text-slate-600 mb-1 uppercase tracking-wider">Remarks</label>
            <input v-model="payment.remarks" 
              class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-emerald-500" />
          </div>
          <div class="flex justify-end gap-2 pt-3 border-t border-slate-200">
            <button type="button" @click="showPayment = false" 
              class="px-4 py-2 text-xs font-semibold text-slate-700 border border-slate-300 rounded-md hover:bg-slate-50">
              Cancel
            </button>
            <button type="submit" :disabled="submitting" 
              class="px-4 py-2 text-xs font-semibold text-white bg-emerald-600 hover:bg-emerald-700 rounded-md disabled:opacity-50">
              {{ submitting ? 'Recording...' : `Record ₹${payment.amount || 0}` }}
            </button>
          </div>
        </form>
      </div>
    </Modal>
  </div>

  <div v-else class="flex justify-center py-12">
    <div class="w-6 h-6 border-2 border-slate-300 border-t-slate-700 rounded-full animate-spin"></div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useBillingStore } from '@/stores'
import StatusBadge from '@/components/common/StatusBadge.vue'
import Modal from '@/components/common/Modal.vue'
import dayjs from 'dayjs'

const route = useRoute()
const billingStore = useBillingStore()

const bill = computed(() => billingStore.current)
const showPayment = ref(false)
const submitting = ref(false)
const payment = ref({ amount: 0, mode: '', remarks: '' })

const formatNum = (n) => Number(n || 0).toLocaleString('en-IN')
const formatDate = (d) => dayjs(d).format('DD MMM YYYY')

const getPaymentIcon = (mode) => ({
  'Cash': '💵',
  'Card': '💳',
  'Online Transfer': '📱',
  'Cheque': '📝',
  'Insurance': '🛡️',
}[mode] || '💰')

const recordPayment = async () => {
  submitting.value = true
  try {
    const res = await billingStore.addPayment({
      billing: bill.value.name,
      ...payment.value,
    })
    if (res?.success) {
      showPayment.value = false
      payment.value = { amount: 0, mode: '', remarks: '' }
      await billingStore.fetchDetails(route.params.id)
    }
  } finally { submitting.value = false }
}

const printBill = () => {
  const billId = route.params.id
  const printUrl = `http://hospital.local:8001/printview?doctype=Billing&name=${billId}&format=Hospital%20Bill%20A2B&no_letterhead=1&trigger_print=1`
  window.open(printUrl, '_blank', 'width=1000,height=800')
}

const downloadPDF = () => {
  const billId = route.params.id
  const pdfUrl = `http://hospital.local:8001/api/method/frappe.utils.print_format.download_pdf?doctype=Billing&name=${billId}&format=Hospital%20Bill%20A2B&no_letterhead=1`
  window.open(pdfUrl, '_blank')
}

onMounted(() => {
  billingStore.fetchDetails(route.params.id)
  payment.value.amount = 0
})
</script>
