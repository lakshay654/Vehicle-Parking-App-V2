<template>
  <div class="history-page">
    <div class="card">
      <div class="card-header bg-primary-blue-light text-white d-flex justify-content-between align-items-center">
        <h4>Your Parking History</h4>
        <router-link to="/user" class="btn btn-secondary">
          <i class="fas fa-arrow-left"></i> Back to Dashboard
        </router-link>
      </div>
      <div class="card-body">
        <!-- Loading Indicator -->
        <div v-if="loading" class="text-center my-5">
          <div class="spinner-border text-primary" role="status">
            <span class="visually-hidden">Loading...</span>
          </div>
          <p class="mt-2">Loading your parking history...</p>
        </div>

        <!-- Error Message -->
        <div v-else-if="error" class="alert alert-danger" role="alert">
          <i class="fas fa-exclamation-triangle me-2"></i>
          {{ error }}
        </div>

        <template v-else>
          <!-- Summary Card -->
          <div class="card mb-4 bg-dark-light text-white">
            <div class="card-body">
              <div class="row">
                <div class="col-md-4 text-center">
                  <h5 class="text-white">Total Reservations</h5>
                  <h2 class="text-white">{{ reservations.length }}</h2>
                </div>
                <div class="col-md-4 text-center">
                  <h5 class="text-white">Active Reservations</h5>
                  <h2 class="text-white">{{ activeReservations.length }}</h2>
                </div>
                <div class="col-md-4 text-center">
                  <h5 class="text-white">Total Spent</h5>
                  <h2 class="text-white">₹ {{ totalSpent.toFixed(2) }}</h2>
                </div>
              </div>
            </div>
          </div>
          
          <!-- Parking History Chart -->
          <div class="card mb-4">
            <div class="card-header">
              <h5>Parking History Visualization</h5>
            </div>
            <div class="card-body">
              <div v-if="loadingChart" class="text-center my-3">
                <div class="spinner-border text-primary" role="status">
                  <span class="visually-hidden">Loading chart...</span>
                </div>
              </div>
              <div v-else-if="chartError" class="alert alert-warning">
                <i class="fas fa-exclamation-triangle me-2"></i>
                {{ chartError }}
              </div>
              <div v-else-if="chartData && chartData.labels.length === 0" class="text-center my-3">
                <p>No chart data available. Complete some parking sessions to see your history chart.</p>
              </div>
              <div v-else style="position: relative; height: 400px;">
                <canvas id="historyChart" ref="historyChart" height="400"></canvas>
              </div>
            </div>
          </div>
          <!-- Export CSV Button -->
          <div class="export-section mb-4">
            <button @click="exportHistory" class="btn btn-success" :disabled="exportLoading || reservations.length === 0">
              <i class="fas fa-download me-1" v-if="!exportLoading"></i>
              <i class="fas fa-spinner fa-spin me-1" v-if="exportLoading"></i>
              {{ exportLoading ? (exportStatus || 'Exporting...') : 'Export History to CSV' }}
            </button>
            <small class="text-muted d-block mt-1">
              {{ reservations.length === 0 ? 'No data available to export' : 'Download your complete parking history as CSV file.' }}
              {{ exportStatus ? ` Status: ${exportStatus}` : '' }}
            </small>
          </div>          
          
          <!-- History Table -->
          <h5 class="mb-3">Detailed History</h5>

          <div v-if="reservations.length > 0" class="table-responsive">
            <table class="table table-hover">
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Parking Lot</th>
                  <th>Spot #</th>
                  <th>Start Time</th>
                  <th>End Time</th>
                  <th>Duration</th>
                  <th>Cost</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="res in reservations" :key="res.id" :class="{'table-warning': !res.leaving_timestamp}">
                  <td>{{ formatDate(res.parking_timestamp) }}</td>
                  <td>{{ res.lot.location_name }}</td>
                  <td>{{ res.spot.spot_number }}</td>
                  <td>{{ formatDateTime(res.parking_timestamp) }}</td>
                  <td>
                    <span v-if="res.leaving_timestamp">{{ formatDateTime(res.leaving_timestamp) }}</span>
                    <span v-else class="badge bg-info">Active</span>
                  </td>
                  <td>
                    <span v-if="res.leaving_timestamp">{{ res.duration_hours.toFixed(2) }} hrs</span>
                    <span v-else class="badge bg-info">In Progress</span>
                  </td>
                  <td>
                    <span v-if="res.leaving_timestamp">₹ {{ res.parking_cost.toFixed(2) }}</span>
                    <span v-else class="badge bg-info">In Progress</span>
                  </td>
                  <td>
                    <span v-if="res.leaving_timestamp" class="badge bg-success">Completed</span>
                    <span v-else class="badge bg-warning">Active</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <div v-else class="alert alert-info">

            <h5>No parking history</h5>
            <p>You haven't parked any vehicles yet. Book a parking spot to see your history here.</p>
            <router-link to="/book-spot" class="btn btn-primary">
              <i class="fas fa-car-side"></i> Book a Spot
            </router-link>
          </div>
        </template>
      </div>
    </div>
  </div>
</template>

<script>
import api from '@/services/api'
import { createLineChart } from '@/utils/charts'
import { formatDate, formatDateTime } from '@/utils/format'

export default {
  name: 'HistoryUser',
  data() {
    return {
      reservations: [],
      totalSpent: 0,
      loading: true,
      error: null,
      chartData: null,
      loadingChart: true,
      chartError: null,
      chart: null,
      exportLoading: false,
      exportStatus:'',
    };
  },
  computed: {
    activeReservations() {
      return this.reservations.filter(res => !res.leaving_timestamp);
    },
    completedReservations() {
      return this.reservations.filter(res => res.leaving_timestamp);
    }
  },
  async mounted() {
    try {
      this.loading = true;
      // Fetch history data
      await this.fetchHistory();
      
      // Always try to fetch chart data
      await this.fetchChartData();
      
    } catch (error) {
      console.error('Error initializing history page:', error);
    } finally {
      this.loading = false;
    }
  },
  beforeUnmount() {
    // Destroy chart when component unmounts
    if (this.chart) {
      this.chart.destroy();
    }
  },
  methods: {
    async fetchHistory() {
      try {
        const response = await api.get('/api/user/history');
        this.reservations = response.data.reservations;
        this.totalSpent = response.data.total_spent;
      } catch (error) {
        console.error('Error fetching history:', error);
        this.error = 'Failed to load parking history. Please try again later.';
      }
    },
    
    async fetchChartData() {
      this.loadingChart = true;
      this.chartError = null;
      
      try {
        console.log('Fetching chart data...');
        const response = await api.get('/api/user/chart-data');
        console.log('Chart data response:', response.data);

        this.chartData = response.data.history;
        
        // Create chart once data is available
        // await this.$nextTick();
        setTimeout(() => {
          this.createChart();
        }, 100);
        
      } catch (error) {
        console.error('Error fetching chart data:', error);
        this.chartError = 'Failed to load chart data. Using sample data.';
        
        // await this.$nextTick();
        setTimeout(() => {
          this.createChart();
        }, 100);
      } finally {
        this.loadingChart = false;
      }
    },

    createChart() {
      if (!this.chartData || !this.$refs.historyChart) {
        console.error('Chart data or canvas not available');
        return;
      }

      // Destroy previous chart if it exists
      if (this.chart) {
        this.chart.destroy();
      }

      // Use the utility function
      this.chart = createLineChart(
        'historyChart', // canvas id
        this.chartData.labels,
        [
          {
            label: 'Duration (hours)',
            data: this.chartData.durations,
            borderWidth: 2,
            tension: 0.4,
            pointBackgroundColor: 'rgba(13, 110, 253, 1)',
            pointBorderColor: '#fff',
            pointBorderWidth: 2,
            pointRadius: 4,
            yAxisID: 'y'
          },
          {
            label: 'Cost (₹)',
            data: this.chartData.costs,
            borderWidth: 2,
            tension: 0.4,
            pointBackgroundColor: 'red',
            pointBorderColor: 'red', //red color
            pointBorderWidth: 2,
            pointRadius: 2,
            yAxisID: 'y1'
          }
        ],
        'Parking Duration vs Cost Over Time'
      );
    },
    
    async exportHistory() {
      try {
        this.exportLoading = true;
        this.exportStatus = 'Initiating export...';
        
        // Initiate the export task
        const response = await api.post('/api/user/export-history-csv');
        const taskId = response.data.task_id;
        
        this.exportStatus = 'Export started, processing...';
        
        // Poll for task status
        await this.pollExportStatus(taskId);
        
      } catch (error) {
        console.error('Export failed:', error);
        this.exportStatus = '';
        
        if (error.response?.status === 404) {
          alert('No parking history found to export.');
        } else {
          alert('Export failed. Please try again later.');
        }
      } finally {
        this.exportLoading = false;
      }
    },

    async pollExportStatus(taskId) {
      const maxAttempts = 60; // Maximum 5 minutes (60 * 5 seconds)
      let attempts = 0;
      
      const checkStatus = async () => {
        try {
          attempts++;
          const response = await api.get(`/api/user/export-status/${taskId}`);
          const status = response.data;
          
          this.exportStatus = status.message || 'Processing...';
          
          if (status.status === 'SUCCESS') {
            // Download the file
            this.exportStatus = 'Downloading file...';
            await this.downloadFile(taskId, status.filename);
            this.exportStatus = '';
            alert('History exported successfully!');
          } else if (status.status === 'FAILURE') {
            throw new Error(status.message || 'Export failed');
          } else if (status.status === 'PENDING' || status.status === 'PROGRESS') {
            if (attempts < maxAttempts) {
              // Continue polling
              setTimeout(checkStatus, 5000); // Check every 5 seconds
            } else {
              throw new Error('Export timeout - please try again');
            }
          }
        } catch (error) {
          this.exportStatus = '';
          throw error;
        }
      };
      
      await checkStatus();
    },

    async downloadFile(taskId, filename) {
      try {
        const response = await api.get(`/api/user/download-csv/${taskId}`, {
          responseType: 'blob'
        });
        
        const blob = new Blob([response.data], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        
        const link = document.createElement('a');
        link.href = url;
        link.download = filename || `parking_history_${new Date().toISOString().slice(0, 19).replace(/[:-]/g, '')}.csv`;
        document.body.appendChild(link);
        link.click();
        
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);
      } catch (error) {
        console.error('Download failed:', error);
        throw new Error('File download failed');
      }
    },
    formatDateTime,
    formatDate
  }
};  
</script>