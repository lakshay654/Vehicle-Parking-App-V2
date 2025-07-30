<template>
  <div class="row justify-content-center">
    <div class="col-md-8">
      <div class="card">
        <div class="card-header bg-primary-blue-light text-white">
          <h4>{{ isEditing ? 'Edit Parking Lot' : 'Add New Parking Lot' }}</h4>
        </div>
        <div class="card-body">
          <!-- Loading State -->
          <div v-if="loading" class="text-center my-4">
            <div class="spinner-border text-primary" role="status">
              <span class="visually-hidden">Loading...</span>
            </div>
            <p class="mt-2">Loading parking lot data...</p>
          </div>

          <!-- Error Alert -->
          <div v-if="error" class="alert alert-danger alert-dismissible fade show" role="alert">
            <i class="fas fa-exclamation-circle me-2"></i>
            {{ error }}
            <button type="button" class="btn-close" @click="error = null" aria-label="Close"></button>
          </div>
          
          <!-- Success Alert -->
          <div v-if="success" class="alert alert-success alert-dismissible fade show" role="alert">
            <i class="fas fa-check-circle me-2"></i>
            {{ success }}
            <button type="button" class="btn-close" @click="success = null" aria-label="Close"></button>
          </div>

          <!-- Form Content -->
          <form v-if="!loading" @submit.prevent="submitForm">
            <div class="row mb-3">
              <div class="col-md-6">
                <label for="location_name" class="form-label">Location Name</label>
                <input type="text" class="form-control" id="location_name" v-model="form.location_name" required>
                <div v-if="validationErrors.location_name" class="text-danger">
                  {{ validationErrors.location_name }}
                </div>
              </div>
              <div class="col-md-6">
                <label for="price" class="form-label">Price per Hour (₹)</label>
                <input type="number" class="form-control" id="price" v-model="form.price" min="0" step="0.01" required>
                <div v-if="validationErrors.price" class="text-danger">
                  {{ validationErrors.price }}
                </div>
              </div>
            </div>
            <div class="mb-3">
              <label for="address" class="form-label">Address</label>
              <input type="text" class="form-control" id="address" v-model="form.address" required>
              <div v-if="validationErrors.address" class="text-danger">
                {{ validationErrors.address }}
              </div>
            </div>
            <div class="row mb-3">
              <div class="col-md-6">
                <label for="pin_code" class="form-label">Pin Code</label>
                <input type="text" class="form-control" id="pin_code" v-model="form.pin_code" required>
                <div v-if="validationErrors.pin_code" class="text-danger">
                  {{ validationErrors.pin_code }}
                </div>
              </div>
              <div class="col-md-6">
                <label for="number_of_spots" class="form-label">Number of Parking Spots</label>
                <input type="number" class="form-control" id="number_of_spots" v-model="form.number_of_spots" min="1" step="1" required>
                <div v-if="validationErrors.number_of_spots" class="text-danger">
                  {{ validationErrors.number_of_spots }}
                </div>
                <small v-if="isEditing && originalLot.occupied_spots > 0" class="form-text text-warning">
                  Note: Reducing the number of spots will only remove empty spots. 
                  You need at least {{ originalLot.occupied_spots }} spots (currently occupied).
                </small>
              </div>
            </div>
            <div class="d-grid gap-2 d-md-flex justify-content-md-end">
              <router-link to="/admin/parking-lots" class="btn btn-secondary me-md-2">Cancel</router-link>
              <button type="submit" class="btn btn-primary" :disabled="submitting">
                <span v-if="submitting" class="spinner-border spinner-border-sm me-1" role="status" aria-hidden="true"></span>
                {{ isEditing ? 'Save Changes' : 'Create Parking Lot' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from '@/services/api'

export default {
  name: 'ParkingLotForm',
  data() {
    return {
      isEditing: false,
      loading: false,
      submitting: false,
      error: null,
      success: null,
      originalLot: {},
      validationErrors: {},
      form: {
        location_name: '',
        price: '',
        address: '',
        pin_code: '',
        number_of_spots: ''
      }
    }
  },
  mounted() {
    // Check if we're editing an existing lot
    const lotId = this.$route.params.id
    if (lotId) {
      this.isEditing = true
      this.fetchLotDetails(lotId)
    }
  },
  methods: {
    async fetchLotDetails(lotId) {
      this.loading = true
      try {
        // First get all parking lots
        const response = await api.get('/api/admin/parking-lots')
        const lot = response.data.find(l => l.id === parseInt(lotId))
        
        if (!lot) {
          this.error = 'Parking lot not found'
          return
        }
        
        this.originalLot = lot
        
        // Populate the form with the lot details
        this.form = {
          location_name: lot.location_name,
          price: lot.price,
          address: lot.address,
          pin_code: lot.pin_code,
          number_of_spots: lot.number_of_spots
        }
      } catch (error) {
        console.error('Error fetching parking lot details:', error)
        this.error = 'Failed to load parking lot details. Please try again later.'
      } finally {
        this.loading = false
      }
    },
    validateForm() {
      this.validationErrors = {}
      let isValid = true
      
      if (!this.form.location_name.trim()) {
        this.validationErrors.location_name = 'Location name is required'
        isValid = false
      }
      
      if (!this.form.price || isNaN(this.form.price) || parseFloat(this.form.price) < 0) {
        this.validationErrors.price = 'Price must be a valid positive number'
        isValid = false
      }
      
      if (!this.form.address.trim()) {
        this.validationErrors.address = 'Address is required'
        isValid = false
      }
      
      if (!this.form.pin_code.trim()) {
        this.validationErrors.pin_code = 'Pin code is required'
        isValid = false
      }
      
      if (!this.form.number_of_spots || isNaN(this.form.number_of_spots) || parseInt(this.form.number_of_spots) < 1) {
        this.validationErrors.number_of_spots = 'Number of spots must be a positive integer'
        isValid = false
      }
      
      // Special validation for editing - check if reduced spots is sufficient for occupied spots
      if (this.isEditing && this.originalLot.occupied_spots) {
        if (parseInt(this.form.number_of_spots) < this.originalLot.occupied_spots) {
          this.validationErrors.number_of_spots = `Number of spots cannot be less than current occupied spots (${this.originalLot.occupied_spots})`
          isValid = false
        }
      }
      
      return isValid
    },
    async submitForm() {
      // Validate the form
      if (!this.validateForm()) {
        return
      }
      
      this.submitting = true
      this.error = null
      this.success = null
      
      try {
        // Prepare form data
        const formData = {
          location_name: this.form.location_name.trim(),
          price: parseFloat(this.form.price),
          address: this.form.address.trim(),
          pin_code: this.form.pin_code.trim(),
          number_of_spots: parseInt(this.form.number_of_spots)
        }
        
        let response
        if (this.isEditing) {
          // Update existing parking lot
          response = await api.put(`/api/admin/parking-lot/${this.$route.params.id}`, formData)
          this.success = 'Parking lot updated successfully!'
        } else {
          // Create new parking lot
          response = await api.post('/api/admin/parking-lot', formData)
          this.success = 'New parking lot created successfully!'
          
          // Clear the form after successful creation
          this.form = {
            location_name: '',
            price: '',
            address: '',
            pin_code: '',
            number_of_spots: ''
          }
        }
        
        // Auto redirect after successful operation
        setTimeout(() => {
          this.$router.push('/admin/parking-lots')
        }, 1500)
      } catch (error) {
        console.error('Error submitting form:', error)
        this.error = error.response?.data?.message || 'Failed to save parking lot. Please try again later.'
      } finally {
        this.submitting = false
      }
    }
  }
}
</script>