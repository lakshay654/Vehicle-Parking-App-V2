<template>
  <div class="row">
    <div class="col-md-12">
      <div class="card">
        <div class="card-header bg-primary-blue-light text-white d-flex justify-content-between align-items-center">
          <h4>Parking Spots at {{ parkingLot.location_name }}</h4>
          <router-link to="/admin/parking-lots" class="btn btn-secondary">
            <i class="fas fa-arrow-left"></i> Back to Lots
          </router-link>
        </div>
        <div class="card-body">
          <!-- Loading State -->
          <div v-if="loading" class="text-center my-5">
            <div class="spinner-border text-primary" role="status">
              <span class="visually-hidden">Loading...</span>
            </div>
            <p class="mt-2">Loading parking spots...</p>
          </div>

          <!-- Error State -->
          <div v-else-if="error" class="alert alert-danger" role="alert">
            <i class="fas fa-exclamation-triangle me-2"></i>
            {{ error }}
          </div>

          <!-- Content -->
          <div v-else>
            <!-- Lot Details -->
            <div class="row mb-4">
              <div class="col-md-6">
                <div class="card">
                  <div class="card-header">
                    <h5>Lot Details</h5>
                  </div>
                  <div class="card-body">
                    <p><strong>Location:</strong> {{ parkingLot.location_name }}</p>
                    <p><strong>Address:</strong> {{ parkingLot.address }}</p>
                    <p><strong>Pin Code:</strong> {{ parkingLot.pin_code }}</p>
                    <p><strong>Price per Hour:</strong> ₹ {{ formatPrice(parkingLot.price) }}</p>
                    <p><strong>Total Spots:</strong> {{ parkingLot.number_of_spots }}</p>
                  </div>
                </div>
              </div>
              <div class="col-md-6">
                <div class="card">
                  <div class="card-header">
                    <h5>Occupancy Summary</h5>
                  </div>
                  <div class="card-body">
                    <canvas id="spotStatusChart" ref="spotStatusChart" height="200"></canvas>
                  </div>
                </div>
              </div>
            </div>

            <!-- Parking Spots Grid -->
            <h5 class="mb-3">All Parking Spots</h5>
            <div class="row row-cols-1 row-cols-md-3 row-cols-lg-4 g-4 mb-4">
              <div v-for="spot in spots" :key="spot.id" class="col">
                <div :class="['card h-100', spot.status === 'O' ? 'border-danger' : 'border-success']">
                  <div :class="['card-header', spot.status === 'O' ? 'bg-danger text-white' : 'bg-success text-white']">
                    <h5 class="mb-0">Spot #{{ spot.spot_number }}</h5>
                  </div>
                  <div class="card-body">
                    <p><strong>Status:</strong> 
                      <span :class="['badge', spot.status === 'O' ? 'bg-danger' : 'bg-success']">
                        {{ spot.status === 'O' ? 'Occupied' : 'Available' }}
                      </span>
                    </p>
                    
                    <div v-if="spot.status === 'O' && spot.reservation">
                      <p><strong>User:</strong> {{ spot.user?.username || 'Unknown' }}</p>
                      <p><strong>Since:</strong> {{ formatDateTime(spot.reservation.parking_timestamp) }}</p>
                      <p><strong>Duration:</strong> {{ formatDuration(spot.reservation?.parking_timestamp) }}</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from '@/services/api'
import { createPieChart } from '@/utils/charts'
import { formatPrice, formatDateTime, formatDuration } from '@/utils/format'


export default {
  name: 'ParkingSpots',
  data() {
    return {
      parkingLot: {},
      spots: [],
      loading: true,
      error: null,
      spotStatusChart: null
    }
  },
  mounted() {
    // Get the lot ID from the route params
    const lotId = this.$route.params.id
    
    if (!lotId) {
      this.error = "No parking lot ID specified"
      this.loading = false
      return
    }
    
    this.fetchParkingSpots(lotId)
  },
  methods: {
    async fetchParkingSpots(lotId) {
      this.loading = true
      this.error = null
      
      try {
        console.log('Fetching parking spots for lot ID:', lotId)
        const response = await api.get(`/api/admin/parking-spots/${lotId}`)
        console.log('API Response:', response.data)
        
        // Parse the response data
        this.parkingLot = response.data.parking_lot || {}
        this.spots = response.data.spots || []
        
        console.log('Parking lot data:', this.parkingLot)
        console.log('Spots data:', this.spots)

        // Get additional lot details
        const lotsResponse = await api.get('/api/admin/parking-lots')
        const lotDetails = lotsResponse.data.find(lot => lot.id === parseInt(lotId))
        
        if (lotDetails) {
          this.parkingLot = {
            ...this.parkingLot,
            address: lotDetails.address,
            pin_code: lotDetails.pin_code,
            number_of_spots: lotDetails.number_of_spots
          }
        }
        
        // Initialize chart after data is loaded
        this.$nextTick(() => {

          this.initSpotStatusChart()
        })
      } catch (error) {
        console.error('Error fetching parking spots:', error)
        this.error = 'Failed to load parking spots. Please try again later.'
      } finally {
        this.loading = false
      }
    },
    initSpotStatusChart() {
      const ctx = this.$refs.spotStatusChart
      if (!ctx) return
      
      // Count available and occupied spots
      const availableSpots = this.spots.filter(spot => spot.status === 'A').length
      const occupiedSpots = this.spots.filter(spot => spot.status === 'O').length
      
      // Destroy previous chart if it exists
      if (this.spotStatusChart) {
        this.spotStatusChart.destroy()
      }
      this.spotStatusChart = createPieChart(
        'spotStatusChart', // canvas id
        ['Available', 'Occupied'],
        [availableSpots, occupiedSpots],
        'Spot Status'
      )
    },
    formatDateTime,
    formatPrice,
    formatDuration
  }
}
</script>