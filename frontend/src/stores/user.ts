import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api'

export const useUserStore = defineStore('user', () => {
  const token = ref<string | null>(localStorage.getItem('token'))
  const username = ref<string | null>(localStorage.getItem('username'))

  const isLoggedIn = ref(token.value !== null)

  async function login(username_: string, password: string) {
    const response = await api.login(username_, password)
    token.value = response.access_token
    username.value = response.username
    localStorage.setItem('token', response.access_token)
    localStorage.setItem('username', response.username)
    isLoggedIn.value = true
    return response
  }

  async function register(username_: string, password: string) {
    return await api.register(username_, password)
  }

  function logout() {
    token.value = null
    username.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('username')
    isLoggedIn.value = false
  }

  return {
    token,
    username,
    isLoggedIn,
    login,
    register,
    logout
  }
})
