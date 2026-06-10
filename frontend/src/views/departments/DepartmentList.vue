<template>
  <div class="space-y-6 fade-in">
    <!-- Refined Header -->
    <div class="flex justify-between items-end pb-4 border-b border-slate-200">
      <div>
        <h2 class="text-xl font-bold text-slate-900 tracking-tight">Departments</h2>
        <p class="text-sm text-slate-500 mt-0.5">Manage hospital departments and assigned doctors</p>
      </div>
      <div class="flex items-center gap-2">
        <button @click="showInactive = !showInactive" 
          :class="['px-3 py-1.5 text-xs font-medium rounded-md border transition-colors',
            showInactive 
              ? 'bg-slate-100 border-slate-300 text-slate-700' 
              : 'bg-white border-slate-200 text-slate-600 hover:bg-slate-50']">
          {{ showInactive ? 'All Departments' : 'Active Only' }}
        </button>
        <button @click="showCreate = true" 
          class="px-3.5 py-1.5 text-xs font-semibold bg-slate-900 text-white rounded-md hover:bg-slate-800 transition-colors flex items-center gap-1.5">
          <span class="text-sm leading-none">+</span>
          New Department
        </button>
      </div>
    </div>

    <!-- Minimal Stats Bar -->
    <div class="grid grid-cols-4 gap-3">
      <div class="bg-white border border-slate-200 rounded-lg p-4">
        <div class="flex items-center justify-between mb-1">
          <p class="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Total</p>
          <span class="w-1.5 h-1.5 rounded-full bg-slate-400"></span>
        </div>
        <p class="text-2xl font-bold text-slate-900">{{ departmentStore.list.length }}</p>
        <p class="text-[11px] text-slate-500 mt-1">Departments</p>
      </div>
      
      <div class="bg-white border border-slate-200 rounded-lg p-4">
        <div class="flex items-center justify-between mb-1">
          <p class="text-[11px] font-semibold text-emerald-600 uppercase tracking-wider">Active</p>
          <span class="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
        </div>
        <p class="text-2xl font-bold text-slate-900">{{ departmentStore.activeCount }}</p>
        <p class="text-[11px] text-slate-500 mt-1">Currently operating</p>
      </div>
      
      <div class="bg-white border border-slate-200 rounded-lg p-4">
        <div class="flex items-center justify-between mb-1">
          <p class="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Inactive</p>
          <span class="w-1.5 h-1.5 rounded-full bg-slate-300"></span>
        </div>
        <p class="text-2xl font-bold text-slate-900">{{ departmentStore.inactiveCount }}</p>
        <p class="text-[11px] text-slate-500 mt-1">Not in service</p>
      </div>
      
      <div class="bg-white border border-slate-200 rounded-lg p-4">
        <div class="flex items-center justify-between mb-1">
          <p class="text-[11px] font-semibold text-blue-600 uppercase tracking-wider">Doctors</p>
          <span class="w-1.5 h-1.5 rounded-full bg-blue-500"></span>
        </div>
        <p class="text-2xl font-bold text-slate-900">{{ departmentStore.totalDoctors }}</p>
        <p class="text-[11px] text-slate-500 mt-1">Total assigned</p>
      </div>
    </div>

    <!-- Loading -->
    <div v-if="departmentStore.loading" class="flex justify-center py-12">
      <div class="w-6 h-6 border-2 border-slate-300 border-t-slate-700 rounded-full animate-spin"></div>
    </div>

    <!-- Empty -->
    <div v-else-if="filteredDepartments.length === 0" 
      class="bg-white border border-slate-200 rounded-lg p-12 text-center">
      <div class="w-12 h-12 bg-slate-100 rounded-full mx-auto flex items-center justify-center mb-3 text-slate-400">
        <Building2 class="w-6 h-6" />
      </div>
      <p class="font-semibold text-slate-800">No departments found</p>
      <p class="text-sm text-slate-500 mt-1">Create your first department to get started</p>
    </div>

    <!-- Department Cards - Clean Grid -->
    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      <div 
        v-for="dept in filteredDepartments" 
        :key="dept.name"
        :class="['bg-white border rounded-lg overflow-hidden transition-all group',
          dept.status === 'Active' 
            ? 'border-slate-200 hover:border-slate-400 hover:shadow-md' 
            : 'border-slate-200 opacity-60']"
      >
        <!-- Top Section: Icon + Status -->
        <div class="p-4 border-b border-slate-100">
          <div class="flex items-start justify-between">
            <!-- Icon -->
            <div :class="['w-10 h-10 rounded-md flex items-center justify-center', 
              dept.status === 'Active' ? getDeptColor(dept.department_name).bg : 'bg-slate-100']">
              <component :is="getDeptIconComponent(dept.department_name)" class="w-5 h-5 text-slate-700 dark:text-slate-200" :stroke-width="2" />
            </div>
            
            <!-- Status Toggle -->
            <div class="flex items-center gap-2">
              <span :class="['text-[10px] font-semibold uppercase tracking-wider',
                dept.status === 'Active' ? 'text-emerald-600' : 'text-slate-400']">
                {{ dept.status }}
              </span>
              <ToggleSwitch 
                :model-value="dept.status === 'Active'"
                @toggle="handleToggle(dept)"
                size="sm"
              />
            </div>
          </div>
        </div>

        <!-- Content - Clickable -->
        <div @click="goToDetail(dept.name)" class="p-4 cursor-pointer">
          <h3 class="font-bold text-slate-900 text-base">{{ dept.department_name }}</h3>
          <p class="text-xs text-slate-500 mt-1 line-clamp-2 min-h-[2rem]">
            {{ dept.description || 'No description provided' }}
          </p>

          <!-- Compact Stats -->
          <div class="flex items-center gap-4 mt-4 pt-3 border-t border-slate-100">
            <div class="flex items-center gap-1.5">
              <span class="w-7 h-7 rounded-md bg-blue-50 flex items-center justify-center text-blue-600"><UserCircle class="w-4 h-4" /></span>
              <div>
                <p class="text-sm font-bold text-slate-900 leading-tight">{{ dept.doctor_count || 0 }}</p>
                <p class="text-[10px] text-slate-500 leading-tight">Doctors</p>
              </div>
            </div>
            
            <div class="w-px h-8 bg-slate-200"></div>
            
            <div class="flex items-center gap-1.5">
              <span class="w-7 h-7 rounded-md bg-purple-50 flex items-center justify-center text-purple-600"><Calendar class="w-4 h-4" /></span>
              <div>
                <p class="text-sm font-bold text-slate-900 leading-tight">{{ dept.appointment_count || 0 }}</p>
                <p class="text-[10px] text-slate-500 leading-tight">Appointments</p>
              </div>
            </div>
          </div>
        </div>

        <!-- Footer Actions -->
        <div class="px-4 py-2.5 bg-slate-50 border-t border-slate-100 flex items-center justify-between">
          <button @click="goToDetail(dept.name)" 
            class="text-xs text-slate-600 hover:text-slate-900 font-medium flex items-center gap-1 group-hover:gap-2 transition-all">
            View details
            <span class="text-xs">→</span>
          </button>
          
          <button v-if="dept.doctor_count === 0" 
            @click.stop="confirmDelete(dept)"
            class="text-[11px] text-slate-400 hover:text-red-600 font-medium transition-colors">
            Delete
          </button>
        </div>
      </div>
    </div>

    <!-- Create Modal -->
    <Modal :show="showCreate" title="New Department" size="md" @close="showCreate = false">
      <form @submit.prevent="createDept" class="space-y-4">
        <div>
          <label class="block text-xs font-semibold text-slate-700 mb-1.5 uppercase tracking-wider">
            Department Name *
          </label>
          <input v-model="form.department_name" required 
            class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400 focus:border-transparent"
            placeholder="e.g. Cardiology" />
        </div>
        <div>
          <label class="block text-xs font-semibold text-slate-700 mb-1.5 uppercase tracking-wider">
            Description
          </label>
          <textarea v-model="form.description" rows="3" 
            class="w-full px-3 py-2 text-sm border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400 focus:border-transparent resize-none"
            placeholder="Brief description of the department's specialization..." />
        </div>
        <div class="flex justify-end gap-2 pt-3 border-t border-slate-200">
          <button type="button" @click="showCreate = false" 
            class="px-4 py-2 text-xs font-semibold text-slate-700 bg-white border border-slate-300 rounded-md hover:bg-slate-50">
            Cancel
          </button>
          <button type="submit" :disabled="submitting" 
            class="px-4 py-2 text-xs font-semibold text-white bg-slate-900 rounded-md hover:bg-slate-800 disabled:opacity-50">
            {{ submitting ? 'Creating...' : 'Create Department' }}
          </button>
        </div>
      </form>
    </Modal>

    <!-- Toggle Confirmation -->
    <Modal :show="showToggleConfirm" :title="toggleAction" size="sm" @close="showToggleConfirm = false">
      <div v-if="toggleDept" class="space-y-4">
        <div class="text-center py-2">
          <div :class="['w-12 h-12 rounded-full mx-auto flex items-center justify-center text-xl mb-3',
            toggleDept.status === 'Active' ? 'bg-amber-50' : 'bg-emerald-50']">
            <component :is="toggleDept.status === 'Active' ? AlertTriangle : CheckCircle2" :class="['w-6 h-6', toggleDept.status === 'Active' ? 'text-amber-600' : 'text-emerald-600']" />
          </div>
          <p class="text-sm text-slate-600">
            {{ toggleDept.status === 'Active' ? 'Deactivate' : 'Activate' }}
          </p>
          <p class="font-bold text-slate-900 mt-1">{{ toggleDept.department_name }}?</p>
          
          <div v-if="toggleDept.status === 'Active' && toggleDept.doctor_count > 0" 
            class="mt-3 p-2.5 bg-amber-50 border border-amber-200 rounded-md text-xs text-amber-800">
            <strong>{{ toggleDept.doctor_count }}</strong> active doctors linked
          </div>
        </div>

        <div class="flex justify-end gap-2 pt-3 border-t border-slate-200">
          <button @click="showToggleConfirm = false" 
            class="px-4 py-2 text-xs font-semibold text-slate-700 bg-white border border-slate-300 rounded-md hover:bg-slate-50">
            Cancel
          </button>
          <button @click="executeToggle" :disabled="submitting" 
            :class="['px-4 py-2 text-xs font-semibold text-white rounded-md disabled:opacity-50',
              toggleDept.status === 'Active' ? 'bg-amber-600 hover:bg-amber-700' : 'bg-emerald-600 hover:bg-emerald-700']">
            {{ submitting ? 'Updating...' : (toggleDept.status === 'Active' ? 'Deactivate' : 'Activate') }}
          </button>
        </div>
      </div>
    </Modal>

    <!-- Delete Confirmation -->
    <Modal :show="showDeleteConfirm" title="Delete Department" size="sm" @close="showDeleteConfirm = false">
      <div v-if="deleteDept" class="space-y-4">
        <div class="text-center py-2">
          <div class="w-12 h-12 bg-red-50 rounded-full mx-auto flex items-center justify-center mb-3 text-red-600">
            <Trash2 class="w-6 h-6" />
          </div>
          <p class="text-sm text-slate-600">Permanently delete</p>
          <p class="font-bold text-slate-900 mt-1">{{ deleteDept.department_name }}?</p>
          <p class="text-xs text-slate-500 mt-2">This action cannot be undone</p>
        </div>
        <div class="flex justify-end gap-2 pt-3 border-t border-slate-200">
          <button @click="showDeleteConfirm = false" 
            class="px-4 py-2 text-xs font-semibold text-slate-700 bg-white border border-slate-300 rounded-md hover:bg-slate-50">
            Cancel
          </button>
          <button @click="executeDelete" :disabled="submitting" 
            class="px-4 py-2 text-xs font-semibold text-white bg-red-600 hover:bg-red-700 rounded-md disabled:opacity-50">
            {{ submitting ? 'Deleting...' : 'Delete' }}
          </button>
        </div>
      </div>
    </Modal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useDepartmentStore } from '@/stores'
import Modal from '@/components/common/Modal.vue'
import ToggleSwitch from '@/components/common/ToggleSwitch.vue'

// ─── Lucide medical icons (same mapping as Dashboard) ───
import {
  HeartPulse, Baby, Bone, PersonStanding, Stethoscope, Hand,
  Brain, Ear, ScanLine, Ribbon, BrainCog, Droplet, Cross,
  Building2,
  Trash2,
  AlertTriangle, CheckCircle2,
  UserCircle, Calendar,
} from 'lucide-vue-next'

// Specialty → component (mirrors Dashboard)
const DEPT_ICON_COMPONENT = {
  'Cardiology':       HeartPulse,
  'Pediatrics':       Baby,
  'Orthopedics':      Bone,
  'Gynecology':       PersonStanding,
  'General Medicine': Stethoscope,
  'Dermatology':      Hand,
  'Neurology':        Brain,
  'ENT':              Ear,
  'Radiology':        ScanLine,
  'Oncology':         Ribbon,
  'Psychiatry':       BrainCog,
  'Urology':          Droplet,
  'Allopathy':        Cross,
}
const getDeptIconComponent = (name) => DEPT_ICON_COMPONENT[name] || Building2

const router = useRouter()
const departmentStore = useDepartmentStore()

const showCreate = ref(false)
const showToggleConfirm = ref(false)
const showDeleteConfirm = ref(false)
const showInactive = ref(true)
const submitting = ref(false)
const toggleDept = ref(null)
const deleteDept = ref(null)

const form = ref({ department_name: '', description: '' })

const deptStyles = {
  'Cardiology': { icon: '❤️', bg: 'bg-red-50' },
  'Pediatrics': { icon: '👶', bg: 'bg-pink-50' },
  'Orthopedics': { icon: '🦴', bg: 'bg-blue-50' },
  'Gynecology': { icon: '👩‍⚕️', bg: 'bg-purple-50' },
  'General Medicine': { icon: '🩺', bg: 'bg-emerald-50' },
  'Dermatology': { icon: '✋', bg: 'bg-amber-50' },
  'Neurology': { icon: '🧠', bg: 'bg-indigo-50' },
  'ENT': { icon: '👂', bg: 'bg-yellow-50' },
  'Radiology': { icon: '📷', bg: 'bg-slate-50' },
  'Oncology': { icon: '🎗️', bg: 'bg-violet-50' },
  'Psychiatry': { icon: '💭', bg: 'bg-teal-50' },
  'Urology': { icon: '💧', bg: 'bg-cyan-50' },
  'Allopathy': { icon: '🏥', bg: 'bg-blue-50' },
}

const getDeptIcon = (name) => deptStyles[name]?.icon || '🏥'
const getDeptColor = (name) => deptStyles[name] || { bg: 'bg-slate-100' }

const filteredDepartments = computed(() => {
  if (showInactive.value) return departmentStore.list
  return departmentStore.list.filter(d => d.status === 'Active')
})

const toggleAction = computed(() => 
  toggleDept.value?.status === 'Active' ? 'Deactivate Department' : 'Activate Department'
)

const goToDetail = (id) => router.push(`/departments/${id}`)

const handleToggle = (dept) => {
  toggleDept.value = { ...dept }
  showToggleConfirm.value = true
}

const executeToggle = async () => {
  submitting.value = true
  try {
    await departmentStore.toggleStatus(toggleDept.value.name)
    showToggleConfirm.value = false
    toggleDept.value = null
  } finally {
    submitting.value = false
  }
}

const confirmDelete = (dept) => {
  deleteDept.value = dept
  showDeleteConfirm.value = true
}

const executeDelete = async () => {
  if (!deleteDept.value) return
  
  submitting.value = true
  try {
    const res = await departmentStore.deleteDept(deleteDept.value.name)
    
    // Check if deletion was successful
    if (res !== false) {
      showDeleteConfirm.value = false
      deleteDept.value = null
      // Refresh the list
      await departmentStore.fetchAll()
    }
  } catch (e) {
    console.error('Delete error:', e)
  } finally {
    submitting.value = false
  }
}

const createDept = async () => {
  submitting.value = true
  try {
    const res = await departmentStore.create({ ...form.value })
    if (res) {
      showCreate.value = false
      form.value = { department_name: '', description: '' }
    }
  } finally { submitting.value = false }
}

onMounted(() => departmentStore.fetchAll())
</script>

<style scoped>
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
