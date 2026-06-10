<template>
  <Teleport to="body">
    <transition name="modal">
      <div v-if="show" class="fixed inset-0 z-50 overflow-y-auto" @click.self="$emit('close')">
        <div class="fixed inset-0 bg-slate-900/70 backdrop-blur-sm" />
        <div class="flex min-h-full items-center justify-center p-4">
          <div class="relative bg-white rounded-2xl shadow-2xl w-full max-w-4xl my-6 overflow-hidden">

            <!-- ============ HEADER ============ -->
            <div class="bg-gradient-to-br from-slate-900 via-blue-900 to-indigo-900 px-6 py-5 text-white">
              <div class="flex justify-between items-start">
                <div class="flex items-center space-x-4">
                  <div class="w-12 h-12 bg-white/10 backdrop-blur rounded-xl flex items-center justify-center text-base font-bold border border-white/20">
                    {{ getInitials(doctor.doctor_name) }}
                  </div>
                  <div>
                    <h2 class="text-lg font-bold tracking-tight">{{ doctor.doctor_name }}</h2>
                    <div class="flex items-center space-x-3 mt-1">
                      <span class="text-xs text-blue-200">{{ doctor.specialization }}</span>
                      <span class="text-blue-400">•</span>
                      <span class="text-xs text-blue-200">{{ doctor.experience_years || 0 }} yrs exp</span>
                      <span class="text-blue-400">•</span>
                      <span class="text-xs font-semibold text-green-300">₹{{ doctor.consultation_fee }}</span>
                    </div>
                  </div>
                </div>
                <button @click="$emit('close')" 
                  class="w-8 h-8 rounded-lg hover:bg-white/10 flex items-center justify-center text-sm">
                  ✕
                </button>
              </div>

              <!-- Progress Bar -->
              <div class="flex items-center mt-5">
                <div v-for="(s, idx) in steps" :key="s" class="flex items-center flex-1 last:flex-none">
                  <div class="flex flex-col items-center">
                    <div :class="['w-7 h-7 rounded-full flex items-center justify-center text-[11px] font-bold transition-all',
                      step > idx ? 'bg-emerald-400 text-white shadow-lg' :
                      step === idx + 1 ? 'bg-white text-blue-900 shadow-lg' :
                      'bg-white/10 text-white/60 border border-white/20']">
                      {{ step > idx ? '✓' : idx + 1 }}
                    </div>
                    <span class="text-[10px] mt-1 font-medium" :class="step === idx + 1 ? 'text-white' : 'text-blue-200/70'">{{ s }}</span>
                  </div>
                  <div v-if="idx < steps.length - 1" 
                    :class="['flex-1 h-0.5 mx-2 mb-4 rounded transition-all', step > idx + 1 ? 'bg-emerald-400' : 'bg-white/15']" />
                </div>
              </div>
            </div>

            <!-- ============ STEP 1: CUSTOM CALENDAR GRID ============ -->
            <div v-if="step === 1" class="p-6">
              <div class="flex justify-between items-start mb-4">
                <div>
                  <h3 class="font-bold text-slate-800 dark:text-slate-100 text-base">Choose a Date</h3>
                  <p class="text-xs text-slate-500 dark:text-slate-400 mt-0.5">Pick an available date</p>
                </div>
                <div class="flex items-center space-x-3 text-[11px] bg-slate-50 dark:bg-slate-800/60 px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700">
                  <div class="flex items-center"><span class="w-2.5 h-2.5 bg-emerald-500 rounded-full mr-1.5"></span><span class="text-slate-600 dark:text-slate-300">Free</span></div>
                  <div class="flex items-center"><span class="w-2.5 h-2.5 bg-amber-500 rounded-full mr-1.5"></span><span class="text-slate-600 dark:text-slate-300">Half</span></div>
                  <div class="flex items-center"><span class="w-2.5 h-2.5 bg-red-500 rounded-full mr-1.5"></span><span class="text-slate-600 dark:text-slate-300">Full</span></div>
                </div>
              </div>

              <!-- Calendar Header with Navigation -->
              <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl overflow-hidden">
                <div class="bg-gradient-to-r from-slate-50 to-blue-50 dark:from-slate-800 dark:to-slate-900 px-4 py-3 flex justify-between items-center border-b border-slate-200 dark:border-slate-700">
                  <button @click="changeMonth(-1)" 
                    class="w-8 h-8 rounded-lg hover:bg-white dark:hover:bg-slate-700 flex items-center justify-center text-slate-600 dark:text-slate-300 transition-colors">
                    ←
                  </button>
                  <div class="text-center">
                    <h4 class="font-bold text-slate-800 dark:text-slate-100 text-base">{{ currentMonthName }}</h4>
                    <button @click="goToToday" class="text-[10px] text-blue-600 hover:underline mt-0.5">Today</button>
                  </div>
                  <button @click="changeMonth(1)" 
                    class="w-8 h-8 rounded-lg hover:bg-white dark:hover:bg-slate-700 flex items-center justify-center text-slate-600 dark:text-slate-300 transition-colors">
                    →
                  </button>
                </div>

                <!-- Week Day Headers -->
                <div class="grid grid-cols-7 bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-700">
                  <div v-for="d in weekDays" :key="d" class="text-center py-2 text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">
                    {{ d }}
                  </div>
                </div>

                <!-- Calendar Loading -->
                <div v-if="loadingCalendar" class="flex flex-col items-center justify-center py-16">
                  <div class="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin mb-2"></div>
                  <p class="text-xs text-slate-500 dark:text-slate-400">Loading availability...</p>
                </div>

                <!-- Calendar Grid -->
                <div v-else class="grid grid-cols-7">
                  <!-- Empty cells at start -->
                  <div v-for="b in startBlanks" :key="`blank-${b}`" 
                    class="aspect-square border-r border-b border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/40"></div>

                  <!-- Day cells -->
                  <button v-for="day in calendarDays" :key="day.date"
                    @click="selectDate(day)"
                    :disabled="day.is_past || day.status === 'full' || day.available === 0"
                    :class="['aspect-square border-r border-b border-slate-100 dark:border-slate-800 p-2 flex flex-col items-center justify-center transition-all relative group',
                      getDayClass(day),
                      selectedDate === day.date ? 'ring-2 ring-blue-600 ring-inset z-10' : '',
                    ]">
                    <!-- Day Number -->
                    <span :class="['text-base font-bold mb-1',
                      day.is_past ? 'text-slate-300' :
                      day.is_today ? 'bg-blue-600 text-white w-7 h-7 rounded-full flex items-center justify-center' :
                      day.status === 'full' || day.available === 0 ? 'text-red-700' :
                      day.status === 'half' ? 'text-amber-800' : 'text-emerald-800'
                    ]">
                      {{ getDayNum(day.date) }}
                    </span>

                    <!-- Slot Count Badge -->
                    <div v-if="!day.is_past" :class="['text-[9px] font-bold px-1.5 py-0.5 rounded-full',
                      day.booked >= day.total ? 'bg-red-200 text-red-800' :
                      (day.booked / day.total) >= 0.5 ? 'bg-amber-200 text-amber-800' : 'bg-emerald-200 text-emerald-800'
                    ]">
                      {{ day.available }}/{{ day.total }}
                    </div>

                    <!-- Full Badge -->
                    <div v-if="!day.is_past && day.booked >= day.total" 
                      class="absolute top-0.5 left-0.5 text-[8px] font-bold text-white bg-red-600 px-1.5 py-0.5 rounded shadow">
                      FULL
                    </div>

                    <!-- Booked Count Indicator (small dot showing how many booked) -->
                    <div v-if="!day.is_past && day.booked > 0 && day.booked < day.total" 
                      class="absolute top-0.5 left-0.5 text-[8px] font-bold text-white bg-amber-600 px-1 py-0.5 rounded">
                      {{ day.booked }}
                    </div>

                    <!-- Today Marker -->
                    <span v-if="day.is_today" class="absolute top-1 right-1 w-1.5 h-1.5 bg-blue-600 rounded-full"></span>
                  </button>
                </div>
              </div>

              <!-- Selected Date Info Card -->
              <div v-if="selectedDate" class="mt-4 bg-gradient-to-r from-blue-50 to-indigo-50 dark:from-blue-950/40 dark:to-indigo-950/30 border border-blue-200 dark:border-blue-900/50 rounded-xl p-3 flex items-center justify-between">
                <div class="flex items-center space-x-3">
                  <div class="w-10 h-10 bg-blue-600 rounded-lg flex items-center justify-center text-white">📅</div>
                  <div>
                    <p class="text-[11px] text-blue-600 dark:text-blue-300 font-semibold uppercase tracking-wider">Selected Date</p>
                    <p class="text-sm font-bold text-slate-800 dark:text-slate-100">{{ formatDate(selectedDate) }}</p>
                  </div>
                </div>
                <div class="text-right">
                  <p class="text-[11px] text-blue-600 dark:text-blue-300 font-semibold uppercase tracking-wider">Available</p>
                  <p class="text-lg font-bold text-emerald-600 dark:text-emerald-400">{{ getSelectedDayInfo()?.available }}/{{ getSelectedDayInfo()?.total }}</p>
                </div>
              </div>

              <!-- Actions -->
              <div class="flex justify-end mt-5 space-x-2">
                <button @click="$emit('close')" 
                  class="px-5 py-2 text-xs font-semibold text-slate-700 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 rounded-lg transition-colors">
                  Cancel
                </button>
                <button @click="goNext" :disabled="!selectedDate" 
                  class="px-5 py-2 text-xs font-semibold text-white bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 rounded-lg disabled:opacity-40 disabled:cursor-not-allowed shadow-md">
                  Continue →
                </button>
              </div>
            </div>

            <!-- ============ STEP 2: TIME SLOTS (CARD-BASED) ============ -->
            <div v-if="step === 2" class="p-6">
              <div class="flex justify-between items-start mb-4">
                <div>
                  <h3 class="font-bold text-slate-800 dark:text-slate-100 text-base">Pick a Time Slot</h3>
                  <p class="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{{ formatDate(selectedDate) }}</p>
                </div>
                <div class="text-right bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-900/50 px-3 py-1.5 rounded-lg">
                  <p class="text-[10px] text-emerald-600 dark:text-emerald-300 font-semibold uppercase">Available</p>
                  <p class="text-base font-bold text-emerald-700 dark:text-emerald-300">{{ slotsData?.available_count }}/{{ slotsData?.total_slots }}</p>
                </div>
              </div>

              <div v-if="loadingSlots" class="flex justify-center py-12">
                <div class="w-6 h-6 border-2 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
              </div>

              <div v-else-if="slotsData" class="grid grid-cols-2 gap-4">
                <!-- MORNING CARD -->
                <div class="bg-gradient-to-br from-amber-50 to-orange-50 dark:from-amber-950/30 dark:to-orange-950/20 border-2 border-amber-200 dark:border-amber-900/50 rounded-2xl overflow-hidden">
                  <div class="bg-gradient-to-r from-amber-400 to-orange-400 px-4 py-3 flex items-center justify-between">
                    <div class="flex items-center text-white">
                      <span class="text-2xl mr-2">🌅</span>
                      <div>
                        <h4 class="font-bold text-sm">Morning</h4>
                        <p class="text-[10px] text-amber-50">9:00 AM - 1:00 PM</p>
                      </div>
                    </div>
                    <span class="bg-white/20 backdrop-blur text-white text-xs px-2 py-0.5 rounded-full font-semibold">
                      {{ slotsData.morning.filter(s => !s.is_booked && !s.is_expired).length }} free
                    </span>
                  </div>
                  
                  <div class="p-3 grid grid-cols-2 gap-2 max-h-64 overflow-y-auto">
                    <label v-for="slot in slotsData.morning" :key="slot.time"
                      :class="['relative flex items-center p-2.5 rounded-lg transition-all border-2',
                        slot.is_expired && !slot.is_booked
                          ? 'bg-slate-100 border-slate-300 cursor-not-allowed opacity-50'
                          : slot.is_booked 
                            ? 'bg-red-50 border-red-200 cursor-not-allowed opacity-60' 
                            : selectedSlot?.time === slot.time
                              ? 'bg-blue-600 border-blue-700 shadow-md cursor-pointer'
                              : 'bg-white border-amber-200 hover:border-amber-400 hover:shadow-md cursor-pointer'
                      ]">
                      <input type="radio" name="time_slot" :value="slot.time"
                        :checked="selectedSlot?.time === slot.time"
                        :disabled="slot.is_booked || slot.is_expired"
                        @change="selectSlot(slot)"
                        class="hidden" />
                      
                      <div :class="['w-4 h-4 rounded border-2 flex items-center justify-center mr-2 flex-shrink-0',
                        slot.is_booked ? 'border-red-300' :
                        selectedSlot?.time === slot.time ? 'bg-white border-white' : 'border-amber-400'
                      ]">
                        <span v-if="selectedSlot?.time === slot.time" class="text-blue-600 text-xs font-bold">✓</span>
                        <span v-else-if="slot.is_booked" class="text-red-400 text-xs">✕</span>
                      </div>
                      
                      <span :class="['text-xs font-bold',
                        slot.is_booked ? 'text-red-400 line-through' : 
                        selectedSlot?.time === slot.time ? 'text-white' : 'text-amber-900 dark:text-amber-200'
                      ]">
                        {{ slot.display_time }}
                      </span>
                      
                      <span v-if="slot.is_expired && !slot.is_booked" class="ml-auto text-[9px] text-slate-500 dark:text-slate-400 font-semibold">EXPIRED</span>
                      <span v-else-if="slot.is_booked" class="ml-auto text-[9px] text-red-500 font-semibold">BOOKED</span>
                    </label>
                  </div>
                </div>

                <!-- AFTERNOON CARD -->
                <div class="bg-gradient-to-br from-sky-50 to-blue-50 dark:from-sky-950/30 dark:to-blue-950/20 border-2 border-sky-200 dark:border-sky-900/50 rounded-2xl overflow-hidden">
                  <div class="bg-gradient-to-r from-sky-500 to-blue-500 px-4 py-3 flex items-center justify-between">
                    <div class="flex items-center text-white">
                      <span class="text-2xl mr-2">☀️</span>
                      <div>
                        <h4 class="font-bold text-sm">Afternoon</h4>
                        <p class="text-[10px] text-sky-50">2:00 PM - 6:00 PM</p>
                      </div>
                    </div>
                    <span class="bg-white/20 backdrop-blur text-white text-xs px-2 py-0.5 rounded-full font-semibold">
                      {{ slotsData.afternoon.filter(s => !s.is_booked && !s.is_expired).length }} free
                    </span>
                  </div>
                  
                  <div class="p-3 grid grid-cols-2 gap-2 max-h-64 overflow-y-auto">
                    <label v-for="slot in slotsData.afternoon" :key="slot.time"
                      :class="['relative flex items-center p-2.5 rounded-lg transition-all border-2',
                        slot.is_expired && !slot.is_booked
                          ? 'bg-slate-100 border-slate-300 cursor-not-allowed opacity-50'
                          : slot.is_booked 
                            ? 'bg-red-50 border-red-200 cursor-not-allowed opacity-60' 
                            : selectedSlot?.time === slot.time
                              ? 'bg-blue-600 border-blue-700 shadow-md cursor-pointer'
                              : 'bg-white border-sky-200 hover:border-sky-400 hover:shadow-md cursor-pointer'
                      ]">
                      <input type="radio" name="time_slot" :value="slot.time"
                        :checked="selectedSlot?.time === slot.time"
                        :disabled="slot.is_booked || slot.is_expired"
                        @change="selectSlot(slot)"
                        class="hidden" />
                      
                      <div :class="['w-4 h-4 rounded border-2 flex items-center justify-center mr-2 flex-shrink-0',
                        slot.is_booked ? 'border-red-300' :
                        selectedSlot?.time === slot.time ? 'bg-white border-white' : 'border-sky-400'
                      ]">
                        <span v-if="selectedSlot?.time === slot.time" class="text-blue-600 text-xs font-bold">✓</span>
                        <span v-else-if="slot.is_booked" class="text-red-400 text-xs">✕</span>
                      </div>
                      
                      <span :class="['text-xs font-bold',
                        slot.is_booked ? 'text-red-400 line-through' : 
                        selectedSlot?.time === slot.time ? 'text-white' : 'text-sky-900 dark:text-sky-200'
                      ]">
                        {{ slot.display_time }}
                      </span>
                      
                      <span v-if="slot.is_expired && !slot.is_booked" class="ml-auto text-[9px] text-slate-500 font-semibold">EXPIRED</span>
                      <span v-else-if="slot.is_booked" class="ml-auto text-[9px] text-red-500 font-semibold">BOOKED</span>
                    </label>
                  </div>
                </div>
              </div>

              <!-- Selected Slot Info -->
              <div v-if="selectedSlot" class="mt-4 bg-gradient-to-r from-blue-50 to-indigo-50 dark:from-blue-950/40 dark:to-indigo-950/30 border border-blue-200 dark:border-blue-900/50 rounded-xl p-3 flex items-center justify-between">
                <div class="flex items-center space-x-3">
                  <div class="w-10 h-10 bg-blue-600 rounded-lg flex items-center justify-center text-white">⏰</div>
                  <div>
                    <p class="text-[11px] text-blue-600 dark:text-blue-300 font-semibold uppercase tracking-wider">Selected Time</p>
                    <p class="text-sm font-bold text-slate-800 dark:text-slate-100">{{ selectedSlot.display_time }} • {{ selectedSlot.session }}</p>
                  </div>
                </div>
              </div>

              <div class="flex justify-between mt-5">
                <button @click="step = 1" 
                  class="px-5 py-2 text-xs font-semibold text-slate-700 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 rounded-lg">
                  ← Back
                </button>
                <button @click="step = 3" :disabled="!selectedSlot" 
                  class="px-5 py-2 text-xs font-semibold text-white bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 rounded-lg disabled:opacity-40 shadow-md">
                  Continue →
                </button>
              </div>
            </div>

            <!-- ============ STEP 3: PATIENT INFO ============ -->
            <div v-if="step === 3" class="p-6">
              <h3 class="font-bold text-slate-800 dark:text-slate-100 text-base mb-4">Patient Information</h3>

              <div class="bg-gradient-to-r from-blue-50 to-cyan-50 dark:from-blue-950/40 dark:to-cyan-950/30 border border-blue-200 dark:border-blue-900/50 rounded-xl p-3 mb-4">
                <p class="text-[11px] font-bold text-blue-800 dark:text-blue-300 mb-2 uppercase tracking-wider flex items-center">
                  <span class="mr-1">🔍</span> Existing Patient? Quick Lookup
                </p>
                <div class="flex space-x-2">
                  <input v-model="searchPhone" type="tel" placeholder="Enter phone number..." 
                    class="flex-1 px-3 py-2 text-xs border border-blue-200 dark:border-blue-900/50 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white dark:bg-slate-900 dark:text-slate-100" 
                    @keyup.enter="searchPatient" />
                  <button @click="searchPatient" :disabled="searching" 
                    class="px-4 py-2 text-xs font-semibold text-white bg-blue-600 hover:bg-blue-700 rounded-lg disabled:opacity-40">
                    {{ searching ? '...' : 'Find' }}
                  </button>
                </div>
                <!-- Family Members List -->
                <div v-if="foundPatients.length > 0" class="mt-3">
                  <p class="text-[11px] text-emerald-700 dark:text-emerald-300 font-bold mb-2">
                    ✅ Found {{ foundPatients.length }} patient(s) - Click to select:
                  </p>
                  <div class="space-y-1.5 max-h-56 overflow-y-auto">
                    <button v-for="patient in foundPatients" :key="patient.name"
                      type="button"
                      @click="selectPatient(patient)"
                      :class="['w-full flex items-center gap-3 p-2.5 rounded-lg border-2 transition-all text-left',
                        existingPatientId === patient.name 
                          ? 'border-blue-500 bg-blue-100 shadow-md' 
                          : 'border-slate-200 bg-white hover:border-blue-300 hover:bg-blue-50']">
                      <div :class="['w-9 h-9 rounded-md flex items-center justify-center text-white text-xs font-bold flex-shrink-0',
                        existingPatientId === patient.name 
                          ? 'bg-blue-600' 
                          : 'bg-gradient-to-br from-blue-400 to-indigo-500']">
                        {{ patient.patient_name && patient.patient_name[0] }}
                      </div>
                      <div class="flex-1 min-w-0">
                        <div class="flex items-center gap-2">
                          <p class="font-semibold text-sm text-slate-900 dark:text-slate-100 truncate">{{ patient.patient_name }}</p>
                          <span class="text-[9px] text-slate-400 dark:text-slate-500 font-mono">{{ patient.name }}</span>
                        </div>
                        <div class="flex items-center gap-2 text-[11px] text-slate-600 dark:text-slate-300 mt-0.5">
                          <span>{{ patient.age }}y</span>
                          <span>•</span>
                          <span>{{ patient.gender }}</span>
                          <span v-if="patient.blood_group">•</span>
                          <span v-if="patient.blood_group" class="text-red-600 dark:text-red-400 font-bold">{{ patient.blood_group }}</span>
                        </div>
                      </div>
                      <div v-if="existingPatientId === patient.name" 
                        class="w-5 h-5 bg-blue-600 rounded-full flex items-center justify-center text-white text-xs flex-shrink-0">
                        ✓
                      </div>
                    </button>
                  </div>
                  <button type="button" @click="addNewFamilyMember"
                    class="mt-2 w-full flex items-center justify-center gap-1.5 px-3 py-2 text-[11px] font-semibold text-blue-700 dark:text-blue-300 bg-white dark:bg-slate-800/80 border-2 border-dashed border-blue-300 dark:border-blue-700 rounded-lg hover:bg-blue-50 dark:hover:bg-blue-950/40 transition-colors">
                    <span>+</span> Add New Family Member with This Phone
                  </button>
                </div>

                <p v-if="searchResult === 'notfound'" class="text-[11px] text-amber-700 dark:text-amber-300 mt-2">
                  ℹ️ No patient found. Please fill the form below to register.
                </p>
              </div>

              <form @submit.prevent="bookAppointment" class="space-y-3">
                <div class="grid grid-cols-6 gap-3">
                  <div class="col-span-3">
                    <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1 uppercase tracking-wider">Full Name *</label>
                    <input v-model="patientForm.patient_name" required 
                      class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500" />
                  </div>
                  <div class="col-span-1">
                    <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1 uppercase tracking-wider">Age *</label>
                    <input v-model.number="patientForm.age" type="number" required min="0" 
                      class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500" />
                  </div>
                  <div class="col-span-2">
                    <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1 uppercase tracking-wider">Gender *</label>
                    <select v-model="patientForm.gender" required 
                      class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500">
                      <option value="">Select</option>
                      <option>Male</option><option>Female</option><option>Other</option>
                    </select>
                  </div>
                  <div class="col-span-3">
                    <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1 uppercase tracking-wider">Phone *</label>
                    <input v-model="patientForm.phone" type="tel" required 
                      class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500" />
                  </div>
                  <div class="col-span-3">
                    <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1 uppercase tracking-wider">Email</label>
                    <input v-model="patientForm.email" type="email" 
                      class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500" />
                  </div>
                  <div class="col-span-2">
                    <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1 uppercase tracking-wider">Blood Group</label>
                    <select v-model="patientForm.blood_group" 
                      class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500">
                      <option value="">Select</option>
                      <option v-for="bg in bloodGroups" :key="bg">{{ bg }}</option>
                    </select>
                  </div>
                  <div class="col-span-2">
                    <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1 uppercase tracking-wider">Emergency Contact</label>
                    <input v-model="patientForm.emergency_contact" 
                      class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500" />
                  </div>
                  <div class="col-span-2">
                    <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1 uppercase tracking-wider">Emergency Phone</label>
                    <input v-model="patientForm.emergency_phone" type="tel" 
                      class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500" />
                  </div>
                  <div class="col-span-6">
                    <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1 uppercase tracking-wider">Address</label>
                    <input v-model="patientForm.address" 
                      class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500" />
                  </div>
                  <div class="col-span-6">
                    <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1 uppercase tracking-wider">Reason for Visit</label>
                    <textarea v-model="reason" rows="2" placeholder="Describe symptoms or concerns..." 
                      class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none" />
                  </div>
                </div>

                <div class="bg-gradient-to-br from-slate-900 to-blue-900 text-white rounded-xl p-4 shadow-lg">
                  <div class="grid grid-cols-3 gap-6">
                    <div>
                      <p class="text-[10px] text-blue-300 uppercase tracking-wider font-semibold">Doctor</p>
                      <p class="text-sm font-bold mt-0.5 truncate">{{ doctor.doctor_name }}</p>
                    </div>
                    <div>
                      <p class="text-[10px] text-blue-300 uppercase tracking-wider font-semibold">Date & Time</p>
                      <p class="text-sm font-bold mt-0.5">{{ dayjs(selectedDate).format('DD MMM') }} • {{ selectedSlot?.display_time }}</p>
                    </div>
                    <div class="text-right">
                      <p class="text-[10px] text-blue-300 uppercase tracking-wider font-semibold">Fee</p>
                      <p class="text-xl font-bold mt-0.5 text-emerald-300">₹{{ doctor.consultation_fee }}</p>
                    </div>
                  </div>
                </div>

                <div class="flex justify-between pt-3">
                  <button type="button" @click="step = 2" 
                    class="px-5 py-2 text-xs font-semibold text-slate-700 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 rounded-lg">
                    ← Back
                  </button>
                  <button type="submit" :disabled="booking" 
                    class="px-6 py-2 text-xs font-semibold text-white bg-gradient-to-r from-emerald-600 to-green-600 hover:from-emerald-700 hover:to-green-700 rounded-lg disabled:opacity-40 shadow-md">
                    {{ booking ? 'Booking...' : '✓ Confirm Booking' }}
                  </button>
                </div>
              </form>
            </div>

            <!-- ============ STEP 4: SUCCESS ============ -->
            <div v-if="step === 4" class="p-8 text-center">
              <div class="w-20 h-20 bg-gradient-to-br from-emerald-400 to-green-600 rounded-full mx-auto flex items-center justify-center text-3xl mb-4 shadow-xl">
                ✓
              </div>
              <h3 class="text-xl font-bold text-slate-800 dark:text-slate-100 mb-1">Booking Confirmed!</h3>
              <p class="text-xs text-slate-500 dark:text-slate-400 mb-5">Appointment ID: <span class="font-mono font-bold text-blue-600 dark:text-blue-400">{{ bookingResult?.appointment_id }}</span></p>

              <div class="bg-gradient-to-br from-slate-50 to-blue-50 dark:from-slate-800/60 dark:to-blue-950/30 border border-blue-200 dark:border-blue-900/50 rounded-xl p-5 max-w-md mx-auto text-left">
                <h4 class="text-[11px] font-bold text-blue-600 dark:text-blue-300 uppercase tracking-wider mb-3">Booking Details</h4>
                <div class="space-y-2 text-sm">
                  <div class="flex justify-between"><span class="text-slate-600 dark:text-slate-400">Patient</span><span class="font-semibold text-slate-800 dark:text-slate-100">{{ patientForm.patient_name }}</span></div>
                  <div class="flex justify-between"><span class="text-slate-600 dark:text-slate-400">Doctor</span><span class="font-semibold text-slate-800 dark:text-slate-100">{{ doctor.doctor_name }}</span></div>
                  <div class="flex justify-between"><span class="text-slate-600 dark:text-slate-400">Date</span><span class="font-semibold text-slate-800 dark:text-slate-100">{{ formatDate(selectedDate) }}</span></div>
                  <div class="flex justify-between"><span class="text-slate-600 dark:text-slate-400">Time</span><span class="font-semibold text-slate-800 dark:text-slate-100">{{ selectedSlot?.display_time }}</span></div>
                  <div class="flex justify-between pt-2 border-t border-blue-200 dark:border-blue-900/50"><span class="text-slate-600 dark:text-slate-400">Total Fee</span><span class="font-bold text-base text-emerald-600 dark:text-emerald-400">₹{{ doctor.consultation_fee }}</span></div>
                </div>
              </div>

              <button @click="$emit('booked')" 
                class="mt-6 px-8 py-2.5 text-sm font-semibold text-white bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 rounded-lg shadow-md">
                Done
              </button>
            </div>

          </div>
        </div>
      </div>
    </transition>
  </Teleport>
</template>

<script setup>
import { ref, computed, watch, onMounted, nextTick } from 'vue'
import { bookingAPI } from '@/services/api'
import { useToast } from 'vue-toastification'
import dayjs from 'dayjs'

const props = defineProps({
  show: Boolean,
  doctor: Object,
})

const emit = defineEmits(['close', 'booked'])
const toast = useToast()

const step = ref(1)
const steps = ['Date', 'Time', 'Details', 'Done']
const weekDays = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
const bloodGroups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']

const currentMonth = ref(dayjs().startOf('month'))
const calendarData = ref([])
const loadingCalendar = ref(false)

const selectedDate = ref(null)
const selectedSlot = ref(null)
const slotsData = ref(null)
const loadingSlots = ref(false)

const searchPhone = ref('')
const searching = ref(false)
const searchResult = ref(null)
const existingPatientId = ref(null)
const foundPatients = ref([])

const patientForm = ref({
  patient_name: '', age: '', gender: '', phone: '', email: '',
  blood_group: '', address: '', emergency_contact: '', emergency_phone: '',
})

const reason = ref('')
const booking = ref(false)
const bookingResult = ref(null)

const currentMonthName = computed(() => currentMonth.value.format('MMMM YYYY'))

const startBlanks = computed(() => {
  const firstDay = currentMonth.value.day()
  return new Array(firstDay).fill(0)
})

const calendarDays = computed(() => {
  const daysInMonth = currentMonth.value.daysInMonth()
  const days = []
  
  for (let i = 1; i <= daysInMonth; i++) {
    const date = currentMonth.value.date(i).format('YYYY-MM-DD')
    const found = calendarData.value.find(d => d.date === date)
    
    if (found) {
      days.push({
        date: date,
        total: found.total || 20,
        booked: found.booked || 0,
        available: found.available !== undefined ? found.available : 20,
        status: found.status || 'free',
        percent: found.percent || 0,
        is_past: dayjs(date).isBefore(dayjs(), 'day'),
        is_today: dayjs(date).isSame(dayjs(), 'day'),
      })
    } else {
      days.push({ 
        date, 
        available: 20, 
        total: 20,
        booked: 0,
        status: 'free', 
        is_past: dayjs(date).isBefore(dayjs(), 'day'), 
        is_today: dayjs(date).isSame(dayjs(), 'day') 
      })
    }
  }
  return days
})

const getDayClass = (day) => {
  if (day.is_past) {
    return 'bg-slate-50 cursor-not-allowed opacity-50'
  }
  
  const total = day.total || 20
  const booked = day.booked || 0
  const available = day.available !== undefined ? day.available : (total - booked)
  
  if (available === 0 || booked >= total) {
    return 'bg-red-200 border-2 border-red-500 cursor-not-allowed hover:bg-red-200'
  }
  
  if (booked >= total / 2) {
    return 'bg-amber-200 border-2 border-amber-500 hover:bg-amber-300 cursor-pointer'
  }
  
  return 'bg-emerald-100 border border-emerald-300 hover:bg-emerald-200 cursor-pointer'
}

const getDayNum = (date) => dayjs(date).date()
const formatDate = (d) => dayjs(d).format('dddd, MMMM D, YYYY')
const getInitials = (name) => {
  const parts = name.replace('Dr. ', '').split(' ')
  return parts.length > 1 ? parts[0][0] + parts[parts.length - 1][0] : parts[0][0]
}

const getSelectedDayInfo = () => calendarData.value.find(d => d.date === selectedDate.value)

const changeMonth = (direction) => {
  currentMonth.value = currentMonth.value.add(direction, 'month')
  loadCalendar()
}

const goToToday = () => {
  currentMonth.value = dayjs().startOf('month')
  loadCalendar()
}

const loadCalendar = async () => {
  loadingCalendar.value = true
  const from_date = currentMonth.value.startOf('month').format('YYYY-MM-DD')
  const to_date = currentMonth.value.endOf('month').format('YYYY-MM-DD')
  try {
    const res = await bookingAPI.getDoctorCalendar(props.doctor.name, from_date, to_date)
    console.log('Calendar loaded:', res)
    
    if (res?.success) {
      calendarData.value = []
      await new Promise(r => setTimeout(r, 50))
      calendarData.value = [...res.data]
    }
  } catch (e) {
    console.error('Calendar load error:', e)
    toast.error('Failed to load calendar')
  } finally {
    loadingCalendar.value = false
  }
}

const selectDate = async (day) => {
  if (day.is_past || day.status === 'full') return
  selectedDate.value = day.date
  selectedSlot.value = null
  slotsData.value = null
  await loadSlots()
}

const goNext = () => {
  if (selectedDate.value) step.value = 2
}

const loadSlots = async () => {
  loadingSlots.value = true
  try {
    const res = await bookingAPI.getAvailableSlots(props.doctor.name, selectedDate.value)
    if (res?.success) {
      slotsData.value = res.data
    }
  } catch (e) {
    console.error('Failed to load slots:', e)
  } finally {
    loadingSlots.value = false
  }
}

const selectSlot = (slot) => {
  if (slot.is_booked || slot.is_expired) return
  selectedSlot.value = slot
}

// [STALE-STATE FIX] Reset just the patient-info portion of the form.
const clearPatientForm = ({ keepPhone = false } = {}) => {
  const phoneToKeep = keepPhone ? (patientForm.value.phone || '') : ''
  patientForm.value = {
    patient_name: '',
    age: '',
    gender: '',
    phone: phoneToKeep,
    email: '',
    blood_group: '',
    address: '',
    emergency_contact: '',
    emergency_phone: '',
  }
  existingPatientId.value = null
  foundPatients.value = []
}

// [STALE-STATE FIX] When phone input is manually cleared, wipe the form.
watch(searchPhone, (val) => {
  if (!val || !val.trim()) {
    searchResult.value = null
    clearPatientForm({ keepPhone: false })
  }
})

const searchPatient = async () => {
  console.log('Search clicked, phone:', searchPhone.value)
  
  if (!searchPhone.value || searchPhone.value.trim() === '') {
    toast.warning('Please enter a phone number')
    return
  }
  
  searching.value = true
  // [STALE-STATE FIX] Fully reset before issuing the new search
  clearPatientForm({ keepPhone: false })
  searchResult.value = null
  
  try {
    const res = await bookingAPI.searchPatient(searchPhone.value.trim())
    console.log('Search response:', res)
    
    if (res?.success) {
      let patients = []
      
      if (res.data) {
        if (Array.isArray(res.data)) {
          patients = res.data
        } else if (typeof res.data === 'object') {
          patients = [res.data]
        }
      }
      
      console.log('Patients found:', patients.length, patients)
      
      if (patients.length > 0) {
        foundPatients.value = patients
        searchResult.value = 'found'
        
        if (patients.length === 1) {
          selectPatient(patients[0])
          toast.success(`Patient found: ${patients[0].patient_name}`)
        } else {
          toast.success(`Found ${patients.length} patients with this phone`)
        }
      } else {
        // [STALE-STATE FIX] No match → wipe leftover patient data, keep typed phone.
        clearPatientForm({ keepPhone: false })
        patientForm.value.phone = searchPhone.value
        searchResult.value = 'notfound'
        toast.info('No patient found. Please fill the form.')
      }
    } else {
      searchResult.value = 'notfound'
      patientForm.value.phone = searchPhone.value
      toast.error(res?.error || 'Search failed')
    }
  } catch (e) {
    console.error('Search error:', e)
    toast.error('Search failed')
    searchResult.value = 'notfound'
  } finally {
    searching.value = false
  }
}

const selectPatient = (patient) => {
  console.log('Selected patient:', patient)
  patientForm.value = { 
    patient_name: patient.patient_name || '',
    age: patient.age || '',
    gender: patient.gender || '',
    phone: patient.phone || '',
    email: patient.email || '',
    blood_group: patient.blood_group || '',
    address: patient.address || '',
    emergency_contact: patient.emergency_contact || '',
    emergency_phone: patient.emergency_phone || '',
  }
  existingPatientId.value = patient.name
}

const addNewFamilyMember = () => {
  const familyData = foundPatients.value[0] || {}
  existingPatientId.value = null
  patientForm.value = {
    patient_name: '',
    age: '',
    gender: '',
    phone: searchPhone.value,
    email: '',
    blood_group: '',
    address: familyData.address || '',
    emergency_contact: familyData.emergency_contact || '',
    emergency_phone: familyData.emergency_phone || '',
  }
  toast.info('Fill new family member details')
}

const bookAppointment = async () => {
  booking.value = true
  try {
    const payload = {
      doctor: props.doctor.name,
      appointment_date: selectedDate.value,
      appointment_time: selectedSlot.value.time + (selectedSlot.value.time.length === 5 ? ':00' : ''),
      reason: reason.value,
    }
    if (existingPatientId.value) {
      payload.patient = existingPatientId.value
    } else {
      payload.new_patient = { ...patientForm.value }
    }
    const res = await bookingAPI.bookSlot(payload)
    if (res?.success) {
      bookingResult.value = res.data
      step.value = 4
      toast.success('Appointment booked successfully!')
      
      await Promise.all([loadCalendar(), loadSlots()])
    } else {
      toast.error(res?.error || 'Booking failed')
    }
  } catch (e) {
    toast.error(e.message)
  } finally {
    booking.value = false
  }
}

watch(() => props.show, async (val) => {
  if (val && props.doctor) {
    step.value = 1
    selectedDate.value = null
    selectedSlot.value = null
    slotsData.value = null
    calendarData.value = []
    searchPhone.value = ''
    searchResult.value = null
    existingPatientId.value = null
    foundPatients.value = []
    patientForm.value = {
      patient_name: '', age: '', gender: '', phone: '', email: '',
      blood_group: '', address: '', emergency_contact: '', emergency_phone: '',
    }
    reason.value = ''
    currentMonth.value = dayjs().startOf('month')
    bookingResult.value = null
    
    await nextTick()
    await loadCalendar()
  }
}, { immediate: true })

watch(() => props.doctor, async (newDoctor) => {
  if (newDoctor && props.show) {
    calendarData.value = []
    await loadCalendar()
  }
})
</script>

<style scoped>
.modal-enter-active, .modal-leave-active { 
  transition: opacity 0.2s; 
}
.modal-enter-from, .modal-leave-to { 
  opacity: 0; 
}
</style>
