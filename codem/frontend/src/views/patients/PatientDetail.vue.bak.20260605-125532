<template>
  <div v-if="patient" class="space-y-6 fade-in">
    <!-- Header -->
    <div class="flex justify-between items-center">
      <div class="flex items-center space-x-4">
        <button @click="$router.back()" class="p-2 hover:bg-gray-100 dark:hover:bg-slate-800 rounded-lg text-slate-700 dark:text-slate-200">←</button>
        <div>
          <h2 class="text-2xl font-bold text-gray-900 dark:text-slate-100">{{ patient.patient_name }}</h2>
          <p class="text-sm text-gray-500 dark:text-slate-400">Patient ID: {{ patient.name }}</p>
        </div>
      </div>
    </div>

    <!-- Personal Info + Medical Summary -->
    <div class="grid grid-cols-3 gap-5">
      <!-- Personal Info Card -->
      <div class="card p-6 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700">
        <h3 class="font-bold text-gray-800 dark:text-slate-100 mb-4 flex items-center">
          <span class="mr-2">👤</span> Personal Info
        </h3>
        <div class="space-y-3 text-sm">
          <div class="flex justify-between items-center pb-2 border-b border-gray-100 dark:border-slate-800">
            <span class="text-gray-500 dark:text-slate-400">Age</span>
            <span class="font-semibold text-gray-800 dark:text-slate-100">{{ patient.age }} years</span>
          </div>
          <div class="flex justify-between items-center pb-2 border-b border-gray-100 dark:border-slate-800">
            <span class="text-gray-500 dark:text-slate-400">Gender</span>
            <span class="font-semibold text-gray-800 dark:text-slate-100">{{ patient.gender }}</span>
          </div>
          <div class="flex justify-between items-center pb-2 border-b border-gray-100 dark:border-slate-800">
            <span class="text-gray-500 dark:text-slate-400">Blood Group</span>
            <span class="font-bold text-red-600 dark:text-red-400">{{ patient.blood_group || '—' }}</span>
          </div>
          <div class="flex justify-between items-center pb-2 border-b border-gray-100 dark:border-slate-800">
            <span class="text-gray-500 dark:text-slate-400">Phone</span>
            <a :href="`tel:${patient.phone}`" class="font-medium text-blue-600 dark:text-blue-400 hover:underline">{{ patient.phone }}</a>
          </div>
          <div class="flex justify-between items-center pb-2 border-b border-gray-100 dark:border-slate-800">
            <span class="text-gray-500 dark:text-slate-400">Email</span>
            <a :href="`mailto:${patient.email}`" class="font-medium text-blue-600 dark:text-blue-400 hover:underline text-xs">{{ patient.email || '—' }}</a>
          </div>
          <div class="pt-1">
            <p class="text-gray-500 dark:text-slate-400 text-xs mb-1">Address</p>
            <p class="text-sm text-gray-700 dark:text-slate-200">{{ patient.address || '—' }}</p>
          </div>
          <div class="pt-2 border-t border-gray-100 dark:border-slate-800">
            <p class="text-gray-500 dark:text-slate-400 text-xs mb-1">Emergency Contact</p>
            <p class="text-sm font-medium text-gray-800 dark:text-slate-100">{{ patient.emergency_contact || '—' }}</p>
            <p class="text-xs text-gray-500 dark:text-slate-400 mt-1">{{ patient.emergency_phone || '—' }}</p>
          </div>
        </div>
      </div>

      <!-- Medical Summary - CLICKABLE TABS -->
      <div class="card p-6 col-span-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700">
        <h3 class="font-bold text-gray-800 dark:text-slate-100 mb-4 flex items-center">
          <span class="mr-2">🏥</span> Medical Summary
        </h3>
        <p class="text-xs text-gray-500 dark:text-slate-400 mb-4">Click any card to view details</p>
        <div class="grid grid-cols-4 gap-3">
          <!-- Appointments -->
          <button @click="activeTab = 'appointments'"
            :class="['p-4 rounded-xl transition-all text-center group',
              activeTab === 'appointments'
                ? 'bg-blue-500 text-white shadow-lg shadow-blue-200 dark:shadow-blue-900/40 scale-105'
                : 'bg-blue-50 dark:bg-blue-950/40 hover:bg-blue-100 dark:hover:bg-blue-900/50']">
            <p :class="['text-3xl font-bold', activeTab === 'appointments' ? 'text-white' : 'text-blue-700 dark:text-blue-300']">
              {{ history?.summary.total_appointments || 0 }}
            </p>
            <p :class="['text-xs font-medium mt-1', activeTab === 'appointments' ? 'text-blue-100' : 'text-blue-600 dark:text-blue-400']">
              📅 Appointments
            </p>
          </button>

          <!-- Encounters -->
          <button @click="activeTab = 'encounters'"
            :class="['p-4 rounded-xl transition-all text-center group',
              activeTab === 'encounters'
                ? 'bg-green-500 text-white shadow-lg shadow-green-200 dark:shadow-green-900/40 scale-105'
                : 'bg-green-50 dark:bg-green-950/40 hover:bg-green-100 dark:hover:bg-green-900/50']">
            <p :class="['text-3xl font-bold', activeTab === 'encounters' ? 'text-white' : 'text-green-700 dark:text-green-300']">
              {{ history?.summary.total_encounters || 0 }}
            </p>
            <p :class="['text-xs font-medium mt-1', activeTab === 'encounters' ? 'text-green-100' : 'text-green-600 dark:text-green-400']">
              🏥 Encounters
            </p>
          </button>

          <!-- Prescriptions -->
          <button @click="activeTab = 'prescriptions'"
            :class="['p-4 rounded-xl transition-all text-center group',
              activeTab === 'prescriptions'
                ? 'bg-purple-500 text-white shadow-lg shadow-purple-200 dark:shadow-purple-900/40 scale-105'
                : 'bg-purple-50 dark:bg-purple-950/40 hover:bg-purple-100 dark:hover:bg-purple-900/50']">
            <p :class="['text-3xl font-bold', activeTab === 'prescriptions' ? 'text-white' : 'text-purple-700 dark:text-purple-300']">
              {{ history?.summary.total_prescriptions || 0 }}
            </p>
            <p :class="['text-xs font-medium mt-1', activeTab === 'prescriptions' ? 'text-purple-100' : 'text-purple-600 dark:text-purple-400']">
              📋 Prescriptions
            </p>
          </button>

          <!-- Lab Tests -->
          <button @click="activeTab = 'labtests'"
            :class="['p-4 rounded-xl transition-all text-center group',
              activeTab === 'labtests'
                ? 'bg-orange-500 text-white shadow-lg shadow-orange-200 dark:shadow-orange-900/40 scale-105'
                : 'bg-orange-50 dark:bg-orange-950/40 hover:bg-orange-100 dark:hover:bg-orange-900/50']">
            <p :class="['text-3xl font-bold', activeTab === 'labtests' ? 'text-white' : 'text-orange-700 dark:text-orange-300']">
              {{ history?.summary.total_lab_tests || 0 }}
            </p>
            <p :class="['text-xs font-medium mt-1', activeTab === 'labtests' ? 'text-orange-100' : 'text-orange-600 dark:text-orange-400']">
              🧪 Lab Tests
            </p>
          </button>
        </div>

        <!-- Spending Summary -->
        <div class="grid grid-cols-2 gap-3 mt-4 pt-4 border-t border-gray-100 dark:border-slate-800">
          <div class="bg-gradient-to-br from-green-50 to-emerald-50 dark:from-green-950/40 dark:to-emerald-950/30 p-3 rounded-lg border border-transparent dark:border-emerald-900/40">
            <p class="text-xs text-green-700 dark:text-green-300">💰 Total Spent</p>
            <p class="text-xl font-bold text-green-700 dark:text-green-300 mt-1">₹{{ formatNum(history?.summary.total_spent || 0) }}</p>
          </div>
          <div class="bg-gradient-to-br from-orange-50 to-red-50 dark:from-orange-950/40 dark:to-red-950/30 p-3 rounded-lg border border-transparent dark:border-orange-900/40">
            <p class="text-xs text-orange-700 dark:text-orange-300">⏳ Pending</p>
            <p class="text-xl font-bold text-orange-700 dark:text-orange-300 mt-1">₹{{ formatNum(history?.summary.total_pending || 0) }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Dynamic Tab Content -->
    <div v-if="history" class="card overflow-hidden bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700">
      <!-- Tab Header -->
      <div class="px-6 py-4 border-b border-gray-100 dark:border-slate-800 flex justify-between items-center"
        :class="getTabHeaderClass()">
        <div class="flex items-center space-x-3">
          <span class="text-2xl">{{ getTabIcon() }}</span>
          <div>
            <h3 class="font-bold" :class="getTabTextClass()">{{ getTabTitle() }}</h3>
            <p class="text-xs opacity-75" :class="getTabTextClass()">{{ getTabSubtitle() }}</p>
          </div>
        </div>
      </div>

      <!-- APPOINTMENTS TAB -->
      <div v-if="activeTab === 'appointments'" class="p-6">
        <div v-if="!history.appointments.length" class="text-center py-12 text-gray-400 dark:text-slate-500">
          <div class="text-5xl mb-3">📅</div>
          <p class="font-medium">No appointments yet</p>
          <p class="text-sm mt-2">Schedule a new appointment for this patient</p>
        </div>
        <div v-else class="space-y-3">
          <div v-for="apt in history.appointments" :key="apt.name"
            class="border border-gray-200 dark:border-slate-700 rounded-xl p-4 hover:shadow-md hover:border-blue-300 dark:hover:border-blue-700 transition-all">
            <div class="flex justify-between items-start">
              <div class="flex items-start space-x-4">
                <div class="w-12 h-12 bg-blue-100 dark:bg-blue-950/50 rounded-xl flex items-center justify-center text-2xl">📅</div>
                <div>
                  <h4 class="font-semibold text-gray-800 dark:text-slate-100">{{ apt.doctor_name }}</h4>
                  <p class="text-sm text-gray-500 dark:text-slate-400 mt-1">
                    <span class="font-medium">{{ formatDate(apt.appointment_date) }}</span>
                    <span class="mx-2">•</span>
                    <span>{{ apt.appointment_time || 'No time set' }}</span>
                  </p>
                  <p v-if="apt.reason" class="text-sm text-gray-600 dark:text-slate-300 mt-2">{{ apt.reason }}</p>
                </div>
              </div>
              <div class="flex flex-col items-end space-y-2">
                <StatusBadge :status="apt.status" />
                <span class="text-xs text-gray-400 dark:text-slate-500">{{ apt.name }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- ENCOUNTERS TAB -->
      <div v-if="activeTab === 'encounters'" class="p-6">
        <div v-if="!history.encounters.length" class="text-center py-12 text-gray-400 dark:text-slate-500">
          <div class="text-5xl mb-3">🏥</div>
          <p class="font-medium">No encounters yet</p>
          <p class="text-sm mt-2">Create an encounter to record consultation details</p>
        </div>
        <div v-else class="space-y-3">
          <div v-for="enc in history.encounters" :key="enc.name"
            class="border border-gray-200 dark:border-slate-700 rounded-xl p-4 hover:shadow-md hover:border-green-300 dark:hover:border-green-700 transition-all">
            <div class="flex justify-between items-start">
              <div class="flex items-start space-x-4 flex-1">
                <div class="w-12 h-12 bg-green-100 dark:bg-green-950/50 rounded-xl flex items-center justify-center text-2xl">🏥</div>
                <div class="flex-1">
                  <h4 class="font-semibold text-gray-800 dark:text-slate-100">{{ enc.doctor_name }}</h4>
                  <p class="text-sm text-gray-500 dark:text-slate-400 mt-1">
                    <span class="font-medium">{{ formatDate(enc.encounter_date) }}</span>
                    <span class="mx-2">•</span>
                    <span class="text-xs">{{ enc.name }}</span>
                  </p>
                  <div v-if="enc.chief_complaint" class="mt-3 p-3 bg-yellow-50 dark:bg-yellow-950/30 rounded-lg border border-yellow-200 dark:border-yellow-900/50">
                    <p class="text-xs font-semibold text-yellow-700 dark:text-yellow-300 mb-1">⚠️ Chief Complaint</p>
                    <p class="text-sm text-gray-800 dark:text-slate-100">{{ enc.chief_complaint }}</p>
                  </div>
                  <div v-if="enc.diagnosis" class="mt-2 p-3 bg-blue-50 dark:bg-blue-950/30 rounded-lg border border-blue-200 dark:border-blue-900/50">
                    <p class="text-xs font-semibold text-blue-700 dark:text-blue-300 mb-1">🔍 Diagnosis</p>
                    <p class="text-sm text-gray-800 dark:text-slate-100">{{ enc.diagnosis }}</p>
                  </div>
                  <div class="flex gap-2 mt-3">
                    <span v-if="enc.prescription" class="px-2 py-1 bg-purple-100 dark:bg-purple-950/50 text-purple-700 dark:text-purple-300 rounded text-xs font-medium">
                      📋 Has Prescription
                    </span>
                    <span v-if="enc.billing" class="px-2 py-1 bg-green-100 dark:bg-green-950/50 text-green-700 dark:text-green-300 rounded text-xs font-medium">
                      💰 Billed
                    </span>
                  </div>
                </div>
              </div>
              <StatusBadge :status="enc.status" />
            </div>
          </div>
        </div>
      </div>

      <!-- PRESCRIPTIONS TAB -->
      <div v-if="activeTab === 'prescriptions'" class="p-6">
        <div v-if="!history.prescriptions.length" class="text-center py-12 text-gray-400 dark:text-slate-500">
          <div class="text-5xl mb-3">📋</div>
          <p class="font-medium">No prescriptions yet</p>
          <p class="text-sm mt-2">Create a prescription with medicines</p>
        </div>
        <div v-else class="space-y-3">
          <div v-for="pres in history.prescriptions" :key="pres.name"
            class="border border-gray-200 dark:border-slate-700 rounded-xl p-4 hover:shadow-md hover:border-purple-300 dark:hover:border-purple-700 transition-all">
            <div class="flex justify-between items-start">
              <div class="flex items-start space-x-4">
                <div class="w-12 h-12 bg-purple-100 dark:bg-purple-950/50 rounded-xl flex items-center justify-center text-2xl">📋</div>
                <div>
                  <h4 class="font-semibold text-gray-800 dark:text-slate-100">{{ pres.doctor_name }}</h4>
                  <p class="text-sm text-gray-500 dark:text-slate-400 mt-1">
                    <span class="font-medium">{{ formatDate(pres.prescription_date) }}</span>
                    <span class="mx-2">•</span>
                    <span class="text-xs">{{ pres.name }}</span>
                  </p>
                </div>
              </div>
              <div class="text-right">
                <p class="text-2xl font-bold text-purple-600 dark:text-purple-400">₹{{ pres.total_amount || 0 }}</p>
                <StatusBadge :status="pres.status" />
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- LAB TESTS TAB -->
      <div v-if="activeTab === 'labtests'" class="p-6">
        <div v-if="!history.lab_tests.length" class="text-center py-12 text-gray-400 dark:text-slate-500">
          <div class="text-5xl mb-3">🧪</div>
          <p class="font-medium">No lab tests yet</p>
          <p class="text-sm mt-2">Order a lab test for this patient</p>
        </div>
        <div v-else class="space-y-3">
          <div v-for="test in history.lab_tests" :key="test.name"
            class="border border-gray-200 dark:border-slate-700 rounded-xl p-4 hover:shadow-md hover:border-orange-300 dark:hover:border-orange-700 transition-all">
            <div class="flex justify-between items-start">
              <div class="flex items-start space-x-4 flex-1">
                <div class="w-12 h-12 bg-orange-100 dark:bg-orange-950/50 rounded-xl flex items-center justify-center text-2xl">🧪</div>
                <div class="flex-1">
                  <h4 class="font-semibold text-gray-800 dark:text-slate-100">{{ test.test_name }}</h4>
                  <p class="text-sm text-gray-500 dark:text-slate-400 mt-1">
                    <span class="font-medium">{{ formatDate(test.test_date) }}</span>
                    <span class="mx-2">•</span>
                    <span class="text-xs">{{ test.name }}</span>
                  </p>
                  <div v-if="test.result" class="mt-2 p-2 bg-green-50 dark:bg-green-950/30 rounded-lg border border-green-200 dark:border-green-900/50">
                    <p class="text-xs font-semibold text-green-700 dark:text-green-300 mb-1">✅ Result</p>
                    <p class="text-sm text-gray-800 dark:text-slate-100">{{ test.result }}</p>
                  </div>
                </div>
              </div>
              <div class="text-right space-y-2">
                <p class="text-lg font-bold text-orange-600 dark:text-orange-400">₹{{ test.charges }}</p>
                <StatusBadge :status="test.status" />
                <div><StatusBadge :status="test.payment_status" /></div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Billings Section -->
    <div v-if="history" class="card overflow-hidden bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700">
      <div class="px-6 py-4 border-b border-gray-100 dark:border-slate-800 flex justify-between items-center bg-gradient-to-r from-green-50 to-emerald-50 dark:from-green-950/30 dark:to-emerald-950/20">
        <div class="flex items-center space-x-3">
          <span class="text-2xl">💰</span>
          <div>
            <h3 class="font-bold text-green-800 dark:text-green-300">Billing History</h3>
            <p class="text-xs text-green-700 dark:text-green-400">All bills and payments</p>
          </div>
        </div>
        <span class="text-sm text-green-700 dark:text-green-400 font-medium">{{ history.billings.length }} bills</span>
      </div>

      <div v-if="!history.billings.length" class="text-center py-12 text-gray-400 dark:text-slate-500">
        <div class="text-5xl mb-3">💰</div>
        <p class="font-medium">No bills yet</p>
      </div>

      <div v-else class="divide-y divide-gray-100 dark:divide-slate-800">
        <div v-for="bill in history.billings" :key="bill.name" class="p-4 hover:bg-gray-50 dark:hover:bg-slate-800/60 transition-colors">
          <div class="flex justify-between items-center">
            <div class="flex items-center space-x-4">
              <div class="w-12 h-12 bg-green-100 dark:bg-green-950/50 rounded-xl flex items-center justify-center text-2xl">💰</div>
              <div>
                <p class="font-semibold text-gray-800 dark:text-slate-100">{{ bill.name }}</p>
                <p class="text-sm text-gray-500 dark:text-slate-400">{{ formatDate(bill.billing_date) }}</p>
              </div>
            </div>
            <div class="flex items-center space-x-6">
              <div class="text-right">
                <p class="text-xs text-gray-500 dark:text-slate-400">Total</p>
                <p class="font-bold text-gray-800 dark:text-slate-100">₹{{ bill.total_amount }}</p>
              </div>
              <div class="text-right">
                <p class="text-xs text-gray-500 dark:text-slate-400">Paid</p>
                <p class="font-bold text-green-600 dark:text-green-400">₹{{ bill.amount_paid }}</p>
              </div>
              <div class="text-right">
                <p class="text-xs text-gray-500 dark:text-slate-400">Pending</p>
                <p class="font-bold text-orange-600 dark:text-orange-400">₹{{ bill.pending_amount }}</p>
              </div>
              <StatusBadge :status="bill.payment_status" />
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <div v-else class="flex justify-center py-12">
    <div class="w-10 h-10 border-4 border-primary-500 border-t-transparent rounded-full animate-spin"></div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { usePatientStore } from '@/stores'
import StatusBadge from '@/components/common/StatusBadge.vue'
import dayjs from 'dayjs'

const route = useRoute()
const router = useRouter()
const patientStore = usePatientStore()

const activeTab = ref('appointments')
const showNewAppointment = ref(false)

const patient = computed(() => patientStore.current)
const history = computed(() => patientStore.history)

const formatDate = (d) => dayjs(d).format('DD MMM YYYY')
const formatNum = (n) => Number(n || 0).toLocaleString('en-IN')

// Tab styling — gradients now include dark variants
const getTabHeaderClass = () => {
  return {
    appointments: 'bg-gradient-to-r from-blue-50 to-cyan-50 dark:from-blue-950/30 dark:to-cyan-950/20',
    encounters:   'bg-gradient-to-r from-green-50 to-emerald-50 dark:from-green-950/30 dark:to-emerald-950/20',
    prescriptions:'bg-gradient-to-r from-purple-50 to-pink-50 dark:from-purple-950/30 dark:to-pink-950/20',
    labtests:     'bg-gradient-to-r from-orange-50 to-red-50 dark:from-orange-950/30 dark:to-red-950/20',
  }[activeTab.value]
}

const getTabTextClass = () => {
  return {
    appointments: 'text-blue-800 dark:text-blue-300',
    encounters:   'text-green-800 dark:text-green-300',
    prescriptions:'text-purple-800 dark:text-purple-300',
    labtests:     'text-orange-800 dark:text-orange-300',
  }[activeTab.value]
}

const getTabIcon = () => {
  return {
    appointments: '📅',
    encounters: '🏥',
    prescriptions: '📋',
    labtests: '🧪',
  }[activeTab.value]
}

const getTabTitle = () => {
  return {
    appointments: `Appointments for ${patient.value?.patient_name}`,
    encounters: `Encounters for ${patient.value?.patient_name}`,
    prescriptions: `Prescriptions for ${patient.value?.patient_name}`,
    labtests: `Lab Tests for ${patient.value?.patient_name}`,
  }[activeTab.value]
}

const getTabSubtitle = () => {
  const counts = {
    appointments: history.value?.summary.total_appointments || 0,
    encounters: history.value?.summary.total_encounters || 0,
    prescriptions: history.value?.summary.total_prescriptions || 0,
    labtests: history.value?.summary.total_lab_tests || 0,
  }
  return `${counts[activeTab.value]} records found`
}

const getTabButtonClass = () => {
  const base = 'px-4 py-1.5 text-sm font-semibold text-white rounded-lg transition-all shadow-md'
  return {
    appointments: `${base} bg-blue-500 hover:bg-blue-600`,
    encounters: `${base} bg-green-500 hover:bg-green-600`,
    prescriptions: `${base} bg-purple-500 hover:bg-purple-600`,
    labtests: `${base} bg-orange-500 hover:bg-orange-600`,
  }[activeTab.value]
}

const goToCreate = () => {
  const patientId = route.params.id
  const routes = {
    appointments: `/appointments?patient=${patientId}`,
    encounters: `/encounters?patient=${patientId}`,
    prescriptions: `/prescriptions?patient=${patientId}`,
    labtests: `/lab-tests?patient=${patientId}`,
  }
  router.push(routes[activeTab.value])
}

onMounted(async () => {
  await patientStore.fetchDetails(route.params.id)
  await patientStore.fetchHistory(route.params.id)
})
</script>
