<template>
  <form @submit.prevent="submit" class="space-y-5">
    <div class="grid grid-cols-2 gap-5">
      <div class="col-span-2">
        <label class="label">Doctor Name *</label>
        <input v-model="form.doctor_name" required class="input" placeholder="Dr. John Doe" />
      </div>
      <div>
        <label class="label">Specialization *</label>
        <input v-model="form.specialization" required class="input" />
      </div>
      <div>
        <label class="label">Department *</label>
        <select v-model="form.department" required class="input">
          <option value="">Select</option>
          <option v-for="d in departmentStore.list" :key="d.name" :value="d.name">{{ d.department_name }}</option>
        </select>
      </div>
      <div>
        <label class="label">Phone *</label>
        <input v-model="form.phone" type="tel" required class="input" />
      </div>
      <div>
        <label class="label">Email</label>
        <input v-model="form.email" type="email" class="input" />
      </div>
      <div>
        <label class="label">Consultation Fee</label>
        <input v-model.number="form.consultation_fee" type="number" min="0" class="input" />
      </div>
      <div>
        <label class="label">Experience (Years)</label>
        <input v-model.number="form.experience_years" type="number" min="0" class="input" />
      </div>
      <div class="col-span-2">
        <label class="label">Qualification</label>
        <input v-model="form.qualification" class="input" placeholder="MBBS, MD" />
      </div>
    </div>
    <div class="flex justify-end space-x-3 pt-4 border-t">
      <button type="button" @click="$emit('cancel')" class="btn btn-outline">Cancel</button>
      <button type="submit" class="btn btn-primary">Create Doctor</button>
    </div>
  </form>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useDepartmentStore } from '@/stores'
const emit = defineEmits(['submit', 'cancel'])
const departmentStore = useDepartmentStore()
const form = ref({ doctor_name: '', specialization: '', department: '', phone: '', email: '', consultation_fee: 0, experience_years: 0, qualification: '' })
const submit = () => emit('submit', { ...form.value })
onMounted(() => departmentStore.fetchAll())
</script>
