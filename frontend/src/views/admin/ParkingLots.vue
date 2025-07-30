<template>
  <div class="row">
    <div class="col-md-12">
      <div class="card">
        <div class="card-header bg-primary-blue-light text-white d-flex justify-content-between align-items-center">
          <h4>Manage Parking Lots</h4>
          <router-link to="/admin/parking-lot/add" class="btn btn-success">
            <i class="fas fa-plus-circle"></i> Add New Lot
          </router-link>
        </div>

        <!-- Search and Filter Section -->
        <div class="card-body border-bottom">
          <div class="row g-3">
            <div class="col-md-4">
              <div class="input-group">
                <span class="input-group-text"><i class="fas fa-search"></i></span>
                <input 
                  type="text" 
                  class="form-control" 
                  placeholder="Search by name or address" 
                  v-model="searchQuery"
                >
              </div>
            </div>
            <div class="col-md-3">
              <select class="form-select" v-model="sortBy">
                <option value="">Sort By</option>
                <option value="location_name">Sort by Name</option>
                <option value="price">Sort by Price</option>
                <option value="available_spots">Sort by Available Spots</option>
              </select>
            </div>
            <div class="col-md-3 position-right">
              <div class="form-check form-switch">
                <input 
                  class="form-check-input" 
                  type="checkbox" 
                  id="showOnlyAvailable" 
                  v-model="availableOnly"
                >
                <label class="form-check-label" for="showOnlyAvailable">
                  Show only lots with available spots
                </label>
              </div>
            </div>
          </div>
        </div>

        <div class="card-body">
          <!-- Loading State -->
          <div v-if="loading" class="text-center my-5">
            <div class="spinner-border text-primary" role="status">
              <span class="visually-hidden">Loading...</span>
            </div>
            <p class="mt-2">Loading parking lots...</p>
          </div>

          <!-- Error State -->
          <div v-else-if="error" class="alert alert-danger" role="alert">
            <i class="fas fa-exclamation-triangle me-2"></i>
            {{ error }}
          </div>

          <!-- Empty State -->
          <div v-else-if="!filteredParkingLots.length" class="alert alert-info">
            <h5>No parking lots found</h5>
            <p>Get started by adding your first parking lot!</p>
            <router-link to="/admin/parking-lot/add" class="btn btn-primary">
              <i class="fas fa-plus-circle"></i> Add Parking Lot
            </router-link>
          </div>

          <!-- Data Table -->
          <div v-else class="table-responsive">
            <table class="table table-hover">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Location Name</th>
                  <th>Price/Hour</th>
                  <th>Address</th>
                  <th>Pin Code</th>
                  <th>Total Spots</th>
                  <th>Available</th>
                  <th>Occupied</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="lot in filteredParkingLots" :key="lot.id">
                  <td>{{ lot.id }}</td>
                  <td>{{ lot.location_name }}</td>
                  <td>₹ {{ formatPrice(lot.price) }}</td>
                  <td>{{ lot.address }}</td>
                  <td>{{ lot.pin_code }}</td>
                  <td>{{ lot.number_of_spots }}</td>
                  <td class="text-success">{{ lot.available_spots }}</td>
                  <td class="text-danger">{{ lot.occupied_spots }}</td>
                  <td>
                    <div class="btn-group" role="group">
                      <router-link :to="`/admin/parking-lots/${lot.id}`" class="btn btn-info btn-sm">
                        <i class="fas fa-eye"></i> View Spots
                      </router-link>
                      <router-link :to="`/admin/parking-lot/edit/${lot.id}`" class="btn btn-warning btn-sm">
                        <i class="fas fa-edit"></i> Edit
                      </router-link>
                      <button @click="confirmDelete(lot)" class="btn btn-danger btn-sm">
                        <i class="fas fa-trash"></i> Delete
                      </button>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>

    <!-- Delete Confirmation Modal -->
    <div class="modal fade" ref="deleteModal" id="deleteModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header bg-danger text-white">
            <h5 class="modal-title">Confirm Deletion</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body" v-if="selectedLot">
            <p>Are you sure you want to delete the parking lot <strong>{{ selectedLot.location_name }}</strong>?</p>
            <p>This action cannot be undone. You can only delete a parking lot if all spots are empty.</p>
            <p>Currently, there are <strong>{{ selectedLot.occupied_spots }}</strong> occupied spots in this lot.</p>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
            <button @click="deleteLot" type="button" class="btn btn-danger">Delete</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from '@/services/api'
import { formatPrice } from '@/utils/format'
import { Modal } from 'bootstrap'


export default {
  name: 'AdminParkingLots',
  data() {
    return {
      parkingLots: [],
      loading: true,
      error: null,
      searchQuery: '',
      sortBy: '',
      availableOnly: false,
      selectedLot: null,
      deleteModal: null
    }
  },
  computed: {
    filteredParkingLots() {
      if (!this.parkingLots.length) return []
      
      let result = [...this.parkingLots]
      
      // Filter by search query
      if (this.searchQuery) {
        const query = this.searchQuery.toLowerCase()
        result = result.filter(lot => 
          lot.location_name.toLowerCase().includes(query) || 
          lot.address.toLowerCase().includes(query) ||
          lot.pin_code.toLowerCase().includes(query)
        )
      }
      
      // Filter by availability
      if (this.availableOnly) {
        result = result.filter(lot => lot.available_spots > 0)
      }
      
      // Sort results
      if (this.sortBy) {
        result.sort((a, b) => {
          if (this.sortBy === 'location_name') {
            return a.location_name.localeCompare(b.location_name)
          } else if (this.sortBy === 'price') {
            return a.price - b.price
          } else if (this.sortBy === 'available_spots') {
            return b.available_spots - a.available_spots
          }
          return 0
        })
      }
      
      return result
    }
  },
  mounted() {
    this.fetchParkingLots()
    this.deleteModal = new Modal(document.getElementById('deleteModal'))
  },
  methods: {
    async fetchParkingLots() {
      this.loading = true
      this.error = null
      
      try {
        const response = await api.get('/api/admin/parking-lots')
        this.parkingLots = response.data
      } catch (error) {
        console.error('Error fetching parking lots:', error)
        this.error = 'Failed to load parking lots. Please try again later.'
      } finally {
        this.loading = false
      }
    },
    confirmDelete(lot) {
      this.selectedLot = lot
      this.deleteModal.show()
    },
    async deleteLot() {
      if (!this.selectedLot) return
      
      try {
        await api.delete(`/api/admin/parking-lot/${this.selectedLot.id}`)
        this.fetchParkingLots() // Refresh the list
        this.deleteModal.hide()
      } catch (error) {
        console.error('Error deleting parking lot:', error)
        alert('Failed to delete parking lot. ' + (error.response?.data?.message || 'Please try again later.'))
      }
    },
    formatPrice
  }
}
</script>