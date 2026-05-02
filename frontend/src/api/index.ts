import axios, { type AxiosInstance, type AxiosError } from 'axios'

const instance: AxiosInstance = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

instance.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  console.log('Request config:', {
    url: config.url,
    method: config.method,
    hasToken: !!token
  })
  return config
}, (error) => {
  console.error('Request error:', error)
  return Promise.reject(error)
})

instance.interceptors.response.use(
  (response) => {
    console.log('Response:', {
      status: response.status,
      data: response.data
    })
    return response
  },
  (error: AxiosError) => {
    console.error('Response error:', {
      status: error.response?.status,
      data: error.response?.data,
      message: error.message
    })
    
    const status = error.response?.status
    if (status === 401 || status === 422) {
      localStorage.removeItem('token')
      localStorage.removeItem('username')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default {
  async login(username: string, password: string) {
    const response = await instance.post('/login', { username, password })
    return response.data
  },

  async register(username: string, password: string) {
    const response = await instance.post('/register', { username, password })
    return response.data
  },

  async throwBottle(content: string) {
    const response = await instance.post('/throw', { content })
    return response.data
  },

  async fishBottle() {
    const response = await instance.get('/fish')
    return response.data
  },

  async getStats() {
    const response = await instance.get('/stats')
    return response.data
  },

  async throwBackBottle(bottleId: number, message?: string) {
    const response = await instance.post('/throw_back', {
      bottle_id: bottleId,
      message: message || ''
    })
    return response.data
  },

  async startConversation(bottleId: number, message?: string) {
    const response = await instance.post('/start_conversation', {
      bottle_id: bottleId,
      message: message || ''
    })
    return response.data
  },

  async getConversations() {
    const response = await instance.get('/conversations')
    return response.data
  },

  async getConversationDetail(conversationId: number) {
    const response = await instance.get(`/conversations/${conversationId}`)
    return response.data
  },

  async sendMessage(conversationId: number, content: string) {
    const response = await instance.post(`/conversations/${conversationId}/send`, {
      content
    })
    return response.data
  },

  async deleteConversation(conversationId: number) {
    const response = await instance.post(`/conversations/${conversationId}/delete`)
    return response.data
  },

  async getUserInfo() {
    const response = await instance.get('/user/info')
    return response.data
  },

  async buyItem(itemType: string, amount: number = 1) {
    const response = await instance.post('/shop/buy', {
      item_type: itemType,
      amount
    })
    return response.data
  },

  async sendHorn(content: string) {
    const response = await instance.post('/horn/send', { content })
    return response.data
  },

  async getRecentHorns(sinceId: number = 0) {
    const response = await instance.get(`/horn/recent?since_id=${sinceId}`)
    return response.data
  },

  async sendNote(content: string) {
    const response = await instance.post('/note/send', { content })
    return response.data
  },

  async getNotes(page: number = 1, pageSize: number = 20) {
    const response = await instance.get(`/note/list?page=${page}&page_size=${pageSize}`)
    return response.data
  }
}
