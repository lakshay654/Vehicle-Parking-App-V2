<template>
  <div class="users-management">
    <h2 class="mb-4">User Management</h2>

    <!-- Search and Filter -->
    <div class="card mb-4">
      <div class="card-body">
        <div class="row g-3">
          <div class="col-md-6">
            <div class="input-group">
              <span class="input-group-text"><i class="fas fa-search"></i></span>
              <input 
                type="text" 
                class="form-control" 
                placeholder="Search by username or email" 
                v-model="searchTerm"
              >
            </div>
          </div>
          <div class="col-md-3">
            <select class="form-select" v-model="filterStatus">
              <option value="all">All Users</option>
              <option value="active">Active Users</option>
              <option value="blocked">Blocked Users</option>
            </select>
          </div>
          <div class="col-md-3">
            <select class="form-select" v-model="sortBy">
              <option value="id">Sort By</option>
              <option value="username">Sort by Username</option>
              <option value="email">Sort by Email</option>
              <option value="created_at">Sort by Registration Date</option>
            </select>
          </div>
        </div>
      </div>
    </div>

    <!-- Loading Indicator -->
    <div v-if="loading" class="text-center my-5">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
      <p class="mt-2">Loading users...</p>
    </div>

    <!-- Error Message -->
    <div v-else-if="error" class="alert alert-danger" role="alert">
      <i class="fas fa-exclamation-triangle me-2"></i>
      {{ error }}
    </div>

    <div v-else class="card">
      <div class="card-header bg-primary-blue-light text-white">
        <div class="d-flex justify-content-between align-items-center">
          <h4 class="mb-0">Registered Users</h4>
        </div>
      </div>

      <div class="card-body p-0">
        <div class="table-responsive">
          <table class="table table-hover mb-0">
            <thead>
              <tr>
                <th>ID</th>
                <th>Username</th>
                <th>Email</th>
                <th>Registration Date</th>
                <th>Active Reservations</th>
                <th>Total Reservations</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="filteredUsers.length === 0">
                <td colspan="7" class="text-center py-4">No users found</td>
              </tr>
              <tr v-for="user in filteredUsers" :key="user.id">
                <td>{{ user.id }}</td>
                <td>{{ user.username }}</td>
                <td>{{ user.email }}</td>
                <td>{{ formatDate(user.createdAt) }}</td>
                <td>
                  <span 
                    :class="user.activeReservations > 0 ? 'badge bg-success' : 'badge bg-secondary'"
                  >
                    {{ user.activeReservations }}
                  </span>
                </td>
                <td>{{ user.reservationCount || 0 }}</td>
                <td>
                  <button 
                    class="btn btn-sm btn-info me-2"
                    @click="viewUserDetails(user.id)"
                  >
                    <i class="fas fa-info-circle"></i> Details
                  </button>
                  <button 
                    class="btn btn-sm btn-warning me-2"
                    @click="toggleUserStatus(user)"
                  >
                    <i class="fas fa-ban"></i> {{ user.isBlocked ? 'Unblock' : 'Block' }}
                  </button>
                  <button 
                    class="btn btn-sm btn-danger"
                    @click="confirmDeleteUser(user)"
                  >
                    <i class="fas fa-trash"></i> Delete
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- User Details Modal -->
    <div class="modal fade" id="userDetailsModal" tabindex="-1" ref="userDetailsModal">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header bg-primary-blue-light text-white">
            <h5 class="modal-title">User Details: {{ userDetails?.username }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <div v-if="loadingDetails" class="text-center my-4">
              <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Loading...</span>
              </div>
            </div>
            <div v-else-if="userDetails">
              <div class="row">
                <div class="col-md-6">
                  <h6>User Information</h6>
                  <p><strong>ID:</strong> {{ userDetails.id }}</p>
                  <p><strong>Username:</strong> {{ userDetails.username }}</p>
                  <p><strong>Email:</strong> {{ userDetails.email }}</p>
                  <p><strong>Registration Date:</strong> {{ formatDate(userDetails.createdAt) }}</p>
                  <p>
                    <strong>Status:</strong> 
                    <span :class="userDetails.isBlocked ? 'badge bg-danger' : 'badge bg-success'">
                      {{ userDetails.isBlocked ? 'Blocked' : 'Active' }}
                    </span>
                  </p>
                </div>
                <div class="col-md-6">
                  <h6>Reservation Statistics</h6>
                  <p><strong>Active Reservations:</strong> {{ userDetails.activeReservations }}</p>
                  <p><strong>Total Reservations:</strong> {{ userDetails.totalReservations }}</p>
                  <p><strong>Total Spent:</strong> ₹{{ userDetails.totalSpent || 0 }}</p>
                </div>
              </div>
              
              <!-- Active Reservations Section -->
              <div v-if="userDetails.activeReservations > 0">
                <h6 class="mt-4">Active Reservations</h6>
                <div class="table-responsive">
                  <table class="table table-sm table-bordered">
                    <thead>
                      <tr>
                        <th>Reservation ID</th>
                        <th>Parking Lot</th>
                        <th>Spot #</th>
                        <th>Since</th>
                        <th>Duration</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="res in userDetails.reservations.filter(r => !r.leavingTimestamp)" :key="res.id">
                        <td>{{ res.id }}</td>
                        <td>{{ res.parkingLotName }}</td>
                        <td>{{ res.spotNumber }}</td>
                        <td>{{ formatDateTime(res.parkingTimestamp) }}</td>
                        <td>{{ formatDuration(res.parkingTimestamp) }}</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
              
              <!-- Reservation History -->
              <div v-if="userDetails.reservations && userDetails.reservations.length > 0">
                <h6 class="mt-4">Reservation History</h6>
                <div class="table-responsive">
                  <table class="table mb-0">
                    <thead>
                      <tr>
                        <th>ID</th>
                        <th>Parking Lot</th>
                        <th>Spot</th>
                        <th>Entry</th>
                        <th>Exit</th>
                        <th>Cost</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="res in userDetails.reservations" :key="res.id">
                        <td>{{ res.id }}</td>
                        <td>{{ res.parkingLotName }}</td>
                        <td>{{ res.spotNumber }}</td>
                        <td>{{ formatDateTime(res.parkingTimestamp) }}</td>
                        <td>{{ res.leavingTimestamp ? formatDateTime(res.leavingTimestamp) : 'Active' }}</td>
                        <td>{{ res.parkingCost ? `₹${res.parkingCost.toFixed(2)}` : '-' }}</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
              <div v-else class="alert alert-info mt-3">
                No reservation history for this user.
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
            <button 
              v-if="userDetails" 
              type="button" 
              :class="userDetails.isBlocked ? 'btn btn-success' : 'btn btn-warning'"
              @click="toggleUserStatus(userDetails)"
            >
              {{ userDetails.isBlocked ? 'Unblock User' : 'Block User' }}
            </button>
            <button 
              v-if="userDetails" 
              type="button" 
              class="btn btn-danger"
              @click="confirmDeleteUser(userDetails)"
            >
              Delete User
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Confirmation Modal for Block/Unblock -->
    <div class="modal fade" id="confirmModal" tabindex="-1" ref="confirmModal">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header" :class="selectedUser?.isBlocked ? 'bg-success text-white' : 'bg-warning text-white'">
            <h5 class="modal-title">{{ selectedUser?.isBlocked ? 'Unblock' : 'Block' }} User Confirmation</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <p>
              Are you sure you want to {{ selectedUser?.isBlocked ? 'unblock' : 'block' }} 
              <strong>{{ selectedUser?.username }}</strong>?
            </p>
            <p v-if="!selectedUser?.isBlocked">
              Blocking this user will prevent them from logging in or using the system until unblocked.
            </p>
            <p v-else>
              This will allow the user to log in and use the system again.
            </p>
            <div v-if="selectedUser && !selectedUser.isBlocked && selectedUser.activeReservations > 0" 
                 class="alert alert-danger">
              <i class="fas fa-exclamation-triangle me-2"></i>
              This user has {{ selectedUser.activeReservations }} active reservations.
              They must be completed before the user can be blocked.
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
            <button 
              type="button" 
              :class="selectedUser?.isBlocked ? 'btn btn-success' : 'btn btn-warning'"
              @click="updateUserStatus"
              :disabled="updating || (selectedUser && !selectedUser.isBlocked && selectedUser.activeReservations > 0)"
            >
              <span v-if="updating" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
              {{ selectedUser?.isBlocked ? 'Confirm Unblock' : 'Confirm Block' }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Confirmation Modal for Delete -->
    <div class="modal fade" id="deleteModal" tabindex="-1" ref="deleteModal">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header bg-danger text-white">
            <h5 class="modal-title">Delete User Confirmation</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <p>
              Are you sure you want to delete user <strong>{{ selectedUser?.username }}</strong>?
            </p>
            <p>
              <strong>Warning:</strong> This action cannot be undone. All user data including reservation history will be permanently deleted.
            </p>
            <div v-if="selectedUser && selectedUser.activeReservations > 0" 
                 class="alert alert-danger">
              <i class="fas fa-exclamation-triangle me-2"></i>
              This user has {{ selectedUser.activeReservations }} active reservations.
              They must be completed before the user can be deleted.
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
            <button 
              type="button" 
              class="btn btn-danger"
              @click="deleteUser"
              :disabled="deleting || (selectedUser && selectedUser.activeReservations > 0)"
            >
              <span v-if="deleting" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
              Confirm Delete
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { formatDate, formatDateTime, formatDuration } from '@/utils/format'
import api from '@/services/api'
import { Modal } from 'bootstrap'

export default {
  name: 'UsersManagement',
  data() {
    return {
      users: [],
      loading: true,
      error: null,
      searchTerm: '',
      filterStatus: 'all',
      sortBy: 'id',
      selectedUser: null,
      userDetails: null,
      loadingDetails: false,
      updating: false,
      deleting: false,
      userDetailsModal: null,
      confirmModal: null,
      deleteModal: null,
    };
  },
  computed: {
    filteredUsers() {
      let result = [...this.users];
      
      // Filter by search term
      if (this.searchTerm) {
        const term = this.searchTerm.toLowerCase();
        result = result.filter(user => 
          user.username.toLowerCase().includes(term) || 
          user.email.toLowerCase().includes(term)
        );
      }
      
      // Filter by status
      if (this.filterStatus === 'active') {
        result = result.filter(user => !user.isBlocked);
      } else if (this.filterStatus === 'blocked') {
        result = result.filter(user => user.isBlocked);
      }
      
      // Sort results
      result.sort((a, b) => {
        if(this.sortBy === 'id') {
          return a.id - b.id;
        }
        if (this.sortBy === 'email') {
          return a.email.localeCompare(b.email);
        } else if (this.sortBy === 'created_at') {
          return new Date(b.createdAt) - new Date(a.createdAt);
        } else {
          return a.username.localeCompare(b.username);
        }
      });
      
      return result;
    }
  },
  mounted() {
    this.fetchUsers();
    this.userDetailsModal = new Modal(this.$refs.userDetailsModal);
    this.confirmModal = new Modal(this.$refs.confirmModal);
    this.deleteModal = new Modal(this.$refs.deleteModal);
  },
  methods: {
    async fetchUsers() {
      this.loading = true;
      this.error = null;
      
      try {
        const response = await api.get('/api/admin/users');
        this.users = response.data.map(user => ({
          id: user.id,
          username: user.username,
          email: user.email,
          isBlocked: user.is_blocked,
          createdAt: user.created_at,
          reservationCount: user.total_reservations,
          activeReservations: user.active_reservations,
          totalSpent: user.total_spent || 0
        }));
      } catch (error) {
        console.error('Error  fetching users:', error);
        this.error = 'Failed to load users. Please try again later.';
      } finally {
        this.loading = false;
      }
    },
    toggleUserStatus(user) {
      this.selectedUser = user;
      // Close detail modal if open
      if (this.userDetailsModal._isShown) {
        this.userDetailsModal.hide();
      }
      this.confirmModal.show();
    },
    async updateUserStatus() {
      if (!this.selectedUser) return;
      
      // Don't allow blocking users with active reservations
      if (!this.selectedUser.isBlocked && this.selectedUser.activeReservations > 0) {
        alert('Cannot block a user with active reservations');
        return;
      }
      
      this.updating = true;
      
      try {
        await api.put(`/api/admin/user/block/${this.selectedUser.id}`, {
          blocked: !this.selectedUser.isBlocked
        });
        
        // Update local user data
        this.selectedUser.isBlocked = !this.selectedUser.isBlocked;
        
        // Reload users
        await this.fetchUsers();
        
        // Close modal
        this.confirmModal.hide();
        
      } catch (error) {
        console.error('Error updating user status:', error);
        alert('Failed to update user status. Please try again.');
      } finally {
        this.updating = false;
      }
    },
    confirmDeleteUser(user) {
      this.selectedUser = user;
      // Close detail modal if open
      if (this.userDetailsModal._isShown) {
        this.userDetailsModal.hide();
      }
      this.deleteModal.show();
    },
    async deleteUser() {
      if (!this.selectedUser) return;
      
      // Don't allow deleting users with active reservations
      if (this.selectedUser.activeReservations > 0) {
        alert('Cannot delete a user with active reservations');
        return;
      }
      
      this.deleting = true;
      
      try {
        await api.delete(`/api/admin/user/${this.selectedUser.id}`);
        
        // Remove user from list
        this.users = this.users.filter(u => u.id !== this.selectedUser.id);
        
        // Close modal
        this.deleteModal.hide();
        
      } catch (error) {
        console.error('Error deleting user:', error);
        alert('Failed to delete user. Please try again.');
      } finally {
        this.deleting = false;
      }
    },
    async viewUserDetails(userId) {
      this.loadingDetails = true;
      this.userDetails = null;
      this.userDetailsModal.show();
      
      try {
        const response = await api.get(`/api/admin/user/${userId}`);
        const user = this.users.find(u => u.id === userId);
        
        // Format user data for the modal
        this.userDetails = {
          id: userId,
          username: user.username,
          email: user.email,
          isBlocked: user.isBlocked,
          role: user.role || 'user',
          createdAt: user.createdAt,
          activeReservations: user.activeReservations,
          totalReservations: user.reservationCount,
          totalSpent: user.totalSpent,
          reservations: response.data.reservations || []
        };
      } catch (error) {
        console.error('Error fetching user details:', error);
        alert('Failed to load user details. Please try again.');
      } finally {
        this.loadingDetails = false;
      }
    },
    formatDate,
    formatDateTime,
    formatDuration
  }
};
</script>
