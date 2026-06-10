<template>
  <div class="space-y-6 fade-in">
    <div class="flex justify-between items-center">
      <div>
        <h2 class="text-2xl font-bold text-gray-900">Doctors</h2>
        <p class="text-sm text-gray-500 mt-1">{{ doctorStore.list.length }} doctors registered</p>
      </div>
      <button @click="showCreate = true" class="btn btn-primary">➕ Add Doctor</button>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
      <div v-for="doc in doctorStore.list" :key="doc.name" class="card card-hover p-6">
        <div class="flex items-center space-x-3 mb-4">
          <div class="w-14 h-14 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-full flex items-center justify-center text-white text-xl font-bold">
            {{ doc.doctor_name.split(' ').slice(-1)[0][0] }}
          </div>
          <div class="flex-1">
            <h3 class="font-bold text-gray-800">{{ doc.doctor_name }}</h3>
            <p class="text-sm text-gray-500">{{ doc.specialization }}</p>
          </div>
        </div>
        <div class="space-y-2 text-sm">
          <div class="flex justify-between"><span class="text-gray-500">Department</span><span class="font-medium">{{ doc.department }}</span></div>
          <div class="flex justify-between"><span class="text-gray-500">Experience</span><span class="font-medium">{{ doc.experience_years || 0 }} years</span></div>
          <div class="flex justify-between"><span class="text-gray-500">Fee</span><span class="font-bold text-blue-600">₹{{ doc.consultation_fee }}</span></div>
        </div>
        <div class="flex space-x-2 mt-4 pt-4 border-t">
          <a :href="`tel:${doc.phone}`" class="flex-1 btn btn-outline text-xs">📞 Call</a>
          <a :href="`mailto:${doc.email}`" class="flex-1 btn btn-outline text-xs">✉️ Email</a>
        </div>
      </div>
    </div>

    <Modal :show="showCreate" title="Add New Doctor" size="lg" @close="showCreate = false">
      <DoctorForm @submit="handleCreate" @cancel="showCreate = false" />
    </Modal>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useDoctorStore } from '@/stores'
import Modal from '@/components/common/Modal.vue'
import DoctorForm from '@/components/doctors/DoctorForm.vue'

const doctorStore = useDoctorStore()
const showCreate = ref(false)

const handleCreate = async (data) => {
  const res = await doctorStore.create(data)
  if (res) showCreate.value = false
}

onMounted(() => doctorStore.fetchAll())
</script>
