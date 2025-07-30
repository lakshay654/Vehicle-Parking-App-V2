import { createRouter, createWebHistory } from 'vue-router'
// Import views
import Home from '@/views/HomeView.vue'
import Login from '@/views/LoginView.vue'
import Register from '@/views/RegisterView.vue'
import AdminDashboard from '@/views/admin/DashboardAdmin.vue'
import AdminParkingLots from '@/views/admin/ParkingLots.vue'
import AdminUsers from '@/views/admin/UsersAdmin.vue'
import ParkingLotForm from '@/views/admin/ParkingLotForm.vue'
import ParkingSpots from '@/views/admin/ParkingSpots.vue'
import UserDashboard from '@/views/user/DashboardUser.vue'
import UserBookSpot from '@/views/user/BookSpot.vue'
import UserHistory from '@/views/user/HistoryUser.vue'


// admin function to check if the user is an admin
function isAdmin(to, from, next) {
  const userRole = localStorage.getItem('role')
  const token = localStorage.getItem('token')

  if ( token && userRole === 'admin') {
    next()
  } else {
    next({ name: 'Home' }) // Redirect to home if not admin
  }
}

// user function to check if the user is logged in
function isUser(to, from, next) {
  const token = localStorage.getItem('token')
  
  if (token) {
    next()
  } else {
    next({ name: 'Login' }) // Redirect to login if not logged in
  }
}

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home
  },
  {
    path: '/login',
    name: 'Login',
    component: Login
  },
  {
    path: '/register',
    name: 'Register',
    component: Register
  },
  // Admin routes
  {
    path: '/admin',
    name: 'AdminDashboard',
    component: AdminDashboard,
    beforeEnter: isAdmin,
  },
  {
    path: '/admin/parking-lots',
    name: 'AdminParkingLots',
    component: AdminParkingLots,
    beforeEnter: isAdmin
  },
  {
    path: '/admin/users',
    name: 'AdminUsers',
    component: AdminUsers,
    beforeEnter: isAdmin
  },

  {
    path: '/admin/parking-lots/:id',
    name: 'AdminParkingSpots',
    component: ParkingSpots,
    props: true,
    beforeEnter: isAdmin
  },
  {
    path: '/admin/parking-lot/add',
    name: 'AddParkingLot',
    component: ParkingLotForm,
    beforeEnter: isAdmin
  },
  {
    path: '/admin/parking-lot/edit/:id',
    name: 'EditParkingLot',
    component: ParkingLotForm,
    props: true,
    beforeEnter: isAdmin
  },
  // User routes
  {
    path: '/user',
    name: 'UserDashboard',
    component: UserDashboard,
    beforeEnter: isUser
  },
  {
    path: '/user/book',
    name: 'UserBookSpot',
    component: UserBookSpot,
    beforeEnter: isUser
  },
  {
    path: '/user/history',
    name: 'UserHistory',
    component: UserHistory,
    beforeEnter: isUser
  }
]

const router = createRouter({
history: createWebHistory(),
routes
})

export default router