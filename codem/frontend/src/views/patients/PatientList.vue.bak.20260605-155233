<template>
  <div class="space-y-6 fade-in">
    <div class="flex justify-between items-center">
      <div>
        <h2 class="text-2xl font-bold text-gray-900">Patients</h2>
        <p class="text-sm text-gray-500 mt-1">Manage all patient records</p>
      </div>
      <button @click="showCreate = true" class="btn btn-primary">
        <span>➕</span> New Patient
      </button>
    </div>

    <DataTable title="All Patients" :columns="columns" :data="patientStore.list" :loading="patientStore.loading"
      :search-keys="['patient_name', 'phone', 'email', 'blood_group','name']" @row-click="goToDetail">
      
      <template #cell-blood_group="{ value }">
        <span v-if="value" class="px-2 py-1 bg-red-50 text-red-700 rounded text-xs font-bold">{{ value }}</span>
        <span v-else>—</span>
      </template>
      <template #cell-actions="{ row }">
        <div class="flex space-x-2" @click.stop>
          <button @click="goToDetail(row)" class="text-blue-600 text-xs hover:underline">👁️</button>
          <button @click="editPatient(row)" class="text-gray-600 text-xs hover:underline">✏️</button>
        </div>
      </template>
    </DataTable>

    <Modal :show="showCreate" title="Register New Patient" size="lg" @close="showCreate = false">
      <PatientForm @submit="handleCreate" @cancel="showCreate = false" />
    </Modal>

    <Modal :show="showEdit" title="Edit Patient" size="lg" @close="showEdit = false">
      <PatientForm :initial-data="selectedPatient" :is-edit="true" @submit="handleUpdate" @cancel="showEdit = false" />
    </Modal>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { usePatientStore } from '@/stores'
import DataTable from '@/components/common/DataTable.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import Modal from '@/components/common/Modal.vue'
import PatientForm from '@/components/patients/PatientForm.vue'

const router = useRouter()
const patientStore = usePatientStore()
const showCreate = ref(false)
const showEdit = ref(false)
const selectedPatient = ref(null)

const columns = [
  { key: 'name', label: 'Patient ID' },
  { key: 'patient_name', label: 'Name' },
  { key: 'age', label: 'Age' },
  { key: 'gender', label: 'Gender' },
  { key: 'phone', label: 'Phone' },
  { key: 'blood_group', label: 'Blood' },
  { key: 'actions', label: 'Actions' },
]

const goToDetail = (row) => router.push(`/patients/${row.name}`)
const editPatient = (row) => { selectedPatient.value = row; showEdit.value = true }
const handleCreate = async (data) => { const r = await patientStore.create(data); if (r) showCreate.value = false }
const handleUpdate = async (data) => { await patientStore.update(selectedPatient.value.name, data); showEdit.value = false }

onMounted(() => patientStore.fetchAll())
</script>
