<template>
  <div class="space-y-6 fade-in">
    <!-- Header -->
    <div class="flex justify-between items-end pb-4 border-b border-slate-200">
      <div>
        <h2 class="text-xl font-bold text-slate-900 tracking-tight">Medicine Inventory</h2>
        <p class="text-sm text-slate-500 mt-0.5">Manage stock levels and restock medicines</p>
      </div>
      <div class="flex gap-2">
        <button @click="showLowStockOnly = !showLowStockOnly" 
          :class="['px-3 py-1.5 text-xs font-semibold rounded-md transition-colors border',
            showLowStockOnly 
              ? 'bg-orange-50 border-orange-300 text-orange-700' 
              : 'bg-white border-slate-200 text-slate-600 hover:bg-slate-50']">
          ⚠️ {{ showLowStockOnly ? 'Showing Low Stock' : 'Show Low Stock' }}
        </button>
        <button @click="showCreate = true" 
          class="px-3.5 py-1.5 text-xs font-semibold bg-slate-900 text-white rounded-md hover:bg-slate-800 transition-colors flex items-center gap-1.5">
          <span>+</span> Add Medicine
        </button>
      </div>
    </div>

    <!-- Interactive Filter Cards -->
    <div class="grid grid-cols-4 gap-3">
      <!-- Total -->
      <button @click="activeFilter = 'all'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'all' 
            ? 'border-slate-900 shadow-sm' 
            : 'border-slate-200 hover:border-slate-400']">
        <div class="flex items-center justify-between mb-1">
          <p class="text-[11px] font-bold text-slate-500 uppercase tracking-wider">Total</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm transition-colors',
            activeFilter === 'all' ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-600']">
            <Pill class="w-4 h-4" />
          </div>
        </div>
        <p :class="['text-3xl font-bold mt-2',
          activeFilter === 'all' ? 'text-slate-900' : 'text-slate-700']">
          {{ medicineStore.list.length }}
        </p>
        <p class="text-[11px] text-slate-500 mt-1">All medicines</p>
      </button>

      <!-- In Stock -->
      <button @click="activeFilter = 'inStock'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'inStock' 
            ? 'border-emerald-600 shadow-sm' 
            : 'border-slate-200 hover:border-emerald-300']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'inStock' ? 'text-emerald-700' : 'text-slate-500']">In Stock</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm transition-colors',
            activeFilter === 'inStock' ? 'bg-emerald-600 text-white' : 'bg-emerald-50 text-emerald-600']">
            ✓
          </div>
        </div>
        <p :class="['text-3xl font-bold mt-2',
          activeFilter === 'inStock' ? 'text-emerald-700' : 'text-slate-700']">
          {{ inStock }}
        </p>
        <p class="text-[11px] text-slate-500 mt-1">Well stocked</p>
      </button>

      <!-- Low Stock -->
      <button @click="activeFilter = 'lowStock'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'lowStock' 
            ? 'border-amber-600 shadow-sm' 
            : 'border-slate-200 hover:border-amber-300']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'lowStock' ? 'text-amber-700' : 'text-slate-500']">Low Stock</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm transition-colors',
            activeFilter === 'lowStock' ? 'bg-amber-600 text-white' : 'bg-amber-50 text-amber-600']">
            <AlertTriangle class="w-4 h-4" />
          </div>
        </div>
        <p :class="['text-3xl font-bold mt-2',
          activeFilter === 'lowStock' ? 'text-amber-700' : 'text-slate-700']">
          {{ lowStockCount }}
        </p>
        <p class="text-[11px] text-slate-500 mt-1">Needs reorder</p>
      </button>

      <!-- Out of Stock -->
      <button @click="activeFilter = 'outOfStock'"
        :class="['bg-white border rounded-lg p-4 text-left transition-all',
          activeFilter === 'outOfStock' 
            ? 'border-red-600 shadow-sm' 
            : 'border-slate-200 hover:border-red-300']">
        <div class="flex items-center justify-between mb-1">
          <p :class="['text-[11px] font-bold uppercase tracking-wider',
            activeFilter === 'outOfStock' ? 'text-red-700' : 'text-slate-500']">Out of Stock</p>
          <div :class="['w-8 h-8 rounded-md flex items-center justify-center text-sm transition-colors',
            activeFilter === 'outOfStock' ? 'bg-red-600 text-white' : 'bg-red-50 text-red-600']">
            <AlertOctagon class="w-4 h-4" />
          </div>
        </div>
        <p :class="['text-3xl font-bold mt-2',
          activeFilter === 'outOfStock' ? 'text-red-700' : 'text-slate-700']">
          {{ outOfStock }}
        </p>
        <p class="text-[11px] text-slate-500 mt-1">Critical</p>
      </button>
    </div>

    <!-- Active Filter Indicator -->
    <div v-if="activeFilter !== 'all'" class="flex items-center gap-2 px-3 py-2 bg-slate-50 border border-slate-200 rounded-lg">
      <span class="text-xs text-slate-600">Filtering by:</span>
      <span :class="['px-2 py-0.5 rounded text-xs font-semibold',
        activeFilter === 'inStock' ? 'bg-emerald-100 text-emerald-700' :
        activeFilter === 'lowStock' ? 'bg-amber-100 text-amber-700' :
        'bg-red-100 text-red-700']">
        {{ filterLabel }}
      </span>
      <button @click="activeFilter = 'all'" class="ml-auto text-xs text-slate-500 hover:text-slate-700 font-medium">
        Clear filter ✕
      </button>
    </div>

    <!-- Low Stock Alert Banner -->
    <div v-if="lowStockMedicines.length > 0 && activeFilter === 'all'" 
      class="bg-gradient-to-r from-amber-50 to-orange-50 dark:from-amber-950/40 dark:to-orange-950/30 border border-amber-200 dark:border-amber-900/50 rounded-lg p-3 flex items-center justify-between">
      <div class="flex items-center gap-3">
        <div class="w-9 h-9 bg-amber-100 dark:bg-amber-900/50 rounded-md flex items-center justify-center text-amber-700 dark:text-amber-300"><AlertTriangle class="w-5 h-5" /></div>
        <div>
          <p class="text-sm font-bold text-amber-900 dark:text-amber-200">Low Stock Alert</p>
          <p class="text-xs text-amber-700 dark:text-amber-300">{{ lowStockMedicines.length }} medicines need restocking soon</p>
        </div>
      </div>
      <button @click="openBulkRestock" 
        class="px-3 py-1.5 text-xs font-semibold text-white bg-amber-600 hover:bg-amber-700 rounded-md transition-colors inline-flex items-center gap-1.5">
        <PackagePlus class="w-4 h-4" /> Bulk Restock
      </button>
    </div>

    <!-- Medicines Table -->
    <div class="bg-white border border-slate-200 rounded-lg overflow-hidden">
      <div class="px-4 py-3 border-b border-slate-200 flex justify-between items-center">
        <div class="flex items-center gap-2">
          <h3 class="font-bold text-slate-900 text-sm">
            {{ activeFilter === 'all' ? 'All' : filterLabel }} Medicines
          </h3>
          <span class="bg-slate-100 text-slate-600 text-[10px] px-2 py-0.5 rounded-full font-bold">
            {{ filteredMedicines.length }}
          </span>
        </div>
        <div class="relative">
          <input v-model="search" type="text" placeholder="Search medicines..." 
            class="pl-8 pr-3 py-1.5 text-xs border border-slate-300 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500 w-56" />
          <SearchIcon class="w-3.5 h-3.5 absolute left-2.5 top-1/2 -translate-y-1/2 text-slate-400" />
        </div>
      </div>

      <div v-if="medicineStore.loading" class="p-12 text-center">
        <div class="w-6 h-6 border-2 border-slate-300 border-t-slate-700 rounded-full animate-spin mx-auto"></div>
      </div>

      <div v-else-if="filteredMedicines.length === 0" class="p-12 text-center">
        <Pill class="w-10 h-10 mx-auto mb-2 text-slate-300 dark:text-slate-600" />
        <p class="text-sm font-semibold text-slate-700">No medicines found</p>
      </div>

      <div v-else class="overflow-x-auto">
        <table class="w-full">
          <thead class="bg-slate-50 border-b border-slate-200">
            <tr>
              <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Medicine</th>
              <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Type</th>
              <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Manufacturer</th>
              <th class="text-right px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Price</th>
              <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Stock</th>
              <th class="text-center px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Reorder</th>
              <th class="text-left px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Status</th>
              <th class="text-right px-4 py-3 text-[11px] font-bold text-slate-500 uppercase tracking-wider">Actions</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100">
            <tr v-for="med in filteredMedicines" :key="med.name" class="hover:bg-slate-50 transition-colors">
              <td class="px-4 py-3">
                <div class="flex items-center gap-3">
                  <div :class="['w-9 h-9 rounded-md flex items-center justify-center flex-shrink-0', getTypeStyle(med.medicine_type).bg]">
                    <component :is="getTypeIconComponent(med.medicine_type)" class="w-4 h-4 text-slate-700 dark:text-slate-200" />
                  </div>
                  <span class="font-semibold text-slate-900 text-sm">{{ med.medicine_name }}</span>
                </div>
              </td>
              <td class="px-4 py-3">
                <span :class="['px-2 py-0.5 rounded text-[10px] font-semibold', getTypeStyle(med.medicine_type).badge]">
                  {{ med.medicine_type }}
                </span>
              </td>
              <td class="px-4 py-3 text-sm text-slate-600">{{ med.manufacturer || '—' }}</td>
              <td class="px-4 py-3 text-right">
                <span class="font-semibold text-slate-800 text-sm">₹{{ med.unit_price }}</span>
              </td>
              <td class="px-4 py-3">
                <div class="flex items-center gap-2">
                  <span :class="['font-bold text-sm w-12 text-right', getStockColor(med)]">{{ med.stock_quantity }}</span>
                  <div class="w-20 bg-slate-200 rounded-full h-1.5">
                    <div :class="['h-1.5 rounded-full transition-all', getStockBarColor(med)]" 
                      :style="{ width: getStockPercent(med) + '%' }"></div>
                  </div>
                </div>
              </td>
              <td class="px-4 py-3 text-center text-xs text-slate-500">{{ med.reorder_level }}</td>
              <td class="px-4 py-3">
                <StatusBadge :status="getStockStatus(med)" />
              </td>
              <td class="px-4 py-3 text-right">
                <div class="flex items-center justify-end gap-1.5">
                  <button @click="openRestock(med)" 
                    :class="['px-2.5 py-1 text-[11px] font-semibold rounded transition-colors flex items-center gap-1',
                      med.low_stock 
                        ? 'bg-amber-600 hover:bg-amber-700 text-white' 
                        : 'bg-blue-50 hover:bg-blue-100 text-blue-700']">
                    <Package class="w-3.5 h-3.5" /> Restock
                  </button>
                  <button @click="openDeduct(med)" 
                    :disabled="med.stock_quantity === 0"
                    class="px-2.5 py-1 text-[11px] font-semibold text-slate-700 bg-slate-100 hover:bg-slate-200 rounded transition-colors disabled:opacity-40 disabled:cursor-not-allowed inline-flex items-center gap-1">
                    <MinusCircle class="w-3.5 h-3.5" /> Deduct
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- ============ RESTOCK MODAL ============ -->
    <Modal :show="showRestock" :title="`Restock ${selectedMed?.medicine_name || ''}`" size="md" @close="closeRestock">
      <div v-if="selectedMed" class="space-y-4">
        <!-- Medicine Info Card -->
        <div class="bg-slate-50 border border-slate-200 rounded-lg p-3">
          <div class="flex items-center gap-3">
            <div :class="['w-11 h-11 rounded-md flex items-center justify-center', getTypeStyle(selectedMed.medicine_type).bg]">
              <component :is="getTypeIconComponent(selectedMed.medicine_type)" class="w-5 h-5 text-slate-700 dark:text-slate-200" />
            </div>
            <div class="flex-1">
              <h3 class="font-bold text-slate-900 text-sm">{{ selectedMed.medicine_name }}</h3>
              <p class="text-[11px] text-slate-500">{{ selectedMed.medicine_type }} • {{ selectedMed.manufacturer }}</p>
            </div>
          </div>
          <div class="grid grid-cols-3 gap-2 mt-3 pt-3 border-t border-slate-200">
            <div class="text-center">
              <p class="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Current Stock</p>
              <p :class="['text-lg font-bold mt-0.5', getStockColor(selectedMed)]">{{ selectedMed.stock_quantity }}</p>
            </div>
            <div class="text-center">
              <p class="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Reorder Level</p>
              <p class="text-lg font-bold text-slate-700 mt-0.5">{{ selectedMed.reorder_level }}</p>
            </div>
            <div class="text-center">
              <p class="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Unit Price</p>
              <p class="text-lg font-bold text-blue-600 mt-0.5">₹{{ selectedMed.unit_price }}</p>
            </div>
          </div>
        </div>

        <!-- Quick Restock Buttons -->
        <div>
          <label class="block text-[11px] font-bold text-slate-600 mb-2 uppercase tracking-wider inline-flex items-center gap-1"><Zap class="w-3 h-3" /> Quick Restock</label>
          <div class="grid grid-cols-4 gap-2">
            <button v-for="qty in quickQuantities" :key="qty" 
              @click="restockForm.quantity = qty"
              :class="['py-2 rounded-md text-xs font-bold border transition-all',
                restockForm.quantity === qty 
                  ? 'border-blue-500 bg-blue-50 text-blue-700' 
                  : 'border-slate-200 text-slate-700 hover:border-blue-300 hover:bg-blue-50']">
              +{{ qty }}
            </button>
          </div>
        </div>

        <!-- Custom Quantity -->
        <div>
          <label class="block text-[11px] font-bold text-slate-600 mb-2 uppercase tracking-wider">Custom Quantity *</label>
          <div class="flex items-center gap-2">
            <button type="button" @click="restockForm.quantity = Math.max(1, restockForm.quantity - 10)" 
              class="w-9 h-9 rounded-md bg-slate-100 hover:bg-slate-200 font-bold text-slate-700">−</button>
            <input v-model.number="restockForm.quantity" type="number" min="1" required 
              class="flex-1 px-3 py-2 text-center text-base font-bold border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500" />
            <button type="button" @click="restockForm.quantity = restockForm.quantity + 10" 
              class="w-9 h-9 rounded-md bg-slate-100 hover:bg-slate-200 font-bold text-slate-700">+</button>
          </div>
        </div>

        <!-- Preview -->
        <div class="bg-emerald-50 border border-emerald-200 rounded-md p-3">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-[10px] text-emerald-700 uppercase font-bold tracking-wider">New Stock After Restock</p>
              <p class="text-lg font-bold text-emerald-700 mt-0.5">
                {{ selectedMed.stock_quantity }} + {{ restockForm.quantity || 0 }} = 
                <span class="text-xl">{{ selectedMed.stock_quantity + (restockForm.quantity || 0) }}</span>
              </p>
            </div>
            <div class="text-right">
              <p class="text-[10px] text-emerald-700 uppercase font-bold tracking-wider">Total Cost</p>
              <p class="text-lg font-bold text-emerald-700 mt-0.5">
                ₹{{ ((restockForm.quantity || 0) * selectedMed.unit_price).toLocaleString() }}
              </p>
            </div>
          </div>
        </div>

        <!-- Notes -->
        <div>
          <label class="block text-[11px] font-bold text-slate-600 mb-1.5 uppercase tracking-wider">Notes (Optional)</label>
          <textarea v-model="restockForm.notes" rows="2" 
            class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none" 
            placeholder="e.g., Received from XYZ Pharma, Batch #1234..." />
        </div>

        <div class="flex justify-end gap-2 pt-3 border-t border-slate-200">
          <button @click="closeRestock" 
            class="px-4 py-2 text-xs font-semibold text-slate-700 border border-slate-300 rounded-md hover:bg-slate-50">
            Cancel
          </button>
          <button @click="submitRestock" :disabled="submitting || !restockForm.quantity" 
            class="px-4 py-2 text-xs font-semibold text-white bg-emerald-600 hover:bg-emerald-700 rounded-md disabled:opacity-50 inline-flex items-center gap-1.5">
            <template v-if="submitting">Restocking...</template><template v-else><Package class="w-3.5 h-3.5" />Restock {{ restockForm.quantity || 0 }} Units</template>
          </button>
        </div>
      </div>
    </Modal>

    <!-- ============ DEDUCT MODAL ============ -->
    <Modal :show="showDeduct" :title="`Deduct Stock - ${selectedMed?.medicine_name || ''}`" size="sm" @close="closeDeduct">
      <div v-if="selectedMed" class="space-y-4">
        <div class="bg-amber-50 border border-amber-200 rounded-md p-3 text-xs text-amber-800 flex items-start gap-2">
          <AlertTriangle class="w-4 h-4 flex-shrink-0 mt-0.5" />
          <span>Use this to manually reduce stock for damaged, expired, or lost items</span>
        </div>
        
        <div class="bg-slate-50 border border-slate-200 rounded-lg p-3">
          <p class="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Current Stock</p>
          <p class="text-2xl font-bold text-slate-900 mt-1">{{ selectedMed.stock_quantity }}</p>
        </div>

        <div>
          <label class="block text-[11px] font-bold text-slate-600 mb-1.5 uppercase tracking-wider">Quantity to Deduct *</label>
          <input v-model.number="deductForm.quantity" type="number" min="1" :max="selectedMed.stock_quantity" required 
            class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-red-500" />
        </div>

        <div>
          <label class="block text-[11px] font-bold text-slate-600 mb-1.5 uppercase tracking-wider">Reason</label>
          <select v-model="deductForm.reason" 
            class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-red-500">
            <option value="">Select reason</option>
            <option>Damaged</option>
            <option>Expired</option>
            <option>Lost</option>
            <option>Other</option>
          </select>
        </div>

        <div class="flex justify-end gap-2 pt-3 border-t border-slate-200">
          <button @click="closeDeduct" 
            class="px-4 py-2 text-xs font-semibold text-slate-700 border border-slate-300 rounded-md hover:bg-slate-50">
            Cancel
          </button>
          <button @click="submitDeduct" :disabled="submitting" 
            class="px-4 py-2 text-xs font-semibold text-white bg-red-600 hover:bg-red-700 rounded-md disabled:opacity-50">
            Deduct {{ deductForm.quantity || 0 }} Units
          </button>
        </div>
      </div>
    </Modal>

    <!-- ============ BULK RESTOCK MODAL ============ -->
    <Modal :show="showBulkRestock" title="Bulk Restock - Low Stock Medicines" size="xl" @close="showBulkRestock = false">
      <div class="space-y-4">
        <div class="bg-blue-50 border border-blue-200 rounded-md p-3 text-xs text-blue-800 flex items-start gap-2">
          <Lightbulb class="w-4 h-4 flex-shrink-0 mt-0.5" />
          <span><strong>Tip:</strong> Click "Auto-Fill Recommended" to set quantities that bring all medicines to 2x reorder level</span>
        </div>

        <div class="space-y-2 max-h-96 overflow-y-auto">
          <div v-for="med in lowStockMedicines" :key="med.name" 
            class="flex items-center gap-3 p-3 bg-slate-50 border border-slate-200 rounded-md">
            <div :class="['w-9 h-9 rounded-md flex items-center justify-center flex-shrink-0', getTypeStyle(med.medicine_type).bg]">
              <component :is="getTypeIconComponent(med.medicine_type)" class="w-4 h-4 text-slate-700 dark:text-slate-200" />
            </div>
            <div class="flex-1 min-w-0">
              <p class="font-semibold text-sm text-slate-800 truncate">{{ med.medicine_name }}</p>
              <p class="text-[11px] text-slate-500">
                Current: <span class="font-bold text-amber-600">{{ med.stock_quantity }}</span> • 
                Reorder: <span class="font-medium">{{ med.reorder_level }}</span>
              </p>
            </div>
            <div class="flex items-center gap-2">
              <input v-model.number="bulkQuantities[med.name]" type="number" min="0" 
                class="w-20 px-2 py-1.5 text-xs border border-slate-300 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500 text-center" 
                :placeholder="(med.reorder_level * 2 - med.stock_quantity).toString()" />
              <span class="text-xs text-slate-500">units</span>
            </div>
            <div class="text-right w-20">
              <p class="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Cost</p>
              <p class="font-bold text-blue-600 text-xs">₹{{ ((bulkQuantities[med.name] || 0) * med.unit_price).toLocaleString() }}</p>
            </div>
          </div>
        </div>

        <div class="bg-blue-50 border border-blue-200 rounded-md p-3 flex justify-between items-center">
          <span class="text-xs font-bold text-blue-800 uppercase tracking-wider">Total Bulk Restock Cost</span>
          <span class="text-lg font-bold text-blue-700">₹{{ totalBulkCost.toLocaleString() }}</span>
        </div>

        <div class="flex justify-end gap-2 pt-3 border-t border-slate-200">
          <button @click="showBulkRestock = false" 
            class="px-4 py-2 text-xs font-semibold text-slate-700 border border-slate-300 rounded-md hover:bg-slate-50">
            Cancel
          </button>
          <button @click="autoFillBulk" 
            class="px-4 py-2 text-xs font-semibold text-slate-700 bg-slate-100 hover:bg-slate-200 rounded-md inline-flex items-center gap-1.5">
            <Zap class="w-3.5 h-3.5" /> Auto-Fill Recommended
          </button>
          <button @click="submitBulkRestock" :disabled="submitting" 
            class="px-4 py-2 text-xs font-semibold text-white bg-emerald-600 hover:bg-emerald-700 rounded-md disabled:opacity-50 inline-flex items-center gap-1.5">
            <template v-if="submitting">Restocking...</template><template v-else><PackagePlus class="w-3.5 h-3.5" />Restock All</template>
          </button>
        </div>
      </div>
    </Modal>

    <!-- ============ ADD MEDICINE MODAL ============ -->
    <Modal :show="showCreate" title="Add New Medicine" size="md" @close="showCreate = false">
      <form @submit.prevent="createMedicine" class="space-y-3">
        <div>
          <label class="block text-[11px] font-bold text-slate-600 mb-1.5 uppercase tracking-wider">Medicine Name *</label>
          <input v-model="form.medicine_name" required 
            class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500" />
        </div>

        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-[11px] font-bold text-slate-600 mb-1.5 uppercase tracking-wider">Type *</label>
            <select v-model="form.medicine_type" required 
              class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
              <option value="">Select</option>
              <option>Tablet</option><option>Capsule</option><option>Syrup</option>
              <option>Injection</option><option>Ointment</option><option>Drops</option><option>Other</option>
            </select>
          </div>
          <div>
            <label class="block text-[11px] font-bold text-slate-600 mb-1.5 uppercase tracking-wider">Manufacturer</label>
            <input v-model="form.manufacturer" 
              class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500" />
          </div>
        </div>

        <div class="grid grid-cols-3 gap-3">
          <div>
            <label class="block text-[11px] font-bold text-slate-600 mb-1.5 uppercase tracking-wider">Unit Price *</label>
            <input v-model.number="form.unit_price" type="number" required min="0" step="0.01" 
              class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500" />
          </div>
          <div>
            <label class="block text-[11px] font-bold text-slate-600 mb-1.5 uppercase tracking-wider">Initial Stock</label>
            <input v-model.number="form.stock_quantity" type="number" min="0" 
              class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500" />
          </div>
          <div>
            <label class="block text-[11px] font-bold text-slate-600 mb-1.5 uppercase tracking-wider">Reorder Level</label>
            <input v-model.number="form.reorder_level" type="number" min="0" 
              class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500" />
          </div>
        </div>

        <div class="flex justify-end gap-2 pt-3 border-t border-slate-200">
          <button type="button" @click="showCreate = false" 
            class="px-4 py-2 text-xs font-semibold text-slate-700 border border-slate-300 rounded-md hover:bg-slate-50">
            Cancel
          </button>
          <button type="submit" 
            class="px-4 py-2 text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800 rounded-md">
            Add Medicine
          </button>
        </div>
      </form>
    </Modal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useMedicineStore } from '@/stores'
import { medicineAPI } from '@/services/api'
import { realtime } from '@/composables/useRealtime'
import { useAuthStore } from '@/stores/auth'
import { useToast } from 'vue-toastification'
import StatusBadge from '@/components/common/StatusBadge.vue'
import Modal from '@/components/common/Modal.vue'

// ─── Lucide icons (Phase 1.6) ───
import {
  Pill, Tablets, FlaskConical, Syringe, Droplets,
  Activity,            // generic "other"
  Package,             // restock
  PackagePlus,         // bulk restock
  MinusCircle,         // deduct
  AlertTriangle,       // low stock / warning
  AlertOctagon,        // out of stock / critical
  CheckCircle2,
  Lightbulb,           // tips
  Zap,                 // quick / auto
  Search as SearchIcon,
} from 'lucide-vue-next'

// Maps medicine type → Lucide component
const TYPE_ICONS = {
  Tablet:    Tablets,
  Capsule:   Pill,
  Syrup:     FlaskConical,
  Injection: Syringe,
  Ointment:  FlaskConical,
  Drops:     Droplets,
  Other:     Activity,
}
const getTypeIconComponent = (type) => TYPE_ICONS[type] || Activity

const medicineStore = useMedicineStore()
const toast = useToast()

const showCreate = ref(false)
const showRestock = ref(false)
const showDeduct = ref(false)
const showBulkRestock = ref(false)
const showLowStockOnly = ref(false)
const submitting = ref(false)
const search = ref('')
const activeFilter = ref('all')
const selectedMed = ref(null)

const form = ref({
  medicine_name: '', medicine_type: '', manufacturer: '',
  unit_price: 0, stock_quantity: 0, reorder_level: 10
})

const restockForm = ref({ quantity: 50, notes: '' })
const deductForm = ref({ quantity: 1, reason: '' })
const bulkQuantities = ref({})

const quickQuantities = [10, 25, 50, 100, 200, 500, 1000, 2000]

// Type styles
const typeStyles = {
  'Tablet': { icon: '💊', bg: 'bg-blue-50', badge: 'bg-blue-100 text-blue-700' },
  'Capsule': { icon: '💊', bg: 'bg-purple-50', badge: 'bg-purple-100 text-purple-700' },
  'Syrup': { icon: '🧴', bg: 'bg-pink-50', badge: 'bg-pink-100 text-pink-700' },
  'Injection': { icon: '💉', bg: 'bg-red-50', badge: 'bg-red-100 text-red-700' },
  'Ointment': { icon: '🧪', bg: 'bg-amber-50', badge: 'bg-amber-100 text-amber-700' },
  'Drops': { icon: '💧', bg: 'bg-cyan-50', badge: 'bg-cyan-100 text-cyan-700' },
  'Other': { icon: '⚕️', bg: 'bg-slate-50', badge: 'bg-slate-100 text-slate-700' },
}

const getTypeStyle = (type) => typeStyles[type] || typeStyles.Other

const filterLabel = computed(() => ({
  inStock: 'In Stock',
  lowStock: 'Low Stock',
  outOfStock: 'Out of Stock',
}[activeFilter.value] || 'All'))

const filteredMedicines = computed(() => {
  let list = medicineStore.list

  if (activeFilter.value === 'inStock') {
    list = list.filter(m => !m.low_stock && m.stock_quantity > 0)
  } else if (activeFilter.value === 'lowStock') {
    list = list.filter(m => m.low_stock && m.stock_quantity > 0)
  } else if (activeFilter.value === 'outOfStock') {
    list = list.filter(m => m.stock_quantity === 0)
  }

  if (showLowStockOnly.value) {
    list = list.filter(m => m.low_stock)
  }

  if (search.value) {
    const q = search.value.toLowerCase()
    list = list.filter(m => 
      m.medicine_name.toLowerCase().includes(q) || 
      (m.manufacturer || '').toLowerCase().includes(q)
    )
  }
  return list
})

const lowStockMedicines = computed(() => 
  medicineStore.list.filter(m => m.low_stock).sort((a, b) => a.stock_quantity - b.stock_quantity)
)

const inStock = computed(() => medicineStore.list.filter(m => !m.low_stock && m.stock_quantity > 0).length)
const lowStockCount = computed(() => medicineStore.list.filter(m => m.low_stock && m.stock_quantity > 0).length)
const outOfStock = computed(() => medicineStore.list.filter(m => m.stock_quantity === 0).length)

const totalBulkCost = computed(() => {
  return lowStockMedicines.value.reduce((sum, med) => {
    const qty = bulkQuantities.value[med.name] || 0
    return sum + (qty * med.unit_price)
  }, 0)
})

const getStockColor = (med) => {
  if (med.stock_quantity === 0) return 'text-red-600'
  if (med.low_stock) return 'text-amber-600'
  return 'text-emerald-600'
}

const getStockBarColor = (med) => {
  if (med.stock_quantity === 0) return 'bg-red-500'
  if (med.low_stock) return 'bg-amber-500'
  return 'bg-emerald-500'
}

const getStockPercent = (med) => {
  const target = med.reorder_level * 3
  if (target === 0) return 0
  return Math.min(100, (med.stock_quantity / target) * 100)
}

const getStockStatus = (med) => {
  if (med.stock_quantity === 0) return 'Out of Stock'
  if (med.low_stock) return 'Low Stock'
  return 'In Stock'
}

// Restock
const openRestock = (med) => {
  selectedMed.value = med
  const suggested = Math.max(50, med.reorder_level * 2 - med.stock_quantity)
  restockForm.value = { quantity: suggested, notes: '' }
  showRestock.value = true
}

const closeRestock = () => {
  showRestock.value = false
  selectedMed.value = null
  restockForm.value = { quantity: 50, notes: '' }
}

const submitRestock = async () => {
  if (!restockForm.value.quantity || restockForm.value.quantity <= 0) {
    toast.warning('Enter a valid quantity')
    return
  }
  submitting.value = true
  try {
    const res = await medicineAPI.updateStock(
      selectedMed.value.name, restockForm.value.quantity, 'add'
    )
    if (res?.success) {
      toast.success(`✓ ${restockForm.value.quantity} units added to ${selectedMed.value.medicine_name}`)
      await medicineStore.fetchAll()
      closeRestock()
    } else {
      toast.error(res?.error || 'Failed to restock')
    }
  } catch (e) {
    toast.error(e.message)
  } finally { submitting.value = false }
}

// Deduct
const openDeduct = (med) => {
  selectedMed.value = med
  deductForm.value = { quantity: 1, reason: '' }
  showDeduct.value = true
}

const closeDeduct = () => {
  showDeduct.value = false
  selectedMed.value = null
}

const submitDeduct = async () => {
  if (!deductForm.value.quantity || deductForm.value.quantity <= 0) {
    toast.warning('Enter a valid quantity')
    return
  }
  submitting.value = true
  try {
    const res = await medicineAPI.updateStock(
      selectedMed.value.name, deductForm.value.quantity, 'deduct'
    )
    if (res?.success) {
      toast.success(`Deducted ${deductForm.value.quantity} units`)
      await medicineStore.fetchAll()
      closeDeduct()
    } else {
      toast.error(res?.error || 'Failed')
    }
  } catch (e) {
    toast.error(e.message)
  } finally { submitting.value = false }
}

// Bulk Restock
const openBulkRestock = () => {
  bulkQuantities.value = {}
  showBulkRestock.value = true
}

const autoFillBulk = () => {
  lowStockMedicines.value.forEach(med => {
    bulkQuantities.value[med.name] = Math.max(50, med.reorder_level * 2 - med.stock_quantity)
  })
}

const submitBulkRestock = async () => {
  submitting.value = true
  let success = 0
  let failed = 0
  
  for (const med of lowStockMedicines.value) {
    const qty = bulkQuantities.value[med.name]
    if (qty && qty > 0) {
      try {
        const res = await medicineAPI.updateStock(med.name, qty, 'add')
        if (res?.success) success++
        else failed++
      } catch (e) { failed++ }
    }
  }
  
  await medicineStore.fetchAll()
  submitting.value = false
  showBulkRestock.value = false
  
  if (success > 0) toast.success(`✓ Restocked ${success} medicines`)
  if (failed > 0) toast.error(`${failed} failed`)
}

const createMedicine = async () => {
  await medicineStore.create({ ...form.value })
  showCreate.value = false
  form.value = { medicine_name: '', medicine_type: '', manufacturer: '', unit_price: 0, stock_quantity: 0, reorder_level: 10 }
}

// ─── Real-time stock updates ───
const authStore = useAuthStore()
const flashedIds = ref(new Set())

function flashRow(medicineId) {
  flashedIds.value.add(medicineId)
  setTimeout(() => {
    flashedIds.value.delete(medicineId)
    // trigger reactivity (Set mutation alone isn't reactive)
    flashedIds.value = new Set(flashedIds.value)
  }, 2000)
}

function onStockUpdate(data) {
  if (!data || !data.medicine_id) return

  // Update the medicine in the store in-place (reactive)
  const med = medicineStore.list.find(m => m.name === data.medicine_id)
  if (med) {
    med.stock_quantity = data.new_qty
    med.low_stock = data.status === 'low_stock' || data.status === 'out_of_stock'
    flashRow(data.medicine_id)
    // Force Set reactivity
    flashedIds.value = new Set(flashedIds.value)
  }

  // Show toast — but ONLY if someone else triggered it (avoid self-spam)
  const isSelf = data.actor === authStore.userEmail
  if (isSelf) return

  if (data.status === 'out_of_stock') {
    toast.error(`⚠ ${data.medicine_name} is now OUT OF STOCK`, { timeout: 6000 })
  } else if (data.status === 'low_stock') {
    toast.warning(`${data.medicine_name} is running low (${data.new_qty} units)`, { timeout: 5000 })
  } else {
    const verb = data.operation === 'add' ? 'restocked' : 'dispensed'
    toast.info(`${data.medicine_name} ${verb} → ${data.new_qty} units`, { timeout: 3500 })
  }
}

onMounted(() => {
  medicineStore.fetchAll()
  realtime.on('stock_update', onStockUpdate)
})

onUnmounted(() => {
  realtime.off('stock_update', onStockUpdate)
})
</script>
