<template>
  <div class="booking-page">
    <div class="card">
      <div class="card-header bg-primary-blue-light text-white">
        <h4>Available Parking Lots</h4>
      </div>

      <!-- Loading Indicator -->
      <div v-if="loading" class="text-center my-5">
        <div class="spinner-border text-primary" role="status">
          <span class="visually-hidden">Loading...</span>
        </div>
        <p class="mt-2">Loading parking lots...</p>
      </div>

      <!-- Error Message -->
      <div v-else-if="error" class="alert alert-danger mx-3 my-3" role="alert">
        <i class="fas fa-exclamation-triangle me-2"></i>
        {{ error }}
      </div>

      <!-- No Parking Lots -->
      <div v-else-if="!parkingLots || parkingLots.length === 0" class="alert alert-warning mx-3 my-3">
        <h5>No parking lots found</h5>
        <p>There are currently no parking lots available in the system.</p>
      </div>

      <template v-else>
        <!-- Search and Filter Section -->
        <div class="card mb-0">
          <div class="card-body border-bottom">
            <div class="row g-3">
              <div class="col-md-4">
                <div class="input-group">
                  <span class="input-group-text"><i class="fas fa-search"></i></span>
                  <input 
                    type="text" 
                    class="form-control" 
                    placeholder="Search by name or address" 
                    v-model="searchTerm"
                  >
                </div>
              </div>
              <div class="col-md-3">
                <select class="form-select" v-model="sortBy">
                  <option value="">Sort by</option>
                  <option value="location_name">Sort by Name</option>
                  <option value="price">Sort by Price</option>
                  <option value="available_spots">Sort by Available Spots</option>
                </select>
              </div>
              <div class="col-md-3">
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
        </div>

        <!-- Parking Lots -->
        <div class="card-body">
          <div class="alert alert-info">
            <p><i class="fas fa-info-circle"></i> <strong>Note:</strong> When you book a parking spot, the system will automatically assign you the first available spot in your chosen parking lot.</p>
          </div>
          
          <div class="row row-cols-1 row-cols-md-2 row-cols-lg-3 g-4">
            <div v-for="lot in filteredParkingLots" :key="lot.id" class="col">
              <div class="card h-100" :class="lot.available_spots > 0 ? 'border-success' : 'border-danger'">
                <div class="card-header text-white" :class="lot.available_spots > 0 ? 'bg-success' : 'bg-danger'">
                  <h5 class="mb-0">{{ lot.location_name }}</h5>
                </div>
                <div class="card-body">
                  <p><strong>Address:</strong> {{ lot.address }}</p>
                  <p><strong>Pin Code:</strong> {{ lot.pin_code }}</p>
                  <p><strong>Price per Hour:</strong> ₹ {{ lot.price.toFixed(2) }}</p>
                  <p>
                    <strong>Available Spots:</strong> 
                    <span :class="lot.available_spots > 0 ? 'badge bg-success' : 'badge bg-danger'">
                      {{ lot.available_spots > 0 ? `${lot.available_spots} / ${lot.number_of_spots}` : 'Full' }}
                    </span>
                  </p>
                  
                  <div class="d-grid gap-2 mt-3">
                    <button 
                      v-if="lot.available_spots > 0"
                      class="btn btn-primary w-100" 
                      @click="confirmBooking(lot)"
                      :disabled="bookingInProgress"
                    >
                      <i class="fas fa-parking"></i> Book a Spot
                    </button>
                    <button
                      v-else
                      class="btn btn-secondary w-100"
                      disabled
                    >
                      <i class="fas fa-ban"></i> No Spots Available
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </template>
    </div>

    <!-- Booking Confirmation Modal -->
    <div class="modal fade" id="confirmBookingModal" tabindex="-1" ref="confirmBookingModal">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header bg-primary text-white">
            <h5 class="modal-title">Confirm Booking</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <div v-if="selectedLot">
              <h5>Booking Details</h5>
              <p><strong>Location:</strong> {{ selectedLot.location_name }}</p>
              <p><strong>Address:</strong> {{ selectedLot.address }}</p>
              <p><strong>Price:</strong> ₹{{ selectedLot.price.toFixed(2) }} per hour</p>
              <p><strong>Available Spots:</strong> {{ selectedLot.available_spots }}</p>
              
              <div class="alert alert-info">
                <i class="fas fa-info-circle me-2"></i>
                Once booked, you must release the spot before booking another one. Charges will apply from the moment of booking until release.
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
            <button 
              type="button" 
              class="btn btn-primary"
              @click="bookSpot"
              :disabled="bookingInProgress"
            >
              <span v-if="bookingInProgress" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
              Confirm Booking
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Success Modal -->
    <div class="modal fade" id="successModal" tabindex="-1" ref="successModal">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header bg-success text-white">
            <h5 class="modal-title">Booking Successful</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <div v-if="bookingResult">
              <div class="text-center mb-4">
                <i class="fas fa-check-circle text-success" style="font-size: 3rem;"></i>
                <h4 class="mt-3">Your spot has been reserved!</h4>
              </div>
              
              <div class="card mb-3">
                <div class="card-body">
                  <h5 class="card-title">Booking Details</h5>
                  <p><strong>Parking Lot:</strong> {{ selectedLot?.location_name }}</p>
                  <p><strong>Spot Number:</strong> {{ bookingResult.spot_number }}</p>
                  <p><strong>Reservation ID:</strong> {{ bookingResult.reservation_id }}</p>
                  <p><strong>Hourly Rate:</strong> ₹{{ selectedLot?.price.toFixed(2) }}</p>
                </div>
              </div>
              
              <div class="alert alert-warning">
                <i class="fas fa-exclamation-triangle me-2"></i>
                <strong>Remember:</strong> You will be charged from this moment until you release the spot.
              </div>

              <div class="text-center">
                <p>Redirecting to dashboard in <strong>{{ redirectCountdown }}</strong> seconds...</p>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button @click="goToDashboard" class="btn btn-primary">Go to Dashboard Now</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from '@/services/api';
import { Modal } from 'bootstrap';

export default {
  name: 'BookSpot',
  data() {
    return {
      parkingLots: [],
      loading: true,
      error: null,
      searchTerm: '',
      sortBy: '',
      availableOnly: false,
      selectedLot: null,
      bookingInProgress: false,
      bookingResult: null,
      confirmBookingModal: null,
      successModal: null,
      redirectCountdown: 5,
      redirectTimer: null
    };
  },
  computed: {
    filteredParkingLots() {
      let result = [...this.parkingLots];
      
      // Filter by search term
      if (this.searchTerm) {
        const term = this.searchTerm.toLowerCase();
        result = result.filter(lot => 
          lot.location_name.toLowerCase().includes(term) || 
          lot.address.toLowerCase().includes(term)
        );
      }
      
      // Filter by available spots
      if (this.availableOnly) {
        result = result.filter(lot => lot.available_spots > 0);
      }
      
      // Sort results
      if (this.sortBy) {
        result.sort((a, b) => {
          if (this.sortBy === 'price') {
            return a.price - b.price;
          } else if (this.sortBy === 'available_spots') {
            return b.available_spots - a.available_spots;
          } else {
            return a.location_name.localeCompare(b.location_name);
          }
        });
      }
      
      return result;
    }
  },
  async mounted() {
    this.confirmBookingModal = new Modal(this.$refs.confirmBookingModal);
    this.successModal = new Modal(this.$refs.successModal);
    await this.checkForActiveReservation();
  },
  beforeUnmount() {
    // Clear countdown timer if component is unmounted
    if (this.redirectTimer) {
      clearInterval(this.redirectTimer);
    }
  },
  methods: {
    async checkForActiveReservation() {
      this.loading = true;
      this.error = null;
      
      try {
        // Try to fetch user dashboard data to check if there's an active reservation
        const dashboardResponse = await api.get('/api/user/dashboard');
        
        // If there's an active reservation, show error and redirect
        if (dashboardResponse.data.active_reservation) {
          this.error = 'You already have an active reservation. Please release it before booking a new spot.';
          setTimeout(() => {
            this.$router.push('/user');
          }, 3000);
          return;
        }
        
        // If no active reservation, proceed to fetch parking lots
        await this.fetchParkingLots();
        
      } catch (error) {
        console.error('Error checking reservation status:', error);
        await this.fetchParkingLots(); // Try to fetch parking lots anyway
      }
    },
    async fetchParkingLots() {
      this.loading = true;
      
      try {
        const response = await api.get('/api/user/parking-lots');
        this.parkingLots = response.data;
      } catch (error) {
        console.error('Error fetching parking lots:', error);
        if (error.response?.status === 400 && error.response?.data?.error?.includes('active reservation')) {
          // User already has an active reservation
          this.error = 'You already have an active reservation. Please release it before booking a new spot.';
          setTimeout(() => {
            this.$router.push('/user');
          }, 3000);
        } else {
          this.error = 'Failed to load parking lots. Please try again later.';
        }
      } finally {
        this.loading = false;
      }
    },
    
    confirmBooking(lot) {
      if (lot.available_spots === 0) {
        return;
      }
      
      this.selectedLot = lot;
      this.confirmBookingModal.show();
    },
    async bookSpot() {
      if (!this.selectedLot) {
        return;
      }
      
      this.bookingInProgress = true;
      
      try {
        const response = await api.post(`/api/user/book-spot/${this.selectedLot.id}`);
        
        this.bookingResult = response.data;
        
        // Hide confirmation modal and show success modal
        this.confirmBookingModal.hide();
        setTimeout(() => {
          this.successModal.show();
          this.startRedirectCountdown();
        }, 500);
        
      } catch (error) {
        console.error('Error booking spot:', error);
        alert('Failed to book spot: ' + (error.response?.data?.error || 'Unknown error'));
        this.confirmBookingModal.hide();
      } finally {
        this.bookingInProgress = false;
      }
    },
    startRedirectCountdown() {
      this.redirectCountdown = 3;
      this.redirectTimer = setInterval(() => {
        this.redirectCountdown--;
        
        if (this.redirectCountdown <= 0) {
          clearInterval(this.redirectTimer);
          
          // Clean up modal and backdrop before navigation
          this.successModal.hide();
          
          // Remove modal backdrop
          setTimeout(() => {
            const backdrop = document.querySelector('.modal-backdrop');
            if (backdrop) {
              backdrop.parentNode.removeChild(backdrop);
            }
            document.body.classList.remove('modal-open');
            document.body.style.paddingRight = '';
            document.body.style.overflow = '';
            
            this.$router.push('/user');
          }, 150);
        }
      }, 1000);
    },

    goToDashboard() {
      // Clear any existing timer
      if (this.redirectTimer) {
        clearInterval(this.redirectTimer);
        this.redirectTimer = null;
      }
      // Hide modal properly
      this.successModal.hide();
      
      // Remove modal backdrop and cleanup
      setTimeout(() => {
        const backdrop = document.querySelector('.modal-backdrop');
        if (backdrop) {
          backdrop.parentNode.removeChild(backdrop);
        }
        document.body.classList.remove('modal-open');
        document.body.style.paddingRight = '';
        document.body.style.overflow = '';
        
        // Navigate to dashboard
        this.$router.push('/user');
      }, 150);
    }

  }
};
</script>
