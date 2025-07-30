<template>
  <div class="row justify-content-center">
    <div class="col-lg-5 col-md-7">
      <div class="card shadow-sm mb-4 fade-in">
        <div class="card-header bg-white">
          <h4 class="mb-0">Create Your Account</h4>
        </div>
        <div class="card-body py-4">
          <p class="text-medium-text mb-4">Join ParkEasy for seamless parking management</p>
          
          <div v-if="error" class="alert alert-danger alert-dismissible fade show" role="alert">
            <i class="fas fa-exclamation-circle me-2"></i>
            {{ error }}
            <button type="button" class="btn-close" @click="error = null" aria-label="Close"></button>
          </div>
          
          <div v-if="success" class="alert alert-success alert-dismissible fade show" role="alert">
            <i class="fas fa-check-circle me-2"></i>
            {{ success }}
            <button type="button" class="btn-close" @click="success = null" aria-label="Close"></button>
          </div>
          
          <form @submit.prevent="handleRegister">
            <div class="mb-3">
              <label for="username" class="form-label">Username</label>
              <div class="input-group">
                <span class="input-group-text bg-light-blue border-end-0">
                  <i class="fas fa-user text-primary-blue"></i>
                </span>
                <input 
                  type="text" 
                  class="form-control border-start-0" 
                  id="username" 
                  v-model="username" 
                  placeholder="Choose a username"
                  required
                  :class="{ 'is-invalid': validationErrors.username }"
                />
              </div>
              <div class="form-text" v-if="!validationErrors.username">Must be at least 3 characters long</div>
              <div v-if="validationErrors.username" class="invalid-feedback d-block">
                {{ validationErrors.username }}
              </div>
            </div>
            
            <div class="mb-3">
              <label for="email" class="form-label">Email Address</label>
              <div class="input-group">
                <span class="input-group-text bg-light-blue border-end-0">
                  <i class="fas fa-envelope text-primary-blue"></i>
                </span>
                <input 
                  type="email" 
                  class="form-control border-start-0" 
                  id="email" 
                  v-model="email" 
                  placeholder="your@email.com"
                  required
                  :class="{ 'is-invalid': validationErrors.email }"
                />
              </div>
              <div class="form-text" v-if="!validationErrors.email">We'll never share your email with anyone else</div>
              <div v-if="validationErrors.email" class="invalid-feedback d-block">
                {{ validationErrors.email }}
              </div>
            </div>
            
            <div class="mb-3">
              <label for="password" class="form-label">Password</label>
              <div class="input-group">
                <span class="input-group-text bg-light-blue border-end-0">
                  <i class="fas fa-lock text-primary-blue"></i>
                </span>
                <input 
                  :type="showPassword ? 'text' : 'password'" 
                  class="form-control border-start-0" 
                  id="password" 
                  v-model="password"
                  placeholder="Create a password" 
                  required
                  :class="{ 'is-invalid': validationErrors.password }"
                />
                <button class="btn btn-outline-secondary" type="button" @click="togglePassword">
                  <i :class="showPassword ? 'fas fa-eye-slash' : 'fas fa-eye'"></i>
                </button>
              </div>
              <div class="form-text" v-if="!validationErrors.password">Must be at least 6 characters long</div>
              <div v-if="validationErrors.password" class="invalid-feedback d-block">
                {{ validationErrors.password }}
              </div>
            </div>
            
            <div class="mb-4">
              <label for="confirmPassword" class="form-label">Confirm Password</label>
              <div class="input-group">
                <span class="input-group-text bg-light-blue border-end-0">
                  <i class="fas fa-check-circle text-primary-blue"></i>
                </span>
                <input 
                  :type="showConfirmPassword ? 'text' : 'password'" 
                  class="form-control border-start-0" 
                  id="confirmPassword" 
                  v-model="confirmPassword"
                  placeholder="Confirm your password" 
                  required
                  :class="{ 'is-invalid': validationErrors.confirmPassword }"
                />
                <button class="btn btn-outline-secondary" type="button" @click="toggleConfirmPassword">
                  <i :class="showConfirmPassword ? 'fas fa-eye-slash' : 'fas fa-eye'"></i>
                </button>
              </div>
              <div v-if="validationErrors.confirmPassword" class="invalid-feedback d-block">
                {{ validationErrors.confirmPassword }}
              </div>
            </div>
            
            <div class="mb-4">
              <div class="form-check">
                <input class="form-check-input" type="checkbox" id="terms" v-model="agreeTerms" required>
                <label class="form-check-label" for="terms">
                  I agree to the <a href="#" @click.prevent="showTerms" class="text-primary-blue">Terms of Service</a> and <a href="#" @click.prevent="showPrivacy" class="text-primary-blue">Privacy Policy</a>
                </label>
              </div>
            </div>
            
            <div class="d-grid">
              <button 
                type="submit" 
                class="btn btn-primary btn-lg" 
                :disabled="loading"
              >
                <span v-if="loading" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                Create Account
              </button>
            </div>
          </form>
        </div>
        <div class="card-footer bg-white text-center py-3">
          <p class="mb-0">Already have an account? <router-link to="/login" class="text-primary-blue fw-bold">Sign In</router-link></p>
        </div>
      </div>
      
      <!-- Security Notice Card -->
      <div class="card bg-light-blue border-0 shadow-sm text-center fade-in">
        <div class="card-body py-3">
          <div class="d-flex align-items-center justify-content-center">
            <i class="fas fa-shield-alt text-primary-blue me-2"></i>
            <span>Your information is securely encrypted</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from '@/services/api'

export default {
  name: 'Register',
  data() {
    return {
      username: '',
      email: '',
      password: '',
      confirmPassword: '',
      agreeTerms: false,
      showPassword: false,
      showConfirmPassword: false,
      loading: false,
      error: null,
      success: null,
      validationErrors: {}
    }
  },
  methods: {
    togglePassword() {
      this.showPassword = !this.showPassword
    },
    toggleConfirmPassword() {
      this.showConfirmPassword = !this.showConfirmPassword
    },
    validateForm() {
      this.validationErrors = {}
      let isValid = true
      
      // Validate username (at least 3 characters)
      if (this.username.length < 3) {
        this.validationErrors.username = 'Username must be at least 3 characters long'
        isValid = false
      }
      
      // Validate email format
      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
      if (!emailRegex.test(this.email)) {
        this.validationErrors.email = 'Please enter a valid email address'
        isValid = false
      }
      
      // Validate password strength (at least 6 characters with at least one number)
      if (this.password.length < 6) {
        this.validationErrors.password = 'Password must be at least 6 characters long'
        isValid = false
      } else if (!/\d/.test(this.password)) {
        this.validationErrors.password = 'Password must contain at least one number'
        isValid = false
      }
      
      // Validate password confirmation
      if (this.password !== this.confirmPassword) {
        this.validationErrors.confirmPassword = 'Passwords do not match'
        isValid = false
      }
      
      return isValid
    },
    async handleRegister() {
      // Reset messages
      this.error = null
      this.success = null
      
      // Validate form
      if (!this.validateForm()) {
        return
      }
      
      this.loading = true
      
      try {
        const response = await api.post('/register', {
          username: this.username,
          email: this.email,
          password: this.password
        })
        
        this.success = 'Account created successfully! You can now login.'
        
        // Reset form
        this.username = ''
        this.email = ''
        this.password = ''
        this.confirmPassword = ''
        this.agreeTerms = false
        
        // Redirect to login page after a delay
        setTimeout(() => {
          this.$router.push('/login')
        }, 2000)
        
      } catch (error) {
        if (error.response && error.response.data && error.response.data.error) {
          this.error = error.response.data.error
        } else {
          this.error = 'An error occurred during registration. Please try again.'
        }
      } finally {
        this.loading = false
      }
    },
    showTerms() {
      alert('Terms of Service would be displayed here.')
    },
    showPrivacy() {
      alert('Privacy Policy would be displayed here.')
    }
  }
}
</script>