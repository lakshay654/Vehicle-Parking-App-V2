<template>
  <div id="app">
    <NavBar />
    <div class="container mt-4">
      <router-view />
    </div>
    <footer class="bg-light text-center text-muted py-4 mt-5">
      <div class="container">
        <p>&copy;2025 ParkEasy. All rights reserved.</p>
      </div>
    </footer>
  </div>
</template>

<script>
import NavBar from '@/components/NavBar.vue'
import HomeView from "./views/HomeView.vue";

export default {
  name: 'App',
  components: {
    NavBar,
    HomeView
  }
}
</script>
