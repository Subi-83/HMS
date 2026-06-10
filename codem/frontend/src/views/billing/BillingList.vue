<template>
  <div class="space-y-6 fade-in">
    <!-- Header -->
    <div class="flex justify-between items-end pb-4 border-b border-slate-200 dark:border-slate-700">
      <div>
        <h2 class="text-xl font-bold text-slate-900 dark:text-slate-100 tracking-tight">Billing</h2>
        <p class="text-sm text-slate-500 dark:text-slate-400 mt-0.5">Manage bills and payments from completed encounters</p>
      </div>
      <button @click="showUnbilled = true" class="px-3.5 py-1.5 text-xs font-semibold bg-slate-900 text-white rounded-md hover:bg-slate-800 transition-colors flex items-center gap-1.5">
        <ClipboardList class="w-4 h-4" /> Generate from Encounter
        <span v-if="billingStore.unbilledEncounters.length > 0" 
          class="bg-amber-400 text-slate-900 text-[10px] px-1.5 py-0.5 rounded-full font-bold">
          {{ billingStore.unbilledEncounters.length }}
        </span>
      </button>
    </div>

    <!-- Revenue Cards -->
    <div class="grid grid-cols-4 gap-3">
      <button @click="activeFilter = 'all'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'all' ? 'border-slate-900 shadow-sm' : 'border-slate-200 hover:border-slate-400']">
        <div class="flex items-center justify-between mb-1">
          <p class="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">Total Revenue</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm transition-colors',
            activeFilter === 'all' ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-600']">
            <Wallet class="w-4 h-4" />
          </div>
        </div>
        <p class="text-2xl font-bold text-slate-900 dark:text-slate-100 mt-2">₹{{ formatNum(billingStore.totalRevenue) }}</p>
        <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-1">{{ billingStore.list.length }} bills</p>
      </button>

      <button @click="activeFilter = 'Paid'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'Paid' ? 'border-emerald-600 shadow-sm' : 'border-slate-200 hover:border-emerald-300']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'Paid' ? 'text-emerald-700' : 'text-slate-500']">Collected</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm transition-colors',
            activeFilter === 'Paid' ? 'bg-emerald-600 text-white' : 'bg-emerald-50 text-emerald-600']">
            <CheckCircle2 class="w-4 h-4" />
          </div>
        </div>
        <p :class="['text-2xl font-bold mt-2', activeFilter === 'Paid' ? 'text-emerald-700' : 'text-slate-900']">
          ₹{{ formatNum(billingStore.totalCollected) }}
        </p>
        <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-1">{{ billingStore.paidCount }} fully paid</p>
      </button>

      <button @click="activeFilter = 'Partial Payment'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'Partial Payment' ? 'border-amber-600 shadow-sm' : 'border-slate-200 hover:border-amber-300']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'Partial Payment' ? 'text-amber-700' : 'text-slate-500']">Partial</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm transition-colors',
            activeFilter === 'Partial Payment' ? 'bg-amber-600 text-white' : 'bg-amber-50 text-amber-600']">
            <Hourglass class="w-4 h-4" />
          </div>
        </div>
        <p :class="['text-2xl font-bold mt-2', activeFilter === 'Partial Payment' ? 'text-amber-700' : 'text-slate-900']">
          {{ billingStore.partialCount }}
        </p>
        <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-1">In progress</p>
      </button>

      <button @click="activeFilter = 'Unpaid'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'Unpaid' ? 'border-red-600 shadow-sm' : 'border-slate-200 hover:border-red-300']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'Unpaid' ? 'text-red-700' : 'text-slate-500']">Pending</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm transition-colors',
            activeFilter === 'Unpaid' ? 'bg-red-600 text-white' : 'bg-red-50 text-red-600']">
            <AlertCircle class="w-4 h-4" />
          </div>
        </div>
        <p :class="['text-2xl font-bold mt-2', activeFilter === 'Unpaid' ? 'text-red-700' : 'text-slate-900']">
          ₹{{ formatNum(billingStore.totalPending) }}
        </p>
        <p class="text-[11px] text-slate-500 dark:text-slate-400 mt-1">{{ billingStore.unpaidCount }} unpaid bills</p>
      </button>
    </div>

    <!-- Filter Indicator -->
    <div v-if="activeFilter !== 'all'" class="flex items-center gap-2 px-3 py-2 bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 rounded-lg">
      <span class="text-xs text-slate-600 dark:text-slate-300">Filtering by:</span>
      <span :class="['px-2 py-0.5 rounded text-xs font-semibold',
        activeFilter === 'Paid' ? 'bg-emerald-100 dark:bg-emerald-950/50 text-emerald-700 dark:text-emerald-300' :
        activeFilter === 'Partial Payment' ? 'bg-amber-100 dark:bg-amber-950/50 text-amber-700 dark:text-amber-300' :
        'bg-red-100 dark:bg-red-950/50 text-red-700 dark:text-red-300']">
        {{ activeFilter }}
      </span>
      <button @click="activeFilter = 'all'" class="ml-auto text-xs text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 font-medium">
        Clear filter ✕
      </button>
    </div>

    <!-- Bills List -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg overflow-hidden">
      <div class="px-4 py-3 border-b border-slate-200 dark:border-slate-700 flex justify-between items-center">
        <div class="flex items-center gap-2">
          <h3 class="font-bold text-slate-900 dark:text-slate-100 text-sm">
            {{ activeFilter === 'all' ? 'All' : activeFilter }} Bills
          </h3>
          <span class="bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 text-[10px] px-2 py-0.5 rounded-full font-bold">
            {{ filteredBills.length }}
          </span>
        </div>
        <div class="relative">
          <input v-model="search" type="text" placeholder="Search bills..." 
            class="pl-8 pr-3 py-1.5 text-xs border border-slate-300 dark:border-slate-700 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500 w-56 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100" />
          <SearchIcon class="w-3.5 h-3.5 absolute left-2.5 top-1/2 -translate-y-1/2 text-slate-400" />
        </div>
      </div>

      <div v-if="billingStore.loading" class="p-12 text-center">
        <div class="w-6 h-6 border-2 border-slate-300 border-t-slate-700 rounded-full animate-spin mx-auto"></div>
      </div>

      <div v-else-if="filteredBills.length === 0" class="p-12 text-center">
        <Receipt class="w-10 h-10 mx-auto mb-2 text-slate-300 dark:text-slate-600" />
        <p class="text-sm font-semibold text-slate-700 dark:text-slate-200">No bills found</p>
        <p class="text-xs text-slate-500 dark:text-slate-400 mt-1">Generate bills from completed encounters</p>
      </div>

      <div v-else class="divide-y divide-slate-100 dark:divide-slate-800">
        <div v-for="bill in filteredBills" :key="bill.name">
          <!-- Main Bill Row - Clickable -->
          <div @click="toggleExpand(bill.name)" 
            :class="['px-4 py-3 transition-colors cursor-pointer',
              expandedBills.has(bill.name) ? 'bg-blue-50' : 'hover:bg-slate-50']">
            <div class="flex items-center justify-between gap-3">
              <!-- Left: Patient Info -->
              <div class="flex items-center gap-3 flex-1 min-w-0">
                <div class="w-9 h-9 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-md flex items-center justify-center text-white text-xs font-bold flex-shrink-0">
                  {{ bill.patient_name?.[0] }}
                </div>
                
                <div class="min-w-0 flex-1">
                  <div class="flex items-center gap-2">
                    <p class="font-semibold text-slate-900 dark:text-slate-100 text-sm truncate">{{ bill.patient_name }}</p>
                    <span class="text-[10px] text-slate-400 dark:text-slate-500 font-mono">{{ bill.name }}</span>
                  </div>
                  <div class="flex items-center gap-2 text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">
                    <span>{{ formatDate(bill.billing_date) }}</span>
                    <span v-if="bill.doctor_name">• {{ bill.doctor_name }}</span>
                  </div>
                </div>
              </div>

              <!-- Right: Total Amount + Status + Pay -->
              <div class="flex items-center gap-4">
                <div class="text-right">
                  <p class="text-[10px] text-slate-500 dark:text-slate-400 uppercase tracking-wider font-semibold">Total</p>
                  <p class="font-bold text-slate-900 dark:text-slate-100 text-base">₹{{ formatNum(bill.total_amount) }}</p>
                </div>
                
                <div class="text-right">
                  <p class="text-[10px] text-slate-500 dark:text-slate-400 uppercase tracking-wider font-semibold">Pending</p>
                  <p :class="['font-bold text-base', bill.pending_amount > 0 ? 'text-red-600 dark:text-red-400' : 'text-emerald-600 dark:text-emerald-400']">
                    ₹{{ formatNum(bill.pending_amount) }}
                  </p>
                </div>
                
                <StatusBadge :status="bill.payment_status" />
                
                <button @click.stop="printBill(bill)" 
                  class="px-2.5 py-1.5 text-xs font-semibold text-slate-700 dark:text-slate-200 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 rounded-md transition-colors inline-flex items-center"
                  title="Print Bill">
                  <Printer class="w-3.5 h-3.5" />
                </button>
                <button v-if="bill.payment_status !== 'Paid'" 
                  @click.stop="openPayment(bill)" 
                  class="px-3 py-1.5 text-xs font-semibold text-white bg-emerald-600 hover:bg-emerald-700 rounded-md transition-colors inline-flex items-center gap-1">
                  <IndianRupee class="w-3.5 h-3.5" /> Pay
                </button>
              </div>
            </div>
          </div>

          <!-- Expanded Breakdown (Animated) -->
          <transition
            enter-active-class="transition-all duration-200 ease-out"
            enter-from-class="opacity-0 max-h-0"
            enter-to-class="opacity-100 max-h-96"
            leave-active-class="transition-all duration-150 ease-in"
            leave-from-class="opacity-100 max-h-96"
            leave-to-class="opacity-0 max-h-0"
          >
            <div v-if="expandedBills.has(bill.name)" 
              class="bg-gradient-to-br from-slate-50 to-blue-50 dark:from-slate-800/60 dark:to-blue-950/30 border-t border-slate-200 dark:border-slate-700 overflow-hidden">
              <div class="px-4 py-4">
                <div class="flex items-center gap-2 mb-3">
                  <span class="text-[11px] font-bold text-slate-600 dark:text-slate-300 uppercase tracking-wider">Bill Breakdown</span>
                  <div class="flex-1 h-px bg-slate-200 dark:bg-slate-700"></div>
                </div>

                <div class="grid grid-cols-4 gap-3 mb-3">
                  <!-- Consultation -->
                  <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-md p-3">
                    <div class="flex items-center gap-2 mb-1">
                      <div class="w-7 h-7 bg-blue-50 dark:bg-blue-950/50 rounded flex items-center justify-center text-blue-600 dark:text-blue-400"><Stethoscope class="w-4 h-4" /></div>
                      <p class="text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">Consult</p>
                    </div>
                    <p class="text-sm font-bold text-slate-900 dark:text-slate-100">₹{{ formatNum(bill.consultation_fee) }}</p>
                  </div>

                  <!-- Medicine -->
                  <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-md p-3">
                    <div class="flex items-center gap-2 mb-1">
                      <div class="w-7 h-7 bg-purple-50 dark:bg-purple-950/50 rounded flex items-center justify-center text-purple-600 dark:text-purple-400"><Pill class="w-4 h-4" /></div>
                      <p class="text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">Medicine</p>
                    </div>
                    <p class="text-sm font-bold text-purple-600 dark:text-purple-400">₹{{ formatNum(bill.medicine_charges) }}</p>
                  </div>

                  <!-- Lab -->
                  <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-md p-3">
                    <div class="flex items-center gap-2 mb-1">
                      <div class="w-7 h-7 bg-orange-50 dark:bg-orange-950/50 rounded flex items-center justify-center text-orange-600 dark:text-orange-400"><Beaker class="w-4 h-4" /></div>
                      <p class="text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">Lab Tests</p>
                    </div>
                    <p class="text-sm font-bold text-orange-600 dark:text-orange-400">₹{{ formatNum(bill.lab_charges) }}</p>
                  </div>

                  <!-- Other (if any) -->
                  <div v-if="bill.other_charges > 0 || bill.discount > 0" 
                    class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-md p-3">
                    <div class="flex items-center gap-2 mb-1">
                      <div class="w-7 h-7 bg-slate-100 dark:bg-slate-800 rounded flex items-center justify-center text-slate-600 dark:text-slate-300"><ClipboardList class="w-4 h-4" /></div>
                      <p class="text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">Other</p>
                    </div>
                    <p class="text-sm font-bold text-slate-700 dark:text-slate-200">
                      ₹{{ formatNum((bill.other_charges || 0) - (bill.discount || 0)) }}
                    </p>
                    <p v-if="bill.discount > 0" class="text-[10px] text-emerald-600 dark:text-emerald-400 mt-0.5">
                      -₹{{ formatNum(bill.discount) }} discount
                    </p>
                  </div>

                  <!-- Payment Summary if no other charges -->
                  <div v-else class="bg-white dark:bg-slate-900 border border-emerald-200 dark:border-emerald-900/50 rounded-md p-3">
                    <div class="flex items-center gap-2 mb-1">
                      <div class="w-7 h-7 bg-emerald-50 dark:bg-emerald-950/50 rounded flex items-center justify-center text-emerald-600 dark:text-emerald-400"><CheckCircle2 class="w-4 h-4" /></div>
                      <p class="text-[10px] font-bold text-emerald-600 dark:text-emerald-300 uppercase tracking-wider">Paid</p>
                    </div>
                    <p class="text-sm font-bold text-emerald-600 dark:text-emerald-400">₹{{ formatNum(bill.amount_paid) }}</p>
                  </div>
                </div>

                <!-- Payment Progress + Details Link -->
                <div class="flex items-center gap-4 pt-3 border-t border-slate-200 dark:border-slate-700">
                  <!-- Progress Bar -->
                  <div class="flex-1">
                    <div class="flex justify-between text-[10px] mb-1">
                      <span class="text-slate-600 dark:text-slate-300">Paid: <strong class="text-emerald-600 dark:text-emerald-400">₹{{ formatNum(bill.amount_paid) }}</strong></span>
                      <span class="text-slate-600 dark:text-slate-300">{{ getProgress(bill) }}% collected</span>
                    </div>
                    <div class="h-1.5 bg-slate-200 dark:bg-slate-700 rounded-full overflow-hidden">
                      <div class="h-full bg-gradient-to-r from-emerald-400 to-emerald-500 transition-all duration-500"
                        :style="{ width: `${getProgress(bill)}%` }"></div>
                    </div>
                  </div>

                  <!-- Payment History Count -->
                  <div v-if="bill.payments?.length" class="flex items-center gap-1.5 px-3 py-1.5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-md">
                    <CreditCard class="w-3.5 h-3.5 text-slate-500" />
                    <span class="text-[11px] text-slate-700 dark:text-slate-200 font-semibold">
                      {{ bill.payments.length }} payment{{ bill.payments.length > 1 ? 's' : '' }}
                    </span>
                  </div>

                  <!-- View Full Details -->
                  <button @click="viewBill(bill)" 
                    class="px-3 py-1.5 text-[11px] font-semibold text-slate-700 dark:text-slate-200 bg-white dark:bg-slate-900 border border-slate-300 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-800/60 rounded-md transition-colors flex items-center gap-1">
                    View Full Details
                    <span>→</span>
                  </button>
                </div>

                <!-- Payment History Inline -->
                <div v-if="bill.payments?.length" class="mt-3 pt-3 border-t border-slate-200 dark:border-slate-700">
                  <p class="text-[11px] font-bold text-slate-600 dark:text-slate-300 uppercase tracking-wider mb-2 inline-flex items-center gap-1.5"><CreditCard class="w-3.5 h-3.5" /> Recent Payments</p>
                  <div class="grid grid-cols-2 gap-2">
                    <div v-for="(pay, i) in bill.payments.slice(0, 4)" :key="i" 
                      class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-md px-3 py-2 flex items-center justify-between text-xs">
                      <div class="flex items-center gap-2">
                        <component :is="getPaymentIconComponent(pay.mode)" class="w-4 h-4 text-slate-500" />
                        <div>
                          <p class="font-semibold text-slate-800 dark:text-slate-100">{{ pay.mode }}</p>
                          <p class="text-[10px] text-slate-500 dark:text-slate-400">{{ formatDate(pay.payment_date) }}</p>
                        </div>
                      </div>
                      <p class="font-bold text-emerald-600 dark:text-emerald-400">+₹{{ formatNum(pay.amount) }}</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </transition>
        </div>
      </div>
    </div>

    <!-- Unbilled Encounters Modal -->
    <Modal :show="showUnbilled" title="Generate Bill from Encounter" size="xl" @close="showUnbilled = false">
      <div v-if="billingStore.unbilledEncounters.length === 0" class="text-center py-8">
        <CheckCircle2 class="w-12 h-12 mx-auto mb-3 text-emerald-500" />
        <p class="font-semibold text-slate-800">No unbilled encounters</p>
        <p class="text-sm text-slate-500 mt-1">All completed encounters have bills generated</p>
      </div>

      <div v-else class="space-y-2 max-h-96 overflow-y-auto">
        <div v-for="enc in billingStore.unbilledEncounters" :key="enc.name"
          class="border border-slate-200 rounded-lg p-3 hover:border-slate-400 transition-colors">
          <div class="flex items-center justify-between">
            <div class="flex-1">
              <div class="flex items-center gap-2 mb-1">
                <p class="font-semibold text-slate-900 text-sm">{{ enc.patient_full_name }}</p>
                <span class="text-[10px] text-slate-400 font-mono">{{ enc.name }}</span>
              </div>
              <div class="flex items-center gap-3 text-[11px] text-slate-600">
                <span>{{ formatDate(enc.encounter_date) }}</span>
                <span>• {{ enc.doctor_name }}</span>
                <span v-if="enc.diagnosis">• {{ enc.diagnosis }}</span>
              </div>
              <div class="flex items-center gap-4 mt-2 text-[11px]">
                <span class="text-slate-500">
                  Consult: 
                  <strong v-if="enc.is_followup" class="text-emerald-600">₹0 (Follow-up)</strong>
                  <strong v-else class="text-slate-700">₹{{ enc.consultation_fee }}</strong>
                </span>
                <span class="text-slate-500">Medicine: <strong class="text-purple-600">₹{{ enc.medicine_charges }}</strong></span>
                <span class="text-slate-500">Lab: <strong class="text-orange-600">₹{{ enc.lab_charges }}</strong></span>
                <span v-if="enc.is_followup" class="px-1.5 py-0.5 bg-emerald-100 text-emerald-700 rounded text-[9px] font-bold">
                  Follow-up · Fee Waived
                </span>
              </div>
            </div>
            <div class="ml-4 text-right">
              <p class="text-[10px] text-slate-500 uppercase tracking-wider">Estimated Total</p>
              <p class="text-lg font-bold text-slate-900 mt-0.5">₹{{ formatNum(enc.estimated_total) }}</p>
              <button @click="generateBill(enc)" :disabled="generating === enc.name"
                class="mt-2 px-3 py-1.5 text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800 rounded-md disabled:opacity-50">
                {{ generating === enc.name ? 'Generating...' : 'Generate Bill' }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </Modal>

    <!-- Payment Modal -->
    <Modal :show="showPayment" title="Record Payment" size="sm" @close="showPayment = false">
      <div v-if="selectedBill" class="space-y-4">
        <div class="bg-slate-50 border border-slate-200 rounded-lg p-3">
          <p class="text-[10px] text-slate-500 uppercase tracking-wider font-bold">Patient</p>
          <p class="font-semibold text-slate-900 text-sm mt-0.5">{{ selectedBill.patient_name }}</p>
          <p class="text-[10px] text-slate-400 mt-0.5">{{ selectedBill.name }}</p>
        </div>

        <div class="grid grid-cols-3 gap-2">
          <div class="text-center p-2 bg-slate-50 rounded">
            <p class="text-[9px] text-slate-500 uppercase">Total</p>
            <p class="font-bold text-slate-900 text-sm">₹{{ formatNum(selectedBill.total_amount) }}</p>
          </div>
          <div class="text-center p-2 bg-emerald-50 rounded">
            <p class="text-[9px] text-emerald-600 uppercase">Paid</p>
            <p class="font-bold text-emerald-700 text-sm">₹{{ formatNum(selectedBill.amount_paid) }}</p>
          </div>
          <div class="text-center p-2 bg-red-50 rounded">
            <p class="text-[9px] text-red-600 uppercase">Pending</p>
            <p class="font-bold text-red-700 text-sm">₹{{ formatNum(selectedBill.pending_amount) }}</p>
          </div>
        </div>

        <form @submit.prevent="recordPayment" class="space-y-3">
          <div>
            <label class="block text-[11px] font-bold text-slate-600 mb-1 uppercase tracking-wider">Amount *</label>
            <input v-model.number="payment.amount" type="number" required min="0.01" 
              :max="selectedBill.pending_amount" step="0.01" 
              class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-emerald-500" />
            <button type="button" @click="payment.amount = selectedBill.pending_amount" 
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
              class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-emerald-500" 
              placeholder="Optional notes..." />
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
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useBillingStore } from '@/stores'
import StatusBadge from '@/components/common/StatusBadge.vue'
import Modal from '@/components/common/Modal.vue'

// ─── Lucide icons (Phase 1.7) ───
import {
  Wallet,            // TOTAL REVENUE
  CheckCircle2,      // COLLECTED
  Hourglass,         // PARTIAL
  AlertCircle,       // PENDING
  ClipboardList,     // "Generate from Encounter"
  Printer,           // Print bill button
  IndianRupee,       // Pay button
  Receipt,           // empty state / generic bill
  Banknote, CreditCard, Smartphone, FileSignature, Shield,  // payment-mode icons
  Search as SearchIcon,
  Stethoscope, Pill, Beaker,        // BILL BREAKDOWN icons
} from 'lucide-vue-next'

// Maps payment mode → Lucide component
const PAYMENT_MODE_ICONS = {
  'Cash':            Banknote,
  'Card':            CreditCard,
  'Online Transfer': Smartphone,
  'Cheque':          FileSignature,
  'Insurance':       Shield,
}
const getPaymentIconComponent = (mode) => PAYMENT_MODE_ICONS[mode] || Banknote
import dayjs from 'dayjs'

const router = useRouter()
const billingStore = useBillingStore()

const activeFilter = ref('all')
const search = ref('')
const showUnbilled = ref(false)
const showPayment = ref(false)
const selectedBill = ref(null)
const submitting = ref(false)
const generating = ref(null)
const expandedBills = ref(new Set())

const payment = ref({ amount: 0, mode: '', remarks: '' })

const filteredBills = computed(() => {
  let bills = billingStore.list
  if (activeFilter.value !== 'all') {
    bills = bills.filter(b => b.payment_status === activeFilter.value)
  }
  if (search.value) {
    const q = search.value.toLowerCase()
    bills = bills.filter(b => 
      (b.patient_name || '').toLowerCase().includes(q) ||
      (b.name || '').toLowerCase().includes(q) ||
      (b.doctor_name || '').toLowerCase().includes(q)
    )
  }
  return bills
})

const formatNum = (n) => Number(n || 0).toLocaleString('en-IN')
const formatDate = (d) => dayjs(d).format('DD MMM YYYY')

const toggleExpand = (billName) => {
  if (expandedBills.value.has(billName)) {
    expandedBills.value.delete(billName)
  } else {
    expandedBills.value.add(billName)
  }
  // Force reactivity
  expandedBills.value = new Set(expandedBills.value)
}

const getProgress = (bill) => {
  if (!bill.total_amount) return 0
  return Math.round((bill.amount_paid / bill.total_amount) * 100)
}

const getPaymentIcon = (mode) => ({
  'Cash': '💵',
  'Card': '💳',
  'Online Transfer': '📱',
  'Cheque': '📝',
  'Insurance': '🛡️',
}[mode] || '💰')

const viewBill = (bill) => router.push(`/billing/${bill.name}`)

const printBill = (bill) => {
  const printUrl = `http://hospital.local:8001/printview?doctype=Billing&name=${bill.name}&format=Hospital%20Bill%20A2B&no_letterhead=1&trigger_print=1`
  window.open(printUrl, '_blank', 'width=1000,height=800')
}

const openPayment = (bill) => {
  selectedBill.value = bill
  payment.value = { amount: bill.pending_amount, mode: '', remarks: '' }
  showPayment.value = true
}

const recordPayment = async () => {
  submitting.value = true
  try {
    const res = await billingStore.addPayment({
      billing: selectedBill.value.name,
      ...payment.value,
    })
    if (res?.success) {
      showPayment.value = false
      selectedBill.value = null
    }
  } finally { submitting.value = false }
}

const generateBill = async (enc) => {
  generating.value = enc.name
  try {
    const res = await billingStore.generateBill(enc.name)
    if (res?.success) {
      showUnbilled.value = false
    }
  } finally { generating.value = null }
}

onMounted(async () => {
  await Promise.all([
    billingStore.fetchAll(),
    billingStore.fetchUnbilled(),
    billingStore.fetchStats(),
  ])
})
</script>
