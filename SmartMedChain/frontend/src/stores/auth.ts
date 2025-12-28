import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'
import router from '../router'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export interface User {
  id: number
  username: string
  email: string
  created_at: string
}

interface JwtPayload {
  sub: string
  exp: number
}

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const token = ref<string | null>(localStorage.getItem('token'))
  const isAuthenticated = computed(() => !!token.value)
  const authError = ref<string | null>(null)
  const isLoading = ref(false)

  // Simple JWT decode helper
  const decodeToken = (t: string): JwtPayload | null => {
    try {
      const base64Url = t.split('.')[1]
      const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/')
      const jsonPayload = decodeURIComponent(window.atob(base64).split('').map(function(c) {
          return '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2)
      }).join(''))
      return JSON.parse(jsonPayload)
    } catch (e) {
      return null
    }
  }

  const login = async (username: string, password: string) => {
    isLoading.value = true
    authError.value = null
    try {
      const formData = new FormData()
      formData.append('username', username)
      formData.append('password', password)
      
      const response = await axios.post(`${API_BASE_URL}/api/auth/login`, formData)
      token.value = response.data.access_token
      localStorage.setItem('token', token.value!)
      await fetchUser()
      await syncLocalData()
      // Router push handled by component
    } catch (error: any) {
      authError.value = error.response?.data?.detail || '登录失败'
    } finally {
      isLoading.value = false
    }
  }

  const syncLocalData = async () => {
    const savedMessages = localStorage.getItem('guest_chat_history')
    if (!savedMessages) return

    try {
      const messages = JSON.parse(savedMessages)
      if (messages.length > 0) {
        // Transform messages to backend format
        const payload = messages.map((msg: any) => ({
          session_id: 'synced-history',
          sender: msg.role === 'assistant' ? 'ai' : 'user',
          message: msg.content,
          is_flagged: false,
          timestamp: msg.timestamp
        }))
        
        await axios.post(`${API_BASE_URL}/api/chat/sync`, payload, {
          headers: { Authorization: `Bearer ${token.value}` }
        })
        
        localStorage.removeItem('guest_chat_history')
      }
    } catch (e) {
      console.error('Failed to sync local data', e)
    }
  }

  const register = async (username: string, email: string, password: string) => {
    isLoading.value = true
    authError.value = null
    try {
      console.log('Registering with URL:', `${API_BASE_URL}/api/auth/register`)
      await axios.post(`${API_BASE_URL}/api/auth/register`, {
        username,
        email,
        password
      })
      await login(username, password)
    } catch (error: any) {
      console.error('Registration failed:', error)
      authError.value = error.response?.data?.detail || '注册失败'
    } finally {
      isLoading.value = false
    }
  }

  const fetchUser = async () => {
    if (!token.value) return
    try {
      const response = await axios.get(`${API_BASE_URL}/api/auth/me`, {
        headers: { Authorization: `Bearer ${token.value}` }
      })
      user.value = response.data
    } catch (error) {
      logout()
    }
  }

  const refreshToken = async () => {
    if (!token.value) return
    try {
      const response = await axios.post(`${API_BASE_URL}/api/auth/refresh`, {}, {
        headers: { Authorization: `Bearer ${token.value}` }
      })
      token.value = response.data.access_token
      localStorage.setItem('token', token.value!)
    } catch (error) {
      // If refresh fails, do nothing or logout?
      // If it fails with 401, it means token is already invalid/expired.
      console.warn("Token refresh failed", error)
    }
  }

  const checkAuth = async () => {
    if (!token.value) return
    const payload = decodeToken(token.value)
    if (!payload) {
      logout()
      return
    }

    const now = Date.now() / 1000
    // If expired
    if (payload.exp < now) {
      logout()
      return
    }

    // If less than 30 minutes left, refresh
    if (payload.exp - now < 30 * 60) {
      await refreshToken()
    }
    
    // Also fetch user to ensure session is valid on server
    if (!user.value) {
      await fetchUser()
    }
  }

  const logout = () => {
    user.value = null
    token.value = null
    localStorage.removeItem('token')
    router.push('/login')
  }

  return {
    user,
    token,
    isAuthenticated,
    authError,
    isLoading,
    login,
    register,
    fetchUser,
    logout,
    checkAuth
  }
})
