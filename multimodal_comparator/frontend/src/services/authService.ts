import { apiClient, ApiResponse } from './apiClient'

// Types
export interface User {
  id: number
  email: string
  name: string
  role: 'user' | 'admin'
  isActive: boolean
  createdAt: string
  lastLogin?: string
}

export interface LoginCredentials {
  email: string
  password: string
}

export interface RegisterData {
  email: string
  password: string
  name: string
}

export interface AuthResponse {
  user: User
  accessToken: string
  tokenType: string
}

export interface UpdateProfileData {
  name?: string
  email?: string
}

export interface ChangePasswordData {
  currentPassword: string
  newPassword: string
}

class AuthService {
  private readonly TOKEN_KEY = 'auth_token'
  private readonly USER_KEY = 'auth_user'

  // Authentication methods
  async login(credentials: LoginCredentials): Promise<ApiResponse<AuthResponse>> {
    const response = await apiClient.post<AuthResponse>('/auth/login', credentials)
    
    if (response.success && response.data) {
      this.setToken(response.data.accessToken)
      this.setUser(response.data.user)
    }
    
    return response
  }

  async register(userData: RegisterData): Promise<ApiResponse<AuthResponse>> {
    const response = await apiClient.post<AuthResponse>('/auth/register', userData)
    
    if (response.success && response.data) {
      this.setToken(response.data.accessToken)
      this.setUser(response.data.user)
    }
    
    return response
  }

  async logout(): Promise<void> {
    try {
      // Call logout endpoint to invalidate token on server
      await apiClient.post('/auth/logout')
    } catch (error) {
      // Continue with local logout even if server call fails
      console.warn('Server logout failed:', error)
    } finally {
      this.clearAuth()
    }
  }

  async getCurrentUser(): Promise<ApiResponse<User>> {
    return await apiClient.get<User>('/auth/me')
  }

  async updateProfile(data: UpdateProfileData): Promise<ApiResponse<User>> {
    const response = await apiClient.put<User>('/auth/profile', data)
    
    if (response.success && response.data) {
      this.setUser(response.data)
    }
    
    return response
  }

  async changePassword(data: ChangePasswordData): Promise<ApiResponse<void>> {
    return await apiClient.post<void>('/auth/change-password', data)
  }

  async refreshToken(): Promise<ApiResponse<AuthResponse>> {
    const response = await apiClient.post<AuthResponse>('/auth/refresh')
    
    if (response.success && response.data) {
      this.setToken(response.data.accessToken)
      this.setUser(response.data.user)
    }
    
    return response
  }

  async forgotPassword(email: string): Promise<ApiResponse<void>> {
    return await apiClient.post<void>('/auth/forgot-password', { email })
  }

  async resetPassword(token: string, newPassword: string): Promise<ApiResponse<void>> {
    return await apiClient.post<void>('/auth/reset-password', {
      token,
      newPassword,
    })
  }

  // Token management
  getToken(): string | null {
    return localStorage.getItem(this.TOKEN_KEY)
  }

  setToken(token: string): void {
    localStorage.setItem(this.TOKEN_KEY, token)
  }

  clearToken(): void {
    localStorage.removeItem(this.TOKEN_KEY)
  }

  // User management
  getUser(): User | null {
    const userStr = localStorage.getItem(this.USER_KEY)
    return userStr ? JSON.parse(userStr) : null
  }

  setUser(user: User): void {
    localStorage.setItem(this.USER_KEY, JSON.stringify(user))
  }

  clearUser(): void {
    localStorage.removeItem(this.USER_KEY)
  }

  // Authentication state
  isAuthenticated(): boolean {
    const token = this.getToken()
    const user = this.getUser()
    return !!(token && user)
  }

  clearAuth(): void {
    this.clearToken()
    this.clearUser()
  }

  // Permission checks
  hasRole(role: string): boolean {
    const user = this.getUser()
    return user?.role === role
  }

  isAdmin(): boolean {
    return this.hasRole('admin')
  }

  isUser(): boolean {
    return this.hasRole('user')
  }
}

// Export singleton instance
export const authService = new AuthService()