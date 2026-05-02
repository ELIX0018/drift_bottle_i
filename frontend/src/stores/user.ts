import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api'

export const useUserStore = defineStore('user', () => {
  const token = ref<string | null>(localStorage.getItem('token'))
  const username = ref<string | null>(localStorage.getItem('username'))
  const coins = ref<number>(0)
  const horns = ref<number>(0)
  const notes = ref<number>(0)

  const isLoggedIn = ref(token.value !== null)

  async function login(username_: string, password: string) {
    const response = await api.login(username_, password)
    token.value = response.access_token
    username.value = response.username
    localStorage.setItem('token', response.access_token)
    localStorage.setItem('username', response.username)
    isLoggedIn.value = true
    await loadUserInfo()
    return response
  }

  async function register(username_: string, password: string) {
    return await api.register(username_, password)
  }

  function logout() {
    token.value = null
    username.value = null
    coins.value = 0
    horns.value = 0
    notes.value = 0
    localStorage.removeItem('token')
    localStorage.removeItem('username')
    isLoggedIn.value = false
  }

  async function loadUserInfo() {
    if (!token.value) return
    try {
      const result = await api.getUserInfo()
      if (result.success) {
        coins.value = result.user.coins || 0
        horns.value = result.user.horns || 0
        notes.value = result.user.notes || 0
      }
    } catch (err) {
      console.error('加载用户信息失败:', err)
    }
  }

  function updateUserInfo(data: { coins?: number; horns?: number; notes?: number }) {
    if (data.coins !== undefined) coins.value = data.coins
    if (data.horns !== undefined) horns.value = data.horns
    if (data.notes !== undefined) notes.value = data.notes
  }

  return {
    token,
    username,
    coins,
    horns,
    notes,
    isLoggedIn,
    login,
    register,
    logout,
    loadUserInfo,
    updateUserInfo
  }
})
