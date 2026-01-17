import { createStore } from 'vuex'
import api from '@/services/api'

export default createStore({
  state: {
    token: localStorage.getItem('token') || null,
    user: JSON.parse(localStorage.getItem('user')) || null,
    contracts: [],
    notifications: []
  },
  mutations: {
    setToken(state, token) {
      state.token = token
      localStorage.setItem('token', token)
    },
    setUser(state, user) {
      state.user = user
      localStorage.setItem('user', JSON.stringify(user))
    },
    clearAuth(state) {
      state.token = null
      state.user = null
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    },
    setContracts(state, contracts) {
      state.contracts = contracts
    },
    addContract(state, contract) {
      state.contracts.push(contract)
    },
    setNotifications(state, notifications) {
      state.notifications = notifications
    },
    addNotification(state, notification) {
      state.notifications.unshift(notification)
    },
    markNotificationRead(state, notificationId) {
      const notification = state.notifications.find(n => n.id === notificationId)
      if (notification) {
        notification.read = true
      }
    }
  },
  actions: {
    async login({ commit }, { email, password }) {
      try {
        const response = await api.login(email, password)
        commit('setToken', response.data.access_token)

        // Get user info
        const userResponse = await api.get('/auth/me')
        commit('setUser', userResponse.data)

        return { success: true }
      } catch (error) {
        return { success: false, error: error.response?.data?.detail || 'Login failed' }
      }
    },
    logout({ commit }) {
      commit('clearAuth')
    },
    async fetchContracts({ commit }) {
      try {
        const response = await api.getContracts()
        commit('setContracts', response.data)
      } catch (error) {
        console.error('Failed to fetch contracts:', error)
      }
    },
    async createContract({ commit }, contractData) {
      try {
        const response = await api.createContract(contractData)
        commit('addContract', response.data)
        return { success: true, data: response.data }
      } catch (error) {
        return { success: false, error: error.response?.data?.detail || 'Failed to create contract' }
      }
    },
    async fetchNotifications({ commit }) {
      try {
        const response = await api.getNotifications()
        commit('setNotifications', response.data)
      } catch (error) {
        console.error('Failed to fetch notifications:', error)
      }
    }
  },
  getters: {
    isAuthenticated: state => !!state.token,
    currentUser: state => state.user,
    unreadNotifications: state => state.notifications.filter(n => !n.read),
    publishedContracts: state => state.contracts.filter(c => c.status === 'published')
  }
})
