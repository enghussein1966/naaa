import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { api } from '../lib/api'

export interface User {
  id: number
  email: string
  name: string
  role: string
  is_active: boolean
  created_at: string
}

interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  isLoading: boolean
  login: (email: string, password: string) => Promise<{ success: boolean; message: string }>
  register: (name: string, email: string, password: string) => Promise<{ success: boolean; message: string }>
  logout: () => void
  checkAuth: () => Promise<void>
  updateProfile: (data: Partial<User>) => Promise<{ success: boolean; message: string }>
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      isLoading: false,

      login: async (email: string, password: string) => {
        set({ isLoading: true })
        try {
          const response = await api.post('/auth/login', { email, password })
          const { success, token, user, message } = response.data

          if (success && token && user) {
            set({
              user,
              token,
              isAuthenticated: true,
              isLoading: false,
            })
            return { success: true, message: 'Login successful' }
          } else {
            set({ isLoading: false })
            return { success: false, message: message || 'Login failed' }
          }
        } catch (error: any) {
          set({ isLoading: false })
          return {
            success: false,
            message: error.response?.data?.message || 'Login failed',
          }
        }
      },

      register: async (name: string, email: string, password: string) => {
        set({ isLoading: true })
        try {
          const response = await api.post('/auth/register', { name, email, password })
          const { success, token, user, message } = response.data

          if (success && token && user) {
            set({
              user,
              token,
              isAuthenticated: true,
              isLoading: false,
            })
            return { success: true, message: 'Registration successful' }
          } else {
            set({ isLoading: false })
            return { success: false, message: message || 'Registration failed' }
          }
        } catch (error: any) {
          set({ isLoading: false })
          return {
            success: false,
            message: error.response?.data?.message || 'Registration failed',
          }
        }
      },

      logout: () => {
        set({
          user: null,
          token: null,
          isAuthenticated: false,
        })
      },

      checkAuth: async () => {
        const { token } = get()
        if (!token) {
          set({ isLoading: false })
          return
        }

        set({ isLoading: true })
        try {
          const response = await api.get('/auth/me')
          const { success, user } = response.data

          if (success && user) {
            set({
              user,
              isAuthenticated: true,
              isLoading: false,
            })
          } else {
            set({
              user: null,
              token: null,
              isAuthenticated: false,
              isLoading: false,
            })
          }
        } catch (error) {
          set({
            user: null,
            token: null,
            isAuthenticated: false,
            isLoading: false,
          })
        }
      },

      updateProfile: async (data: Partial<User>) => {
        try {
          const response = await api.put('/auth/profile', data)
          const { success, user, message } = response.data

          if (success && user) {
            set({ user })
            return { success: true, message: 'Profile updated successfully' }
          } else {
            return { success: false, message: message || 'Update failed' }
          }
        } catch (error: any) {
          return {
            success: false,
            message: error.response?.data?.message || 'Update failed',
          }
        }
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        token: state.token,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
)
