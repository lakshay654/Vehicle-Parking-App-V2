import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import store from './store'
import './assets/main.css'

// Import toast notification plugin (example using vue-toastification)
import Toast from "vue-toastification";
import "vue-toastification/dist/index.css";

// Create the Vue app
const app = createApp(App);

app.use(store);
app.use(router);

// Use toast notification plugin
app.use(Toast, {
  transition: "Vue-Toastification__bounce",
  maxToasts: 3,
  newestOnTop: true
})

// Mount the app
app.mount("#app");