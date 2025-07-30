<template>
  <!-- Main navigation -->
  <nav class="navbar navbar-expand-lg">
    <div class="container">
      <router-link class="navbar-brand" to="/">
        <img src="@/assets/images/car-logo.gif" alt="Car Logo" width="50" height="30" class="d-inline-block align-text-top me-2">
        PARK<span class="text-primary-blue">EASY</span>
      </router-link>
      <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav" 
              aria-controls="navbarNav" aria-expanded="false" aria-label="Toggle navigation">
        <span class="navbar-toggler-icon"></span>
      </button>
      <div class="collapse navbar-collapse" id="navbarNav">
        <ul class="navbar-nav mx-auto">
          <template v-if="isLoggedIn">
            <template v-if="isAdmin">
              <!-- Admin Navigation -->
              <li class="nav-item">
                <router-link class="nav-link" to="/admin">
                  Dashboard
                </router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/admin/parking-lots">
                  Parking Lots
                </router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/admin/users">
                  Users
                </router-link>
              </li>
            </template>
            <template v-else>
              <!-- User Navigation -->
              <li class="nav-item">
                <router-link class="nav-link" to="/user">
                  Dashboard
                </router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/user/book">
                  Book Spot
                </router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/user/history">
                  History
                </router-link>
              </li>
            </template>
          </template>
          <template v-else>
            <li class="nav-item">
              <router-link class="nav-link" to="/">Home</router-link>
            </li>
          </template>
        </ul>
        
        <div class="d-flex">
          <template v-if="isLoggedIn">
            <button @click.prevent="handleLogout" class="btn btn-outline-primary">
              Logout
            </button>
          </template>
          <template v-else>
            <router-link to="/login" class="btn btn-primary">
              Login
            </router-link>
            <router-link to="/register" class="btn btn-outline-primary ms-2">
              Register
            </router-link>
          </template>
        </div>
      </div>
    </div>
  </nav>
  
</template>

<script>
import { mapGetters, mapActions } from 'vuex'

export default {
  name: 'NavBar',
  computed: {
    ...mapGetters(['isLoggedIn', 'isAdmin'])
  },
  methods: {
    ...mapActions(['logout']),
    async handleLogout() {
      try {
        await this.logout()
        this.$router.push('/login')
      } catch (error) {
        console.error('Logout failed:', error)
      }
    }
  }
}
</script>
