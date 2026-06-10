<template>
  <form @submit.prevent="submit" class="space-y-5">
    <div class="grid grid-cols-2 gap-5">
      <div class="col-span-2">
        <label class="label">Full Name *</label>
        <input v-model="form.patient_name" required class="input" placeholder="Enter full name" />
      </div>
      <div>
        <label class="label">Age *</label>
        <input v-model.number="form.age" type="number" required min="0" max="150" class="input" />
      </div>
      <div>
        <label class="label">Gender *</label>
        <select v-model="form.gender" required class="input">
          <option value="">Select</option>
          <option>Male</option><option>Female</option><option>Other</option>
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
        <label class="label">Blood Group</label>
        <select v-model="form.blood_group" class="input">
          <option value="">Select</option>
          <option v-for="bg in bloodGroups" :key="bg">{{ bg }}</option>
        </select>
      </div>
      <div>
        <label class="label">Emergency Contact Name</label>
        <input v-model="form.emergency_contact" class="input" />
      </div>
      <div class="col-span-2">
        <label class="label">Address</label>
        <textarea v-model="form.address" rows="2" class="input resize-none" />
      </div>
      <div>
        <label class="label">Emergency Phone</label>
        <input v-model="form.emergency_phone" type="tel" class="input" />
      </div>
    </div>
    <div class="flex justify-end space-x-3 pt-4 border-t">
      <button type="button" @click="$emit('cancel')" class="btn btn-outline">Cancel</button>
      <button type="submit" :disabled="loading" class="btn btn-primary">
        {{ loading ? 'Saving...' : isEdit ? 'Update Patient' : 'Create Patient' }}
      </button>
    </div>
  </form>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({ initialData: Object, isEdit: Boolean })
const emit = defineEmits(['submit', 'cancel'])
const loading = ref(false)
const bloodGroups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
const form = ref({ patient_name: '', age: '', gender: '', phone: '', email: '', blood_group: '', address: '', emergency_contact: '', emergency_phone: '' })

watch(() => props.initialData, (d) => { if (d) Object.assign(form.value, d) }, { immediate: true })

const submit = async () => { loading.value = true; emit('submit', { ...form.value }); loading.value = false }
</script>
