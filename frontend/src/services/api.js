import axios from 'axios'

const API_BASE_URL = import.meta.env.DEV
  ? '/api/v1'
  : '/api/v1'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default {
  async createContract(contractData) {
    return api.post('/contracts/', contractData)
  },

  async getContracts() {
    return api.get('/contracts/')
  },

  async getContract(id) {
    return api.get(`/contracts/${id}`)
  },

  async submitOffer(contractId, companyId, submission) {
    return api.post(`/contracts/${contractId}/submit-offer`, {
      company_id: companyId,
      submission: submission
    })
  },

  async getTopOffers(contractId, limit = 3) {
    return api.get(`/contracts/${contractId}/top-offers?limit=${limit}`)
  },

  async analyzeOffer(offerId) {
    return api.post(`/analysis/analyze/${offerId}`)
  },

  async getAnalysisResults(contractId) {
    return api.get(`/analysis/results/${contractId}`)
  },

  async login(email, password) {
    return api.post('/auth/login', {
      username: email,
      password: password
    })
  },

  async register(userData) {
    return api.post('/auth/register', userData)
  },

  async exportContractData(contractId, format = 'json') {
    return api.get(`/export/contract/${contractId}?format=${format}`, {
      responseType: 'blob'
    })
  },

  async getNotifications() {
    return api.get('/notifications/')
  },

  async markNotificationRead(notificationId) {
    return api.post(`/notifications/mark-read/${notificationId}`)
  }
}