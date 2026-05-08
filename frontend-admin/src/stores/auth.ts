import { defineStore } from 'pinia'
import { ref } from 'vue'
import axiosInstance from '../utils/axios'

export interface User {
  id: number
  username: string
  created_at: string
}

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const token = ref<string | null>(null)

  const login = async (username: string, password: string) => {
    try {
      const response = await axiosInstance.post('/auth/login', {
        username,
        password
      })
      user.value = response.data.user
      return { success: true }
    } catch (error: any) {
      return {
        success: false,
        message: error.response?.data?.error || '登录失败'
      }
    }
  }

  const logout = async () => {
    try {
      await axiosInstance.post('/auth/logout')
      user.value = null
      token.value = null
    } catch (error) {
      console.error('Logout error', error)
    }
  }

  const checkAuth = async () => {
    try {
      const response = await axiosInstance.get('/auth/me')
      user.value = response.data
      return true
    } catch (error) {
      user.value = null
      return false
    }
  }

  const register = async (username: string, password: string) => {
    try {
      await axiosInstance.post('/auth/register', {
        username,
        password
      })
      return { success: true, message: '注册成功' }
    } catch (error: any) {
      return {
        success: false,
        message: error.response?.data?.error || '注册失败'
      }
    }
  }

  return {
    user,
    token,
    login,
    logout,
    checkAuth,
    register
  }
})
