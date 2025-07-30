<template>
  <div class="admin-dashboard">
    <div class="card mb-4">
      <div class="card-header bg-primary-blue text-white">
        <h4>Admin Dashboard</h4>
      </div>
      <div class="card-body">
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
        <div v-else>
          <!-- Stats Cards -->
          <div class="row mb-4">
            <div class="col-md-3 mb-3">
              <div class="card bg-primary-blue text-white">
                <div class="card-body text-center">
                  <i class="fas fa-car fa-3x mb-3"></i>
                  <h1>{{ stats.totalLots || 0 }}</h1>
                  <h5>Parking Lots</h5>
                </div>
              </div>
            </div>
            <div class="col-md-3 mb-3">
              <div class="card bg-success text-white">
                <div class="card-body text-center">
                  <i class="fas fa-parking fa-3x mb-3"></i>
                  <h1>{{ stats.totalSpots || 0 }}</h1>
                  <h5>Total Spots</h5>
                </div>
              </div>
            </div>
            <div class="col-md-3 mb-3">
              <div class="card bg-info text-white">
                <div class="card-body text-center">
                  <i class="fas fa-check-circle fa-3x mb-3"></i>
                  <h1>{{ stats.availableSpots || 0 }}</h1>
                  <h5>Available Spots</h5>
                </div>
              </div>
            </div>
            <div class="col-md-3 mb-3">
              <div class="card bg-warning">
                <div class="card-body text-center">
                  <i class="fas fa-times-circle fa-3x mb-3"></i>
                  <h1>{{ stats.occupiedSpots || 0 }}</h1>
                  <h5>Occupied Spots</h5>
                </div>
              </div>
            </div>
          </div>

          <div class="row mb-4">
            <div class="col-md-3 mb-3">
              <div class="card bg-secondary text-white">
                <div class="card-body text-center">
                  <i class="fas fa-users fa-3x mb-3"></i>
                  <h1>{{ stats.totalUsers || 0 }}</h1>
                  <h5>Registered Users</h5>
                </div>
              </div>
            </div>
            <div class="col-md-3 mb-3">
              <div class="card bg-danger text-white">
                <div class="card-body text-center">
                  <i class="fas fa-ticket-alt fa-3x mb-3"></i>
                  <h1>{{ stats.totalReservations || 0 }}</h1>
                  <h5>Total Reservations</h5>
                </div>
              </div>
            </div>
            <div class="col-md-3 mb-3">
              <div class="card bg-success text-dark">
                <div class="card-body text-center">
                  <i class="fas fa-inr fa-3x mb-3"></i>
                  <h1>₹{{ stats.totalEarned || 0 }}</h1>
                  <h5>Total Earned</h5>
                </div>
              </div>
            </div>
            <div class="col-md-6 mb-3">
              <div class="card">
                <div class="card-body">
                  <h5 class="card-title">Quick Actions</h5>
                  <div class="d-grid gap-2">
                    <router-link to="/admin/parking-lots" class="btn btn-primary">Manage Parking Lots</router-link>
                    <router-link to="/admin/users" class="btn btn-secondary">View Users</router-link>
                    <router-link to="/admin/parking-lot/add" class="btn btn-success">Add New Parking Lot</router-link>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Charts -->
          <div class="row">
            <div class="col-md-12 mb-4">
              <div class="card">
                <div class="card-header">
                  <h5 class="mb-0">Parking Lots Occupancy</h5>
                </div>
                <div class="card-body">
                  <div class="chart-container">
                    <canvas id="lotsChart" ref="lotsChartRef" height="300"></canvas>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="row">
            <div class="col-md-12 mb-4">
              <div class="card">
                <div class="card-header">
                  <h5 class="mb-0">Reservations (Last 7 Days)</h5>
                </div>
                <div class="card-body">
                  <div class="chart-container">
                    <canvas id="reservationsChart" ref="reservationsChartRef" height="300"></canvas>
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
import { mapGetters } from 'vuex'
import { createBarChart, createLineChart } from '@/utils/charts';

export default {
  name: 'AdminDashboard',
  data() {
    return {
      loading: true,
      error: null,
      stats: {
        totalLots: 0,
        totalSpots: 0,
        availableSpots: 0,
        occupiedSpots: 0,
        totalUsers: 0,
        totalReservations: 0,
        totalEarned: 0
      },
      lotsChart: null,
      reservationsChart: null,
      chartData: null,
      chartInitialized: false
    };
  },
  computed: {
    ...mapGetters(['isAdmin', 'isLoggedIn'])
  },
  async mounted() {
    await this.initializeDashboard();
  },
  async activated() {
    // Called when component is activated in keep-alive
    if (this.chartsInitialized) {
      await this.reinitializeCharts();
    }
  },
  beforeUnmount() {
    this.cleanupCharts();
  },
  methods: {
    // Initialize dashboard
    async initializeDashboard() {
      if (!this.validateAccess()) return;
      
      try {
        await this.loadDashboardData();
        await this.loadChartData();
      } catch (error) {
        this.handleError(error);
      } finally {
        this.loading = false;
      }
    },

    // Validate user access
    validateAccess() {
      if (!this.isLoggedIn) {
        this.redirectWithError('Please log in to view the admin dashboard', '/login');
        return false;
      }
      
      if (!this.isAdmin) {
        this.redirectWithError('You do not have permission to access the admin dashboard', '/');
        return false;
      }
      
      return true;
    },

    // Load dashboard statistics
    async loadDashboardData() {
      const response = await api.get('/api/admin/dashboard');
      this.stats = {
        totalLots: response.data.total_lots || 0,
        totalSpots: response.data.total_spots || 0,
        availableSpots: response.data.available_spots || 0,
        occupiedSpots: response.data.occupied_spots || 0,
        totalUsers: response.data.total_users || 0,
        totalReservations: response.data.total_reservations || 0,
        totalEarned: response.data.total_earned || 0
      };
    },

    // Load and initialize charts
    async loadChartData() {
      try {
        const response = await api.get('/api/admin/chart-data');
        this.chartData = response.data;
      } catch (error) {
        console.warn('Chart data API failed, using fallback data');
      }
      
      // Wait for DOM then create charts
      // await this.$nextTick();
      setTimeout(() => this.createCharts(), 100);
    },

    // Create both charts
    createCharts() {
      if (this.chartData?.lots) this.createLotsChart();
      if (this.chartData?.reservations) this.createReservationsChart();
    },


    createLotsChart() {
      const canvas = this.$refs.lotsChartRef;
      if (!canvas) return;

      if (this.lotsChart) this.lotsChart.destroy();

      this.lotsChart = createBarChart(
        'lotsChart', // canvas id
        this.chartData.lots.labels,
        [
          {
            label: 'Available Spots',
            data: this.chartData.lots.available,
            backgroundColor: 'rgba(40, 167, 69, 0.8)',
            borderColor: 'rgba(40, 167, 69, 1)',
            borderWidth: 1
          },
          {
            label: 'Occupied Spots',
            data: this.chartData.lots.occupied,
            backgroundColor: 'rgba(220, 53, 69, 0.8)',
            borderColor: 'rgba(220, 53, 69, 1)',
            borderWidth: 1
          }
        ],
        'Parking Lots Occupancy Overview'
      );
    },

    createReservationsChart() {
      const canvas = this.$refs.reservationsChartRef;
      if (!canvas) return;

      if (this.reservationsChart) this.reservationsChart.destroy();

      this.reservationsChart = createLineChart(
        'reservationsChart', // canvas id
        this.chartData.reservations.labels,
        [
          {
            label: 'Daily Reservations',
            data: this.chartData.reservations.reservations,
            borderColor: 'rgba(13, 110, 253, 1)',
            backgroundColor: 'rgba(13, 110, 253, 0.1)',
            borderWidth: 2,
            tension: 0.4,
            pointBackgroundColor: 'rgba(13, 110, 253, 1)',
            pointBorderColor: '#fff',
            pointBorderWidth: 2,
            pointRadius: 4
          }
        ],
        'Daily Reservations Trend (Last 7 Days)'
      );
    },

    // Handle API errors
    handleError(error) {
      console.error('Dashboard error:', error);
      
      if (error.response?.status === 401) {
        this.$store.commit('clearAuth');
        this.redirectWithError('Authentication error. Please log in again.', '/login');
      } else if (error.response?.status === 403) {
        this.redirectWithError('You do not have admin privileges.', '/');
      } else {
        this.error = error.response?.data?.error || 'Failed to load dashboard data';
      }
    },

    // Redirect with error message
    redirectWithError(message, path) {
      this.error = message;
      this.loading = false;
      setTimeout(() => this.$router.push(path), 2000);
    },

    // Cleanup charts on component destruction
    cleanupCharts() {
      if (this.lotsChart) this.lotsChart.destroy();
      if (this.reservationsChart) this.reservationsChart.destroy();
    }
  }
};
</script>
