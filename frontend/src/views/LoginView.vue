<template>
  <div class="row justify-content-center">
    <div class="col-lg-5 col-md-7">
      <div class="card shadow-sm mb-4 fade-in">
        <div class="card-header bg-white">
          <h4 class="mb-0">Access Your Account</h4>
        </div>
        <div class="card-body">
          <div v-if="error" class="alert alert-danger alert-dismissible fade show" role="alert">
            <i class="fas fa-exclamation-circle me-2"></i>
            {{ error }}
            <button type="button" class="btn-close" @click="error = null" aria-label="Close"></button>
          </div>
          
          <form @submit.prevent="handleLogin">
            <div class="mb-4">
              <label for="email" class="form-label">Email</label>
              <div class="input-group">
                <span class="input-group-text bg-light-blue border-end-0">
                  <i class="fas fa-envelope text-primary-blue"></i>
                </span>
                <input 
                  type="email" 
                  class="form-control border-start-0" 
                  id="email" 
                  v-model="email"
                  placeholder="Enter your email"
                  required
                >
              </div>
            </div>
            
            <div class="mb-4">
              <label for="password" class="form-label">Password</label>
              <div class="input-group">
                <span class="input-group-text bg-light-blue border-end-0">
                  <i class="fas fa-lock text-primary-blue"></i>
                </span>
                <input 
                  type="password" 
                  class="form-control border-start-0" 
                  id="password" 
                  v-model="password"
                  placeholder="Enter your password"
                  required
                >
              </div>
            </div>
            
            <div class="d-grid">
              <button type="submit" class="btn btn-primary btn-lg" :disabled="loading">
                <span v-if="loading" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                Sign In
              </button>
            </div>
          </form>
        </div>
        <div class="card-footer bg-white text-center py-3">
          <p class="mb-0">Don't have an account? <router-link to="/register" class="text-primary-blue fw-bold">Create Account</router-link></p>
        </div>
      </div>
      
      <!-- Security Notice Card -->
      <div class="card bg-light-blue border-0 shadow-sm text-center fade-in">
        <div class="card-body py-3">
          <div class="d-flex align-items-center justify-content-center">
            <i class="fas fa-shield-alt text-primary-blue me-2"></i>
            <span>Your connection to ParkEasy is secure and encrypted</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { mapActions } from 'vuex'

export default {
  name: 'Login',
  data() {
    return {
      email: '',
      password: '',
      error: null,
      loading: false
    }
  },
  methods: {
    ...mapActions(['login']),
    async handleLogin() {
      this.loading = true
      this.error = null
      
      const result = await this.login({
        email: this.email,
        password: this.password
      })
      
      this.loading = false
      
      if (result.success) {
        // Redirect based on role
        const role = localStorage.getItem('role')
        if (role === 'admin') {
          this.$router.push('/admin')
        } else {
          this.$router.push('/user')
        }
      } else {
        this.error = result.message
      }
    }
  }
}
</script>