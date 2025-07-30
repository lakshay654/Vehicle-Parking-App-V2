<template>
  <div class="user-dashboard">
    <h2 class="mb-4">User Dashboard</h2>

    <!-- Loading State -->
    <div v-if="loading" class="text-center my-5">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
      <p class="mt-2">Loading dashboard data...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="alert alert-danger" role="alert">
      <i class="fas fa-exclamation-triangle me-2"></i>
      {{ error }}
    </div>

    <!-- Dashboard Content -->
    <div v-else class="row">
      <!-- User Information -->
      <div class="col-md-4 mb-4">
        <div class="card h-100">
          <div class="card-header bg-info text-white">
            <h5>User Information</h5>
          </div>
          <div class="card-body">
            <p><strong>Username:</strong> {{ user?.username }}</p>
            <p><strong>Email:</strong> {{ user?.email }}</p>
            
            <div class="d-grid gap-2 mt-4">
              <router-link to="/user/book" class="btn btn-primary">
                <i class="fas fa-car-side"></i> Book a Spot
              </router-link>
              <router-link to="/user/history" class="btn btn-secondary">
                <i class="fas fa-history"></i> View History
              </router-link>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Active Reservation Card -->
      <div class="col-md-8 mb-4">
        <div class="card h-100">
          <div class="card-header" :class="dashboardData.active_reservation ? 'bg-success' : 'bg-warning'">
            <h5>Current Parking Status</h5>
          </div>
          <div class="card-body">
            <div v-if="dashboardData.active_reservation" class="active-reservation">
              <div class="alert alert-success">
                <h5><i class="fas fa-car"></i> You have an active parking reservation</h5>
              </div>
              
              <div class="row">
                <div class="col-md-6">
                  <p><strong>Parking Lot:</strong> {{ dashboardData.parking_lot?.location_name }}</p>
                  <p><strong>Address:</strong> {{ dashboardData.parking_lot?.address }}</p>
                  <p><strong>Spot Number:</strong> {{ dashboardData.active_spot?.spot_number }}</p>
                  <p><strong>Price per Hour:</strong> ₹{{ dashboardData.parking_lot?.price.toFixed(2) }}</p>
                </div>
                <div class="col-md-6">
                  <p><strong>Parked Since:</strong> {{ formatDateTime(dashboardData.active_reservation?.parking_timestamp) }}</p>
                  <p><strong>Current Duration:</strong> <span id="duration">{{ formatDuration(dashboardData.active_reservation?.parking_timestamp) }}</span></p>
                  <p><strong>Estimated Cost:</strong> ₹<span id="estimated-cost">{{ calculateCost(dashboardData.active_reservation?.parking_timestamp, dashboardData.parking_lot?.price) }}</span></p>
                  
                  <div class="d-grid mt-3">
                    <button 
                      @click="releaseSpot" 
                      class="btn btn-danger btn-lg w-100"
                      :disabled="releasing"
                    >
                      <span v-if="releasing" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                      <i v-else class="fas fa-sign-out-alt"></i> Release Spot
                    </button>
                  </div>
                </div>
              </div>
            </div>
            <div v-else>
              <div class="alert alert-warning">
                <h5><i class="fas fa-exclamation-circle"></i> You don't have an active parking spot</h5>
              </div>
              
              <p>No active parking reservation found. Would you like to book a parking spot?</p>
              
              <div class="d-grid gap-2 col-md-6 mx-auto mt-4">
                <router-link to="/user/book" class="btn btn-primary btn-lg">
                  <i class="fas fa-car-side"></i> Book a Parking Spot
                </router-link>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Past Reservations Chart -->
      <div class="col-md-12">
        <div class="card">
          <div class="card-header bg-secondary text-white">
            <h5>Parking History Summary</h5>
          </div>
          <div class="card-body">
            <div v-if="hasChartData">
              <div class="row">
                <div class="col-md-6">
                  <canvas id="durationChart" ref="durationChartRef" height="300"></canvas>
                </div>
                <div class="col-md-6">
                  <canvas id="costChart" ref="costChartRef" height="300"></canvas>
                </div>
              </div>
            </div>
            <!-- Loading state -->
            <div v-else-if="chartLoading" class="text-center py-4">
              <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Loading charts...</span>
              </div>
              <p class="mt-2">Loading chart data...</p>
            </div>
            <!-- No data message -->
            <div v-else class="text-center py-5">
              <i class="fas fa-chart-bar fa-3x text-muted mb-3"></i>
              <h5 class="text-muted">No Parking History Available</h5>
              <p class="text-muted mb-4">Complete your first parking session to see charts here.</p>
              <router-link to="/user/book" class="btn btn-primary">
                <i class="fas fa-car-side me-1"></i> Book a Parking Spot
              </router-link>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from '@/services/api'
import { mapGetters } from 'vuex'
import { createBarChart } from '@/utils/charts'
import { formatDateTime, formatDuration } from '@/utils/format'

export default {
  name: 'UserDashboard',
  data() {
    return {
      loading: true,
      error: null,
      user: {
        username: '',
        email: ''
      },
      dashboardData: {
        active_reservation: null,
        active_spot: null,
        parking_lot: null,
        recent_history: []
      },
      chartData: null,
      durationChart: null,
      costChart: null,
      releasing: false,
      showCharts: false,
      chartLoading: true,
      hasChartData: false
    }
  },
  computed: {
    ...mapGetters(['isLoggedIn']),
  },
  async mounted() {
    // Get user info from localStorage
    const email = localStorage.getItem('email') || ''
    const username = localStorage.getItem('username') || ''
    this.user = { email, username }
    
    try {
      await this.fetchDashboardData()
      
      // Always fetch and initialize charts (will use fallback data if no history)
      await this.fetchAndInitializeCharts()
      
    } catch (error) {
      console.error('Error fetching dashboard data:', error)
    } finally {
      this.loading = false
    }
  },
  beforeUnmount() {
    
    // Destroy charts to prevent memory leaks
    if (this.durationChart) {
      this.durationChart.destroy()
    }
    if (this.costChart) {
      this.costChart.destroy()
    }
  },
  methods: {
    async fetchDashboardData() {
      try {
        const response = await api.get('/api/user/dashboard')
        this.dashboardData = response.data
      } catch (error) {
        console.error('Error fetching dashboard data:', error)
        if (error.response && error.response.status === 401) {
          this.error = 'Your session has expired. Please log in again.'
          setTimeout(() => {
            this.$router.push('/login')
          }, 2000)
        } else {
          this.error = 'Failed to load dashboard data. Please try again.'
        }
      }
    },

    async fetchAndInitializeCharts() {
      try {
        this.chartLoading = true;
        console.log('Fetching user chart data...');
        const response = await api.get('/api/user/chart-data');
        console.log('User chart data received:', response.data);
        
        if (response.data && response.data.history && response.data.history.labels.length > 0) {
          this.chartData = response.data.history;
          this.hasChartData = true;
          this.showCharts = true;
          
          // await this.$nextTick();
          setTimeout(() => {
            console.log('Creating charts...');
            this.createCharts();
          }, 200);
        } else {
          console.log('No chart data available');
          this.hasChartData = false;
          this.showCharts = false;
        }
        
      } catch (error) {
        console.error('Error fetching chart data:', error);
        this.hasChartData = false;
        this.showCharts = false;
      } finally {
        this.chartLoading = false;
      }
    },

    // Create both charts
    createCharts() {
      if (this.chartData && this.hasChartData) {
        this.createDurationChart()
        this.createCostChart()
      }
    },
    
    createDurationChart() {
      const canvas = this.$refs.durationChartRef;
      if (!canvas || !this.hasChartData) return;
      if (this.durationChart) this.durationChart.destroy();

      this.durationChart = createBarChart(
        'durationChart', // canvas id
        this.chartData.labels,
        [{
          label: 'Duration (Hours)',
          data: this.chartData.durations,
          backgroundColor: 'rgba(54, 162, 235, 0.8)',
          borderColor: 'rgba(54, 162, 235, 1)',
          borderWidth: 1
        }],
        'Parking Duration History'
      );
    },

    createCostChart() {
      const canvas = this.$refs.costChartRef;
      if (!canvas || !this.hasChartData) return;
      if (this.costChart) this.costChart.destroy();

      this.costChart = createBarChart(
        'costChart', // canvas id
        this.chartData.labels,
        [{
          label: 'Cost (₹)',
          data: this.chartData.costs,
          backgroundColor: 'rgba(75, 192, 192, 0.8)',
          borderColor: 'rgba(75, 192, 192, 1)',
          borderWidth: 1
        }],
        'Parking Cost History'
      );
    },
    
    calculateCost(startTimeString, hourlyRate) {
      if (!startTimeString || !hourlyRate) return '0.00'
      
      const startTime = new Date(startTimeString)
      const currentTime = new Date()
      const durationHours = (currentTime - startTime) / (1000 * 60 * 60)
      
      return (durationHours * hourlyRate).toFixed(2)
    },
    
    async releaseSpot() {
      if (!this.dashboardData.active_reservation) return
      
      this.releasing = true
      try {
        const response = await api.post(`/api/user/release-spot/${this.dashboardData.active_reservation.id}`)

        // Show success message
        alert(`Spot released successfully! Total cost: ₹${response.data.parking_cost}`)
        
        // Refresh dashboard data
        await this.fetchDashboardData()

        // Reinitialize charts
        await this.fetchAndInitializeCharts()
        
      } catch (error) {
        console.error('Error releasing spot:', error)
        alert('Failed to release spot. Please try again.')
      } finally {
        this.releasing = false
      }
    },
    formatDateTime,
    formatDuration
  }
}
</script>