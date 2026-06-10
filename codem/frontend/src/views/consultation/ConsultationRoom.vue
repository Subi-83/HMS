<template>
  <div v-if="data" class="space-y-4 fade-in">
    <!-- Top Bar -->
    <div class="flex justify-between items-center pb-3 border-b border-slate-200 dark:border-slate-700">
      <div class="flex items-center gap-3">
        <button @click="$router.back()" class="p-1.5 hover:bg-slate-100 dark:hover:bg-slate-800 rounded-md text-slate-700 dark:text-slate-200">←</button>
        <div>
          <h2 class="text-lg font-bold text-slate-900 dark:text-slate-100">Consultation Room</h2>
          <p class="text-xs text-slate-500 dark:text-slate-400">{{ data.appointment.name }} • {{ formatDate(data.appointment.appointment_date) }}</p>
        </div>
      </div>
      <StatusBadge :status="data.appointment.status" />
    </div>

    <div class="grid grid-cols-12 gap-4">

      <!-- ============ LEFT COLUMN ============ -->
      <div class="col-span-4 space-y-3">
        <!-- Patient Card -->
        <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg p-4">
          <div class="flex items-center gap-3 mb-4">
            <div class="w-14 h-14 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-lg flex items-center justify-center text-white text-base font-bold shadow-sm">
              {{ data.patient.patient_name?.[0] }}
            </div>
            <div class="min-w-0 flex-1">
              <h3 class="font-bold text-slate-900 dark:text-slate-100 text-sm truncate">{{ data.patient.patient_name }}</h3>
              <p class="text-xs text-slate-500 dark:text-slate-400">{{ data.patient.name }}</p>
            </div>
          </div>

          <div class="grid grid-cols-3 gap-2 mb-3">
            <div class="bg-slate-50 dark:bg-slate-800/60 rounded p-2 text-center">
              <p class="text-[10px] text-slate-500 dark:text-slate-400 uppercase tracking-wider">Age</p>
              <p class="text-sm font-bold text-slate-800 dark:text-slate-100 mt-0.5">{{ data.patient.age }}</p>
            </div>
            <div class="bg-slate-50 dark:bg-slate-800/60 rounded p-2 text-center">
              <p class="text-[10px] text-slate-500 dark:text-slate-400 uppercase tracking-wider">Gender</p>
              <p class="text-sm font-bold text-slate-800 dark:text-slate-100 mt-0.5">{{ data.patient.gender?.[0] }}</p>
            </div>
            <div class="bg-red-50 dark:bg-red-950/40 rounded p-2 text-center">
              <p class="text-[10px] text-red-600 dark:text-red-400 uppercase tracking-wider">Blood</p>
              <p class="text-sm font-bold text-red-700 dark:text-red-300 mt-0.5">{{ data.patient.blood_group || '—' }}</p>
            </div>
          </div>

          <div class="space-y-1.5 text-xs border-t border-slate-100 dark:border-slate-800 pt-3">
            <div class="flex justify-between">
              <span class="text-slate-500 dark:text-slate-400">Phone</span>
              <span class="font-medium text-slate-800 dark:text-slate-100">{{ data.patient.phone }}</span>
            </div>
            <div v-if="data.patient.email" class="flex justify-between">
              <span class="text-slate-500 dark:text-slate-400">Email</span>
              <span class="font-medium text-slate-800 dark:text-slate-100 truncate ml-2">{{ data.patient.email }}</span>
            </div>
          </div>
        </div>

        <!-- Follow-Up Banner -->
        <div v-if="followupInfo && followupInfo.is_followup" 
          class="bg-gradient-to-br from-emerald-50 to-green-50 dark:from-emerald-950/40 dark:to-green-950/30 border border-emerald-300 dark:border-emerald-900/50 rounded-lg p-3 mb-3">
          <div class="flex items-center gap-2 mb-1">
            <span class="text-lg">🎉</span>
            <p class="text-xs font-bold text-emerald-800 dark:text-emerald-300">Follow-Up Visit - Fee Waived!</p>
          </div>
          <p class="text-[11px] text-emerald-700 dark:text-emerald-300">
            Patient visited within 3 days of previous consultation ({{ formatDate(followupInfo.previous_visit_date) }}).
            Consultation fee: <span class="line-through text-red-500">₹{{ followupInfo.standard_fee }}</span> → <span class="font-bold text-emerald-700">₹0</span>
          </p>
        </div>

        <!-- Today's Visit -->
        <div class="bg-gradient-to-br from-blue-50 to-indigo-50 dark:from-blue-950/40 dark:to-indigo-950/30 border border-blue-200 dark:border-blue-900/50 rounded-lg p-4">
          <h4 class="text-[11px] font-bold text-blue-700 dark:text-blue-300 uppercase tracking-wider mb-2">Today's Visit</h4>
          <div class="space-y-2 text-xs">
            <div class="flex items-center gap-2">
              <span>⏰</span>
              <span class="font-semibold text-slate-800 dark:text-slate-100">{{ formatTime(data.appointment.appointment_time) }}</span>
            </div>
            <div v-if="data.appointment.reason" class="text-slate-700 dark:text-slate-300">
              <span class="font-semibold">Reason:</span> {{ data.appointment.reason }}
            </div>
          </div>
        </div>

        <!-- Visit Summary -->
        <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg overflow-hidden">
          <div class="px-4 py-3 border-b border-slate-100 dark:border-slate-800">
            <h4 class="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">Visit Summary</h4>
          </div>
          <div class="grid grid-cols-3 divide-x divide-slate-100 dark:divide-slate-800">
            <button @click="activeHistoryTab = 'encounters'" 
              :class="['p-3 text-center transition-colors',
                activeHistoryTab === 'encounters' ? 'bg-blue-50' : 'hover:bg-slate-50']">
              <p :class="['text-lg font-bold', activeHistoryTab === 'encounters' ? 'text-blue-700' : 'text-slate-800']">
                {{ data.summary.total_visits }}
              </p>
              <p class="text-[10px] text-slate-500 dark:text-slate-400 mt-0.5">Encounters</p>
            </button>
            <button @click="activeHistoryTab = 'prescriptions'" 
              :class="['p-3 text-center transition-colors',
                activeHistoryTab === 'prescriptions' ? 'bg-purple-50' : 'hover:bg-slate-50']">
              <p :class="['text-lg font-bold', activeHistoryTab === 'prescriptions' ? 'text-purple-700' : 'text-slate-800']">
                {{ data.summary.total_prescriptions }}
              </p>
              <p class="text-[10px] text-slate-500 dark:text-slate-400 mt-0.5">Rx</p>
            </button>
            <button @click="activeHistoryTab = 'labtests'" 
              :class="['p-3 text-center transition-colors',
                activeHistoryTab === 'labtests' ? 'bg-orange-50' : 'hover:bg-slate-50']">
              <p :class="['text-lg font-bold', activeHistoryTab === 'labtests' ? 'text-orange-700' : 'text-slate-800']">
                {{ data.summary.total_lab_tests }}
              </p>
              <p class="text-[10px] text-slate-500 dark:text-slate-400 mt-0.5">Lab</p>
            </button>
          </div>
        </div>

        <!-- Patient History -->
        <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg overflow-hidden">
          <div class="px-4 py-3 border-b border-slate-100 dark:border-slate-800 flex items-center justify-between">
            <h3 class="font-bold text-slate-900 dark:text-slate-100 text-sm flex items-center gap-2">
              <span>📋</span> Patient History
            </h3>
            <span class="text-[10px] text-slate-500 dark:text-slate-400 uppercase font-semibold tracking-wider">
              {{ activeHistoryTab }}
            </span>
          </div>

          <div class="max-h-[400px] overflow-y-auto">
            <div v-if="activeHistoryTab === 'encounters'" class="p-3 space-y-2">
              <div v-if="data.encounters.length === 0" class="text-center py-8 text-xs text-slate-400 dark:text-slate-500">
                <div class="text-2xl mb-1">🩺</div>
                No previous encounters
              </div>
              <div v-for="enc in data.encounters" :key="enc.name" 
                class="border border-slate-200 dark:border-slate-700 rounded-md p-2.5 hover:border-slate-400 dark:hover:border-slate-600 transition-colors">
                <div class="flex justify-between items-start mb-1">
                  <div>
                    <p class="text-[11px] font-semibold text-slate-800 dark:text-slate-100">{{ enc.doctor_name }}</p>
                    <p class="text-[10px] text-slate-500 dark:text-slate-400">{{ formatDate(enc.encounter_date) }}</p>
                  </div>
                  <span :class="['text-[9px] px-1.5 py-0.5 rounded font-semibold',
                    enc.status === 'Completed' ? 'bg-emerald-100 dark:bg-emerald-950/50 text-emerald-700 dark:text-emerald-300' : 'bg-amber-100 dark:bg-amber-950/50 text-amber-700 dark:text-amber-300']">
                    {{ enc.status }}
                  </span>
                </div>
                <div v-if="enc.chief_complaint" class="text-[11px] text-slate-700 dark:text-slate-300 mt-2 pt-2 border-t border-slate-100 dark:border-slate-800">
                  <span class="font-semibold text-slate-600 dark:text-slate-400">CC:</span> {{ enc.chief_complaint }}
                </div>
                <div v-if="enc.diagnosis" class="text-[11px] text-slate-700 dark:text-slate-300 mt-1">
                  <span class="font-semibold text-slate-600 dark:text-slate-400">Dx:</span> {{ enc.diagnosis }}
                </div>
              </div>
            </div>

            <div v-if="activeHistoryTab === 'prescriptions'" class="p-3 space-y-2">
              <div v-if="data.prescriptions.length === 0" class="text-center py-8 text-xs text-slate-400 dark:text-slate-500">
                <div class="text-2xl mb-1">💊</div>
                No previous prescriptions
              </div>
              <div v-for="pres in data.prescriptions" :key="pres.name" 
                class="border border-slate-200 dark:border-slate-700 rounded-md p-2.5">
                <div class="flex justify-between items-start mb-2">
                  <div>
                    <p class="text-[11px] font-semibold text-slate-800 dark:text-slate-100">{{ pres.doctor_name }}</p>
                    <p class="text-[10px] text-slate-500 dark:text-slate-400">{{ formatDate(pres.prescription_date) }}</p>
                  </div>
                  <span class="text-xs font-bold text-purple-600 dark:text-purple-400">₹{{ pres.total_amount }}</span>
                </div>
                <div class="space-y-1">
                  <div v-for="(m, i) in pres.medicines" :key="i" 
                    class="text-[10px] bg-slate-50 dark:bg-slate-800/60 px-2 py-1 rounded flex justify-between text-slate-700 dark:text-slate-200">
                    <span class="truncate">
                      <span class="font-semibold">{{ m.medicine }}</span>
                      <span class="text-slate-500 dark:text-slate-400"> • {{ m.frequency }} • {{ m.duration_days }}d</span>
                    </span>
                    <span class="text-purple-600 dark:text-purple-400 font-semibold ml-2">×{{ m.quantity }}</span>
                  </div>
                </div>
              </div>
            </div>

            <div v-if="activeHistoryTab === 'labtests'" class="p-3 space-y-2">
              <div v-if="data.lab_tests.length === 0" class="text-center py-8 text-xs text-slate-400 dark:text-slate-500">
                <div class="text-2xl mb-1">🧪</div>
                No previous lab tests
              </div>
              <div v-for="test in data.lab_tests" :key="test.name" 
                class="border border-slate-200 dark:border-slate-700 rounded-md p-2.5">
                <div class="flex justify-between items-start mb-1">
                  <div>
                    <p class="text-[11px] font-semibold text-slate-800 dark:text-slate-100">{{ test.test_name }}</p>
                    <p class="text-[10px] text-slate-500 dark:text-slate-400">{{ formatDate(test.test_date) }}</p>
                  </div>
                  <span class="text-xs font-bold text-orange-600 dark:text-orange-400">₹{{ test.charges }}</span>
                </div>
                <div class="flex items-center gap-1.5 mt-1.5">
                  <span :class="['text-[9px] px-1.5 py-0.5 rounded font-semibold',
                    test.status === 'Completed' ? 'bg-emerald-100 dark:bg-emerald-950/50 text-emerald-700 dark:text-emerald-300' : 'bg-amber-100 dark:bg-amber-950/50 text-amber-700 dark:text-amber-300']">
                    {{ test.status }}
                  </span>
                </div>
                <div v-if="test.result" class="mt-2 pt-2 border-t border-slate-100 dark:border-slate-800 text-[11px] text-slate-700 dark:text-slate-300">
                  <span class="font-semibold text-emerald-700 dark:text-emerald-300">Result:</span> {{ test.result }}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- ============ RIGHT COLUMN - Workspace ============ -->
      <div class="col-span-8 space-y-4">

        <!-- Clinical Notes -->
        <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg overflow-hidden">
          <div class="px-4 py-2.5 bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-700 flex items-center justify-between">
            <h3 class="font-bold text-slate-900 dark:text-slate-100 text-sm flex items-center gap-2">
              <span>📝</span> Clinical Notes
            </h3>
            <span class="text-[10px] text-red-600 dark:text-red-400 font-semibold">* Required</span>
          </div>
          
          <div class="p-4 space-y-3">
            <div>
              <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1.5 uppercase tracking-wider">
                Chief Complaint <span class="text-red-500">*</span>
              </label>
              <textarea v-model="form.chief_complaint" rows="2" 
                class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
                placeholder="Patient's main concern..." />
            </div>
            <div>
              <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1.5 uppercase tracking-wider">
                Diagnosis <span class="text-red-500">*</span>
              </label>
              <textarea v-model="form.diagnosis" rows="2" 
                class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
                placeholder="Clinical diagnosis..." />
            </div>
            <div>
              <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1.5 uppercase tracking-wider">Notes</label>
              <textarea v-model="form.notes" rows="2" 
                class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
                placeholder="Additional observations..." />
            </div>
          </div>
        </div>

        <!-- 💊 PRESCRIPTION (hide for completed) -->
        <div v-if="data && data.appointment && data.appointment.status !== 'Completed'" class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg overflow-hidden">
          <div class="px-4 py-2.5 bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-700 flex items-center justify-between">
            <h3 class="font-bold text-slate-900 dark:text-slate-100 text-sm flex items-center gap-2">
              <span>💊</span> Prescription
              <span v-if="form.medicines.length > 0" class="text-[10px] bg-purple-100 dark:bg-purple-950/50 text-purple-700 dark:text-purple-300 px-1.5 py-0.5 rounded font-semibold">
                {{ form.medicines.length }}
              </span>
            </h3>
            <button @click="addMedicine" 
              class="px-2.5 py-1 text-[11px] font-semibold text-white bg-slate-700 hover:bg-slate-800 rounded transition-colors">
              + Add Medicine
            </button>
          </div>

          <div class="p-4">
            <div v-if="form.medicines.length === 0" 
              class="border-2 border-dashed border-slate-200 dark:border-slate-700 rounded-md p-6 text-center">
              <div class="text-2xl mb-1">💊</div>
              <p class="text-xs text-slate-400 dark:text-slate-500">No medicines added yet</p>
            </div>

            <div v-for="(med, idx) in form.medicines" :key="idx" 
              class="border border-slate-200 dark:border-slate-700 rounded-md p-3 mb-2 bg-white dark:bg-slate-900 hover:border-slate-300 dark:hover:border-slate-600 transition-colors">
              
              <div class="flex justify-between items-center mb-3">
                <span class="text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">
                  Medicine #{{ idx + 1 }}
                </span>
                <button @click="removeMedicine(idx)" 
                  class="text-xs text-red-500 hover:text-red-700 font-medium">
                  Remove
                </button>
              </div>

              <!-- Medicine Selection -->
              <div class="mb-3">
                <label class="block text-[10px] font-bold text-slate-600 dark:text-slate-300 mb-1 uppercase tracking-wider">
                  Medicine <span class="text-red-500">*</span>
                </label>
                <select v-model="med.medicine" @change="onMedSelect(idx)" 
                  class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
                  <option value="">-- Select Medicine --</option>
                  <option v-for="m in medicineStore.list" :key="m.name" :value="m.name"
                    :disabled="m.stock_quantity === 0">
                    {{ m.medicine_name }} • ₹{{ m.unit_price }} 
                    {{ m.stock_quantity === 0 ? '(OUT OF STOCK)' : `(Stock: ${m.stock_quantity})` }}
                  </option>
                </select>
              </div>

              <!-- Row: Dosage Qty + Frequency + Days + Timing -->
              <div class="grid grid-cols-4 gap-2 mb-3">
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 dark:text-slate-300 mb-1 uppercase tracking-wider">
                    Dose/Time <span class="text-red-500">*</span>
                  </label>
                  <input v-model.number="med.dosage_amount" type="number" min="0.5" step="0.5" 
                    @input="calcQty(idx)"
                    class="w-full px-2 py-1.5 text-xs border border-slate-300 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500" 
                    placeholder="1" />
                </div>
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 dark:text-slate-300 mb-1 uppercase tracking-wider">
                    Frequency <span class="text-red-500">*</span>
                  </label>
                  <select v-model="med.frequency" @change="calcQty(idx)" 
                    class="w-full px-2 py-1.5 text-xs border border-slate-300 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500">
                    <option value="">Select</option>
                    <option value="1-0-0">1-0-0 (M)</option>
                    <option value="0-1-0">0-1-0 (A)</option>
                    <option value="0-0-1">0-0-1 (N)</option>
                    <option value="1-0-1">1-0-1 (M+N)</option>
                    <option value="1-1-0">1-1-0 (M+A)</option>
                    <option value="0-1-1">0-1-1 (A+N)</option>
                    <option value="1-1-1">1-1-1 (TID)</option>
                    <option value="1-1-1-1">1-1-1-1 (QID)</option>
                    <option value="SOS">SOS</option>
                  </select>
                </div>
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 dark:text-slate-300 mb-1 uppercase tracking-wider">
                    Days <span class="text-red-500">*</span>
                  </label>
                  <input v-model.number="med.duration_days" type="number" min="1" max="365" 
                    @input="calcQty(idx)" 
                    class="w-full px-2 py-1.5 text-xs border border-slate-300 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500" 
                    placeholder="5" />
                </div>
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 dark:text-slate-300 mb-1 uppercase tracking-wider">Timing</label>
                  <select v-model="med.timing" 
                    class="w-full px-2 py-1.5 text-xs border border-slate-300 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500">
                    <option value="">Select</option>
                    <option>Before Food</option>
                    <option>After Food</option>
                    <option>With Food</option>
                    <option>Empty Stomach</option>
                    <option>SOS</option>
                  </select>
                </div>
              </div>

              <!-- Dosage Instructions -->
              <div class="mb-2">
                <label class="block text-[10px] font-bold text-slate-600 dark:text-slate-300 mb-1 uppercase tracking-wider">
                  Instructions
                </label>
                <input v-model="med.dosage_instructions" placeholder="e.g., Take with water, Crush before taking..." 
                  class="w-full px-3 py-1.5 text-xs border border-slate-300 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500" />
              </div>

              <!-- Calculation Display - LIVE -->
              <div v-if="med.medicine && med.quantity > 0" 
                class="mt-2 p-3 bg-gradient-to-r from-blue-50 to-indigo-50 dark:from-blue-950/40 dark:to-indigo-950/30 border border-blue-200 dark:border-blue-900/50 rounded-md">
                <div class="flex items-center justify-between">
                  <div class="flex items-center gap-3 text-xs">
                    <div class="text-blue-900 dark:text-blue-200">
                      <span class="font-bold text-base">{{ med.dosage_amount || 1 }}</span>
                      <span class="text-blue-600 ml-1">×</span>
                      <span class="font-bold text-base ml-1">{{ getDosesPerDay(med.frequency) }}</span>
                      <span class="text-blue-600 ml-1">×</span>
                      <span class="font-bold text-base ml-1">{{ med.duration_days || 0 }}d</span>
                      <span class="text-blue-600 ml-2">=</span>
                      <span class="font-bold text-base ml-2 text-blue-700">{{ med.quantity }} units</span>
                    </div>
                  </div>
                  <div class="text-right">
                    <p class="text-[10px] text-blue-600 dark:text-blue-300 uppercase tracking-wider">Cost</p>
                    <p class="text-base font-bold text-blue-700 dark:text-blue-300">₹{{ med.amount }}</p>
                  </div>
                </div>
                <div class="text-[10px] text-blue-700 dark:text-blue-300 mt-1.5 pt-1.5 border-t border-blue-200 dark:border-blue-900/50">
                  💡 {{ med.quantity }} units @ ₹{{ med.unit_price }}/unit
                  <span v-if="med.frequency === 'SOS'" class="ml-2 italic">(SOS = as needed)</span>
                </div>
              </div>
              <div v-else-if="med.medicine && (!med.frequency || !med.duration_days || !med.dosage_amount)" 
                class="mt-2 p-2 bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-900/50 rounded-md text-xs text-amber-800 dark:text-amber-300">
                ⚠️ Please fill: dose, frequency & duration to calculate quantity
              </div>
            </div>

            <!-- Total -->
            <div v-if="prescriptionTotal > 0" 
              class="mt-3 bg-purple-50 dark:bg-purple-950/40 border border-purple-200 dark:border-purple-900/50 rounded-md p-3 flex justify-between items-center">
              <span class="text-xs font-bold text-purple-800 dark:text-purple-300 uppercase tracking-wider">Prescription Total</span>
              <span class="text-lg font-bold text-purple-700 dark:text-purple-300">₹{{ prescriptionTotal }}</span>
            </div>
          </div>
        </div>

        <!-- Lab Tests -->
        <div v-if="data && data.appointment && data.appointment.status !== 'Completed'" class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg overflow-hidden">
          <div class="px-4 py-2.5 bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-700 flex items-center justify-between">
            <h3 class="font-bold text-slate-900 dark:text-slate-100 text-sm flex items-center gap-2">
              <span>🧪</span> Lab Tests
              <span v-if="form.lab_tests.length > 0" class="text-[10px] bg-orange-100 dark:bg-orange-950/50 text-orange-700 dark:text-orange-300 px-1.5 py-0.5 rounded font-semibold">
                {{ form.lab_tests.length }}
              </span>
            </h3>
            <button @click="addLabTest" 
              class="px-2.5 py-1 text-[11px] font-semibold text-white bg-slate-700 hover:bg-slate-800 rounded transition-colors">
              + Add Test
            </button>
          </div>

          <div class="p-4">
            <div v-if="form.lab_tests.length === 0" 
              class="border-2 border-dashed border-slate-200 dark:border-slate-700 rounded-md p-6 text-center">
              <div class="text-2xl mb-1">🧪</div>
              <p class="text-xs text-slate-400 dark:text-slate-500">No lab tests assigned</p>
            </div>

            <div v-for="(test, idx) in form.lab_tests" :key="idx" 
              class="flex items-center gap-2 mb-2 p-2.5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-md hover:border-slate-300 dark:hover:border-slate-600">
              <span class="text-[10px] font-bold text-slate-500 dark:text-slate-400 w-6">#{{ idx + 1 }}</span>
              <select v-model="test.test_name" @change="onTestSelect(idx)" 
                class="flex-1 px-3 py-1.5 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500">
                <option value="">-- Select Test --</option>
                <option v-for="t in labTestStore.masters" :key="t.name" :value="t.name">
                  {{ t.test_name }}
                </option>
              </select>
              <div class="flex items-center gap-1">
                <span class="text-xs text-slate-500 dark:text-slate-400">₹</span>
                <input v-model.number="test.charges" type="number" min="0" 
                  class="w-20 px-2 py-1.5 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500 text-right font-semibold" />
              </div>
              <button @click="removeLabTest(idx)" 
                class="text-red-500 hover:text-red-700 text-xs font-medium px-2">
                ✕
              </button>
            </div>

            <div v-if="labTestsTotal > 0" 
              class="mt-3 bg-orange-50 dark:bg-orange-950/40 border border-orange-200 dark:border-orange-900/50 rounded-md p-3 flex justify-between items-center">
              <span class="text-xs font-bold text-orange-800 dark:text-orange-300 uppercase tracking-wider">Lab Tests Total</span>
              <span class="text-lg font-bold text-orange-700 dark:text-orange-300">₹{{ labTestsTotal }}</span>
            </div>
          </div>
        </div>

        <!-- Next Visit (hide for completed) -->
        <div v-if="data && data.appointment && data.appointment.status !== 'Completed'" class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg overflow-hidden">
          <div class="px-4 py-3">
            <label class="flex items-start gap-3 cursor-pointer">
              <input v-model="form.schedule_next_visit" type="checkbox" 
                class="mt-0.5 w-4 h-4 text-blue-600 border-slate-300 rounded focus:ring-blue-500" />
              <div class="flex-1">
                <span class="text-sm font-bold text-slate-800 dark:text-slate-100 flex items-center gap-2">
                  <span>📅</span> Schedule Next Visit
                </span>
                <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">Book a follow-up appointment automatically</p>
              </div>
            </label>
            
            <div v-if="form.schedule_next_visit" 
              class="mt-3 pl-7 pt-3 border-t border-slate-100 dark:border-slate-800">
              <div class="flex items-end gap-3">
                <div>
                  <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-300 mb-1.5 uppercase tracking-wider">
                    Next Visit Date <span class="text-red-500">*</span>
                  </label>
                  <input v-model="form.next_visit_date" type="date" :min="tomorrow"
                    @change="checkNextVisitSlots"
                    class="px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500" />
                </div>
                <div class="bg-slate-50 dark:bg-slate-800/60 px-3 py-2 rounded-md border border-slate-200 dark:border-slate-700">
                  <p class="text-[10px] text-slate-500 dark:text-slate-400 uppercase tracking-wider">Fixed Time</p>
                  <p class="text-sm font-bold text-slate-800 dark:text-slate-100">🕙 10:00 AM</p>
                </div>
                <div v-if="checkingSlots" class="pb-2">
                  <div class="w-5 h-5 border-2 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
                </div>
              </div>

              <!-- Slot Available -->
              <div v-if="form.next_visit_date && slotStatus && !slotStatus.is_full" 
                class="mt-3 p-2.5 bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-900/50 rounded-md flex items-center gap-2">
                <span class="text-base">✓</span>
                <p class="text-xs text-emerald-800 dark:text-emerald-300">
                  Follow-up on <strong>{{ formatDate(form.next_visit_date) }} at 10:00 AM</strong>
                  — {{ slotStatus.available }}/{{ slotStatus.total }} slots available
                </p>
              </div>

              <!-- SLOTS FULL WARNING -->
              <div v-if="form.next_visit_date && slotStatus && slotStatus.is_full" 
                class="mt-3 space-y-2">
                <div class="p-3 bg-red-50 dark:bg-red-950/40 border border-red-300 dark:border-red-900/50 rounded-lg">
                  <div class="flex items-center gap-2 mb-2">
                    <span class="text-xl">🚫</span>
                    <div>
                      <p class="text-sm font-bold text-red-800 dark:text-red-300">Slots Full for {{ formatDate(form.next_visit_date) }}</p>
                      <p class="text-[11px] text-red-700 dark:text-red-300 mt-0.5">
                        All {{ slotStatus.total }} slots are booked. Please select another date.
                      </p>
                    </div>
                  </div>
                </div>
                
                <!-- Suggested Dates -->
                <div v-if="slotStatus.suggested_dates && slotStatus.suggested_dates.length > 0" 
                  class="bg-blue-50 dark:bg-blue-950/40 border border-blue-200 dark:border-blue-900/50 rounded-lg p-3">
                  <p class="text-[11px] font-bold text-blue-800 dark:text-blue-300 uppercase tracking-wider mb-2">
                    📅 Nearest Available Dates
                  </p>
                  <div class="grid grid-cols-3 gap-2">
                    <button v-for="sd in slotStatus.suggested_dates" :key="sd.date"
                      type="button"
                      @click="selectSuggestedDate(sd.date)"
                      class="p-2 bg-white dark:bg-slate-900 border border-blue-200 dark:border-blue-900/50 rounded-md hover:border-blue-500 dark:hover:border-blue-600 hover:bg-blue-50 dark:hover:bg-blue-950/40 transition-all text-left">
                      <p class="text-xs font-bold text-slate-800 dark:text-slate-100">{{ formatDate(sd.date) }}</p>
                      <p class="text-[10px] text-emerald-600 dark:text-emerald-400 mt-0.5">{{ sd.available }}/{{ sd.total }} slots free</p>
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Complete Button (Only for non-completed) -->
        <div v-if="data && data.appointment && data.appointment.status !== 'Completed'" 
          class="bg-gradient-to-r from-slate-900 to-blue-900 rounded-lg p-4 text-white shadow-lg">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm font-bold">Ready to Complete Consultation?</p>
              <p class="text-[11px] text-blue-200 mt-0.5">
                This will mark the appointment as completed and save all records
              </p>
            </div>
            <button @click="completeConsultation" :disabled="submitting" 
              class="px-6 py-2.5 text-sm font-bold text-slate-900 bg-emerald-400 hover:bg-emerald-300 rounded-md disabled:opacity-50 shadow-md transition-colors">
              {{ submitting ? 'Completing...' : '✓ Complete' }}
            </button>
          </div>
        </div>

        <!-- Already Completed Banner -->
        <div v-else-if="data && data.appointment && data.appointment.status === 'Completed'"
          class="bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-900/50 rounded-lg p-4">
          <div class="flex items-center gap-3">
            <div class="w-10 h-10 bg-emerald-100 dark:bg-emerald-900/50 rounded-full flex items-center justify-center text-xl">✅</div>
            <div>
              <p class="text-sm font-bold text-emerald-800 dark:text-emerald-300">Consultation Completed</p>
              <p class="text-[11px] text-emerald-600 dark:text-emerald-400">This appointment has already been completed.</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <div v-else class="flex justify-center py-12">
    <div class="w-8 h-8 border-2 border-slate-300 border-t-slate-700 rounded-full animate-spin"></div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { consultationAPI } from '@/services/api'
import { useConsultationStore, useMedicineStore, useLabTestStore } from '@/stores'
import StatusBadge from '@/components/common/StatusBadge.vue'
import { useToast } from 'vue-toastification'
import dayjs from 'dayjs'

const route = useRoute()
const router = useRouter()
const consultationStore = useConsultationStore()
const medicineStore = useMedicineStore()
const labTestStore = useLabTestStore()
const toast = useToast()

const data = computed(() => consultationStore.currentData)
const activeHistoryTab = ref('encounters')
const submitting = ref(false)
const tomorrow = dayjs().add(1, 'day').format('YYYY-MM-DD')
const followupInfo = ref(null)

const form = ref({
  chief_complaint: '',
  diagnosis: '',
  notes: '',
  medicines: [],
  lab_tests: [],
  schedule_next_visit: false,
  next_visit_date: '',
})

const prescriptionTotal = computed(() => 
  form.value.medicines.reduce((s, m) => s + (Number(m.amount) || 0), 0)
)

const labTestsTotal = computed(() => 
  form.value.lab_tests.reduce((s, t) => s + (Number(t.charges) || 0), 0)
)

const formatDate = (d) => dayjs(d).format('DD MMM YYYY')
const formatTime = (t) => {
  if (!t) return '—'
  const [h, m] = t.split(':')
  const hour = parseInt(h)
  const period = hour >= 12 ? 'PM' : 'AM'
  const displayHour = hour > 12 ? hour - 12 : hour === 0 ? 12 : hour
  return `${displayHour}:${m} ${period}`
}

// ============ DOSAGE CALCULATION LOGIC ============

// Get doses per day from frequency pattern
const getDosesPerDay = (frequency) => {
  if (!frequency) return 0
  if (frequency === 'SOS') return 1
  const parts = frequency.split('-')
  return parts.filter(p => p.trim() === '1').length
}

const addMedicine = () => {
  form.value.medicines.push({
    medicine: '', 
    dosage_amount: 1,        // NEW: How many tablets/units per dose (default 1)
    dosage_instructions: '', // Optional text instructions
    frequency: '', 
    duration_days: 5, 
    timing: 'After Food',
    quantity: 0, 
    unit_price: 0, 
    amount: 0,
  })
}

const removeMedicine = (idx) => form.value.medicines.splice(idx, 1)

const onMedSelect = (idx) => {
  const med = form.value.medicines[idx]
  if (!med.medicine) {
    med.unit_price = 0
    med.quantity = 0
    med.amount = 0
    return
  }
  const m = medicineStore.list.find(x => x.name === med.medicine)
  if (m) {
    med.unit_price = Number(m.unit_price) || 0
    calcQty(idx)
  }
}

// ============ THE CORE FIX - DOSAGE-AWARE QUANTITY CALCULATION ============
const calcQty = (idx) => {
  const med = form.value.medicines[idx]
  
  // Get values with safe defaults
  const dosageAmount = Number(med.dosage_amount) || 0
  const durationDays = Number(med.duration_days) || 0
  const dosesPerDay = getDosesPerDay(med.frequency)
  
  // Reset if missing required data
  if (!med.medicine || !med.frequency || durationDays === 0 || dosageAmount === 0) {
    med.quantity = 0
    med.amount = 0
    return
  }
  
  // ============================================================
  // FORMULA: Quantity = Dosage × Doses Per Day × Days
  // ============================================================
  let rawQuantity
  
  if (med.frequency === 'SOS') {
    // SOS = take when needed, give days worth of doses
    rawQuantity = dosageAmount * durationDays
  } else {
    rawQuantity = dosageAmount * dosesPerDay * durationDays
  }
  
  // ROUND UP to nearest whole number (always round up for safety)
  med.quantity = Math.ceil(rawQuantity)
  
  // Validate stock
  const m = medicineStore.list.find(x => x.name === med.medicine)
  if (m && med.quantity > m.stock_quantity) {
    toast.warning(`Only ${m.stock_quantity} units available for ${m.medicine_name}`, { timeout: 2000 })
  }
  
  // Calculate amount
  med.amount = Math.round(med.quantity * (Number(med.unit_price) || 0) * 100) / 100
}

// ============ LAB TESTS ============
const addLabTest = () => {
  form.value.lab_tests.push({ test_name: '', charges: 0 })
}

const removeLabTest = (idx) => form.value.lab_tests.splice(idx, 1)

const onTestSelect = (idx) => {
  const test = form.value.lab_tests[idx]
  if (!test.test_name) {
    test.charges = 0
    return
  }
  const t = labTestStore.masters.find(x => x.name === test.test_name)
  if (t) {
    test.charges = Number(t.standard_charges) || 0
  }
}

// ============ COMPLETE ============
const completeConsultation = async () => {
  if (!form.value.chief_complaint?.trim()) {
    toast.warning('Please enter chief complaint')
    return
  }
  if (!form.value.diagnosis?.trim()) {
    toast.warning('Please enter diagnosis')
    return
  }

  for (let i = 0; i < form.value.medicines.length; i++) {
    const med = form.value.medicines[i]
    if (!med.medicine) {
      toast.warning(`Medicine #${i + 1}: Please select medicine`)
      return
    }
    if (!med.dosage_amount || med.dosage_amount < 0.5) {
      toast.warning(`Medicine #${i + 1}: Please enter dose amount`)
      return
    }
    if (!med.frequency) {
      toast.warning(`Medicine #${i + 1}: Please select frequency`)
      return
    }
    if (!med.duration_days || med.duration_days < 1) {
      toast.warning(`Medicine #${i + 1}: Please enter valid duration`)
      return
    }
  }

  for (let i = 0; i < form.value.lab_tests.length; i++) {
    if (!form.value.lab_tests[i].test_name) {
      toast.warning(`Lab Test #${i + 1}: Please select test`)
      return
    }
  }

  if (form.value.schedule_next_visit && !form.value.next_visit_date) {
    toast.warning('Please select next visit date')
    return
  }

  // Check if next visit date has available slots
  if (form.value.schedule_next_visit && slotStatus.value && slotStatus.value.is_full) {
    toast.error('Cannot schedule next visit - all slots are full for selected date. Please choose another date.')
    return
  }

  submitting.value = true
  try {
    const payload = {
      appointment: route.params.appointmentId,
      chief_complaint: form.value.chief_complaint,
      diagnosis: form.value.diagnosis,
      notes: form.value.notes,
    }
    
    if (form.value.medicines.length > 0) {
      // Combine dosage_amount with instructions for the dosage field
      payload.prescription_data = {
        medicines: form.value.medicines.map(m => ({
          medicine: m.medicine,
          dosage: m.dosage_instructions 
            ? `${m.dosage_amount} ${m.dosage_instructions}` 
            : `${m.dosage_amount} units per dose`,
          dosage_amount: m.dosage_amount,  // Pass for backend recalc
          frequency: m.frequency,
          duration_days: m.duration_days,
          timing: m.timing,
          quantity: m.quantity,            // Pre-calculated quantity
          unit_price: m.unit_price,        // For verification
        })),
      }
    }
    
    if (form.value.lab_tests.length > 0) {
      payload.lab_tests = form.value.lab_tests
    }
    
    if (form.value.schedule_next_visit && form.value.next_visit_date) {
      payload.next_visit_date = form.value.next_visit_date
    }
    
    const res = await consultationStore.completeConsultation(payload)
    if (res?.success) {
      toast.success('✓ Consultation completed successfully!')
      setTimeout(() => router.push(`/consultation/${route.params.doctorId}`), 1200)
    }
  } finally {
    submitting.value = false
  }
}

const checkingSlots = ref(false)
const slotStatus = ref(null)

const checkNextVisitSlots = async () => {
  if (!form.value.next_visit_date) {
    slotStatus.value = null
    return
  }
  
  checkingSlots.value = true
  slotStatus.value = null
  
  try {
    const doctorId = route.params.doctorId
    const res = await consultationAPI.checkSlots(doctorId, form.value.next_visit_date)
    
    if (res?.success) {
      slotStatus.value = res.data
      
      if (res.data.is_full) {
        toast.warning(`All slots are full for ${form.value.next_visit_date}. Please pick another date.`)
      }
    }
  } catch (e) {
    console.error('Slot check failed:', e)
  } finally {
    checkingSlots.value = false
  }
}

const selectSuggestedDate = (date) => {
  form.value.next_visit_date = date
  checkNextVisitSlots()
}

onMounted(async () => {
  await consultationStore.fetchConsultationData(route.params.appointmentId)
  await medicineStore.fetchAll()
  await labTestStore.fetchMasters()
  
  if (data.value?.appointment?.encounter) {
    const enc = data.value.encounters.find(e => e.name === data.value.appointment.encounter)
    if (enc) {
      form.value.chief_complaint = enc.chief_complaint || ''
      form.value.diagnosis = enc.diagnosis || ''
      form.value.notes = enc.notes || ''
    }
  }
  
  if (!form.value.chief_complaint && data.value?.appointment?.reason) {
    form.value.chief_complaint = data.value.appointment.reason
  }
})
</script>
