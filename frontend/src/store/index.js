import { createStore } from 'vuex'
import api from '../services/api'

export default createStore({
  state: {
    user: null,
    token: localStorage.getItem('token') || null,
    role: localStorage.getItem('role') || null, 
    errorMessage: null,
    successMessage: null
  },
  mutations: {
    setAuth(state, { user, token, role }) {
      state.user = user
      state.token = token
      state.role = role
      
      // Store in localStorage for persistence
      localStorage.setItem('token', token)
      localStorage.setItem('role', role)
      localStorage.setItem('userId', user.id)
    },
    clearAuth(state) {
      state.user = null
      state.token = null
      state.role = null
      
      localStorage.removeItem('token')
      localStorage.removeItem('role')
      localStorage.removeItem('userId')
    }
  },
  actions: {

    // In login action method:
    async login({ commit }, credentials) {
      try {
        const response = await api.post('/login', credentials)
        
        const { token, email, role, username } = response.data
        const user = { email, username, id: response.data.id }
        
        // Store token and user info
        commit('setAuth', { user, token, role })
        
        // Also store in localStorage for persistence
        localStorage.setItem('token', token)
        localStorage.setItem('role', role)
        localStorage.setItem('email', email)
        localStorage.setItem('username', username)
        
        return { success: true }
      } catch (error) {
        return { 
          success: false, 
          message: error.response?.data?.error || 'Login failed, invalid credentials.'
        }
      }
    },
    
    async register({ commit }, userData) {
      try {
        await api.post('/register', userData)
        return { success: true }
      } catch (error) {
        return { 
          success: false, 
          message: error.response?.data?.error || 'Registration failed'
        }
      }
    },
    
    async logout({ commit }) {
      try {
        await api.post('/logout')
        commit('clearAuth')
        return { success: true }
      } catch (error) {
        // Still clear local auth even if API call fails
        commit('clearAuth')
        return { success: true }
      }
    }
  },
  getters: {
    isLoggedIn: state => !!state.token,
    isAdmin: state => state.role === 'admin',
    isUser: state => state.role === 'user',
    userId: state => state.user?.id
  }
})



