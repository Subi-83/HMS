<template>
  <div v-if="dept" class="space-y-6 fade-in">
    <!-- Header -->
    <div class="flex justify-between items-center">
      <div class="flex items-center space-x-4">
        <button @click="$router.push('/departments')" class="p-2 hover:bg-gray-100 dark:hover:bg-slate-800 rounded-lg text-slate-700 dark:text-slate-200">←</button>
        <div class="flex items-center space-x-4">
          <div :class="['w-16 h-16 rounded-2xl flex items-center justify-center text-4xl shadow-lg', getDeptColor(dept.department_name).bg]">
            {{ getDeptIcon(dept.department_name) }}
          </div>
          <div>
            <h2 class="text-2xl font-bold text-gray-900 dark:text-slate-100">{{ dept.department_name }}</h2>
            <p class="text-sm text-gray-500 dark:text-slate-400">{{ dept.doctor_count }} doctors • {{ dept.total_appointments }} appointments</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Stats -->
    <div class="grid grid-cols-4 gap-4">
      <div class="card p-5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-3xl font-bold text-blue-600 dark:text-blue-400">{{ dept.doctor_count }}</p>
            <p class="text-xs text-gray-500 dark:text-slate-400 mt-1">Doctors</p>
          </div>
          <div class="w-12 h-12 bg-blue-50 dark:bg-blue-950/40 rounded-xl flex items-center justify-center text-2xl">👨‍⚕️</div>
        </div>
      </div>
      <div class="card p-5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-3xl font-bold text-purple-600 dark:text-purple-400">{{ dept.total_appointments }}</p>
            <p class="text-xs text-gray-500 dark:text-slate-400 mt-1">Total Appointments</p>
          </div>
          <div class="w-12 h-12 bg-purple-50 dark:bg-purple-950/40 rounded-xl flex items-center justify-center text-2xl">📅</div>
        </div>
      </div>
      <div class="card p-5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-3xl font-bold text-orange-600 dark:text-orange-400">{{ dept.today_appointments }}</p>
            <p class="text-xs text-gray-500 dark:text-slate-400 mt-1">Today</p>
          </div>
          <div class="w-12 h-12 bg-orange-50 dark:bg-orange-950/40 rounded-xl flex items-center justify-center text-2xl">⏰</div>
        </div>
      </div>
      <div class="card p-5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-3xl font-bold text-green-600 dark:text-green-400">₹{{ formatNum(dept.total_revenue) }}</p>
            <p class="text-xs text-gray-500 dark:text-slate-400 mt-1">Revenue</p>
          </div>
          <div class="w-12 h-12 bg-green-50 dark:bg-green-950/40 rounded-xl flex items-center justify-center text-2xl">💰</div>
        </div>
      </div>
    </div>

    <!-- Doctors List -->
    <div class="card overflow-hidden bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700">
      <div class="p-6 border-b border-gray-100 dark:border-slate-800">
        <h3 class="font-bold text-gray-800 dark:text-slate-100">👨‍⚕️ Select a Doctor to Book Appointment</h3>
        <p class="text-sm text-gray-500 dark:text-slate-400 mt-1">Choose from our specialists</p>
      </div>

      <div v-if="!dept.doctors || dept.doctors.length === 0" class="p-12 text-center text-gray-400 dark:text-slate-500">
        <div class="text-5xl mb-3">👨‍⚕️</div>
        <p class="font-medium">No doctors assigned yet</p>
      </div>

      <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5 p-6">
        <div v-for="doc in dept.doctors" :key="doc.name"
          class="border border-gray-200 dark:border-slate-700 rounded-2xl p-5 hover:shadow-xl hover:border-blue-300 dark:hover:border-blue-700 transition-all bg-gradient-to-br from-white to-gray-50 dark:from-slate-800/60 dark:to-slate-900">
          <!-- Doctor Avatar & Info -->
          <div class="flex items-center space-x-3 mb-4">
            <div class="w-14 h-14 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-full flex items-center justify-center text-white text-lg font-bold shadow-md">
              {{ getInitials(doc.doctor_name) }}
            </div>
            <div class="flex-1">
              <h4 class="font-bold text-gray-800 dark:text-slate-100">{{ doc.doctor_name }}</h4>
              <p class="text-xs text-blue-600 dark:text-blue-400 font-medium">{{ doc.specialization }}</p>
            </div>
          </div>

          <!-- Quick Stats -->
          <div class="grid grid-cols-2 gap-2 text-xs mb-4">
            <div class="bg-blue-50 dark:bg-blue-950/40 rounded-lg p-2 text-center">
              <p class="text-gray-500 dark:text-slate-400">Experience</p>
              <p class="font-bold text-blue-700 dark:text-blue-300">{{ doc.experience_years || 0 }} yrs</p>
            </div>
            <div class="bg-green-50 dark:bg-green-950/40 rounded-lg p-2 text-center">
              <p class="text-gray-500 dark:text-slate-400">Fee</p>
              <p class="font-bold text-green-700 dark:text-green-300">₹{{ doc.consultation_fee }}</p>
            </div>
          </div>

          <!-- Qualification -->
          <p v-if="doc.qualification" class="text-xs text-gray-500 dark:text-slate-400 mb-3 italic">
            🎓 {{ doc.qualification }}
          </p>

          <!-- BOOK APPOINTMENT BUTTON -->
          <button @click="openBooking(doc)"
            class="w-full bg-gradient-to-r from-blue-600 to-indigo-600 text-white font-semibold py-3 rounded-xl hover:shadow-lg hover:from-blue-700 hover:to-indigo-700 transition-all flex items-center justify-center space-x-2">
            <span>📅</span>
            <span>Book Appointment</span>
          </button>
        </div>
      </div>
    </div>

    <!-- BOOKING MODAL -->
    <BookingModal
      v-if="selectedDoctor"
      :show="showBooking"
      :doctor="selectedDoctor"
      @close="closeBooking"
      @booked="onBooked"
    />
  </div>

  <div v-else class="flex justify-center py-12">
    <div class="w-10 h-10 border-4 border-primary-500 border-t-transparent rounded-full animate-spin"></div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useDepartmentStore } from '@/stores'
import BookingModal from '@/components/booking/BookingModal.vue'

const route = useRoute()
const departmentStore = useDepartmentStore()
const dept = computed(() => departmentStore.current)

const showBooking = ref(false)
const selectedDoctor = ref(null)

// Department tile background — added dark variants
const deptStyles = {
  'Cardiology':       { icon: '❤️',  bg: 'bg-red-50 dark:bg-red-950/40' },
  'Pediatrics':       { icon: '👶',  bg: 'bg-pink-50 dark:bg-pink-950/40' },
  'Orthopedics':      { icon: '🦴',  bg: 'bg-blue-50 dark:bg-blue-950/40' },
  'Gynecology':       { icon: '👩‍⚕️', bg: 'bg-purple-50 dark:bg-purple-950/40' },
  'General Medicine': { icon: '🩺',  bg: 'bg-green-50 dark:bg-green-950/40' },
  'Dermatology':      { icon: '✋',  bg: 'bg-orange-50 dark:bg-orange-950/40' },
  'Neurology':        { icon: '🧠',  bg: 'bg-indigo-50 dark:bg-indigo-950/40' },
  'ENT':              { icon: '👂',  bg: 'bg-yellow-50 dark:bg-yellow-950/40' },
  'Radiology':        { icon: '📷',  bg: 'bg-gray-50 dark:bg-slate-800/60' },
  'Oncology':         { icon: '🎗️', bg: 'bg-violet-50 dark:bg-violet-950/40' },
  'Psychiatry':       { icon: '💭',  bg: 'bg-teal-50 dark:bg-teal-950/40' },
  'Urology':          { icon: '💧',  bg: 'bg-cyan-50 dark:bg-cyan-950/40' },
}

const getDeptIcon = (name) => deptStyles[name]?.icon || '🏥'
const getDeptColor = (name) => deptStyles[name] || { icon: '🏥', bg: 'bg-gray-50 dark:bg-slate-800/60' }
const formatNum = (n) => Number(n || 0).toLocaleString('en-IN')
const getInitials = (name) => {
  const parts = name.replace('Dr. ', '').split(' ')
  return parts.length > 1 ? parts[0][0] + parts[parts.length - 1][0] : parts[0][0]
}

const openBooking = (doctor) => {
  selectedDoctor.value = doctor
  showBooking.value = true
}

const closeBooking = () => {
  showBooking.value = false
  selectedDoctor.value = null
}

const onBooked = async () => {
  await departmentStore.fetchDetails(route.params.id)
  closeBooking()
}

onMounted(() => departmentStore.fetchDetails(route.params.id))
</script>
