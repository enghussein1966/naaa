// Core application types

// User and Authentication
export interface User {
  id: number
  username: string
  email: string
  firstName?: string
  lastName?: string
  avatar?: string
  role: UserRole
  isActive: boolean
  createdAt: string
  lastLogin?: string
}

export interface UserRole {
  id: number
  name: string
  permissions: Permission[]
  description?: string
}

export interface Permission {
  id: number
  name: string
  resource: string
  action: string
  description?: string
}

// Authentication
export interface LoginCredentials {
  email: string
  password: string
  rememberMe?: boolean
}

export interface RegisterData {
  username: string
  email: string
  password: string
  firstName?: string
  lastName?: string
}

export interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  isLoading: boolean
  error: string | null
}

// API Response types
export interface ApiResponse<T = any> {
  data: T
  message?: string
  success: boolean
}

export interface PaginatedResponse<T> extends ApiResponse<T[]> {
  pagination: {
    page: number
    limit: number
    total: number
    totalPages: number
  }
}

// UI State
export interface UIState {
  theme: 'light' | 'dark'
  sidebarCollapsed: boolean
  isLoading: boolean
  notifications: Notification[]
}

export interface Notification {
  id: string
  type: 'success' | 'error' | 'warning' | 'info'
  title: string
  message: string
  timestamp: string
  read: boolean
  actions?: NotificationAction[]
}

export interface NotificationAction {
  label: string
  action: () => void
  style?: 'primary' | 'secondary' | 'danger'
}

// File types
export interface FileInfo {
  id: number
  filename: string
  originalFilename: string
  fileSize: number
  fileType: 'image' | 'video' | 'audio' | 'text'
  mimeType: string
  processingStatus: 'pending' | 'processing' | 'completed' | 'failed'
  createdAt: string
  metadata?: Record<string, any>
  thumbnailUrl?: string
  downloadUrl?: string
}

// Comparison types
export interface Comparison {
  id: number
  name: string
  description?: string
  files: FileInfo[]
  status: 'pending' | 'processing' | 'completed' | 'failed'
  results?: ComparisonResult
  createdAt: string
  updatedAt: string
  createdBy: User
}

export interface ComparisonResult {
  similarity: number
  confidence: number
  details: Record<string, any>
  visualizations?: string[]
  insights?: string[]
}

// Training and Models
export interface TrainingJob {
  id: number
  name: string
  modelType: string
  dataset: string
  status: 'queued' | 'running' | 'completed' | 'failed'
  progress: number
  metrics?: TrainingMetrics
  startedAt?: string
  completedAt?: string
  error?: string
}

export interface TrainingMetrics {
  accuracy?: number
  loss?: number
  precision?: number
  recall?: number
  f1Score?: number
  epochs: number
  currentEpoch?: number
}

export interface Model {
  id: number
  name: string
  version: string
  type: string
  status: 'active' | 'inactive' | 'deprecated'
  metrics: TrainingMetrics
  createdAt: string
  deployedAt?: string
}

// Common utility types
export type Status = 'idle' | 'loading' | 'success' | 'error'

export interface SelectOption {
  value: string | number
  label: string
  disabled?: boolean
}

export interface TableColumn<T> {
  key: keyof T | string
  title: string
  render?: (value: any, record: T, index: number) => React.ReactNode
  sortable?: boolean
  width?: string | number
  align?: 'left' | 'center' | 'right'
}

export interface FilterOption {
  key: string
  label: string
  type: 'text' | 'select' | 'date' | 'number'
  options?: SelectOption[]
  placeholder?: string
}

// Form types
export interface FormField {
  name: string
  label: string
  type: 'text' | 'email' | 'password' | 'number' | 'select' | 'textarea' | 'file' | 'checkbox'
  required?: boolean
  placeholder?: string
  options?: SelectOption[]
  validation?: {
    min?: number
    max?: number
    pattern?: RegExp
    custom?: (value: any) => string | null
  }
}

// Chart and visualization types
export interface ChartData {
  labels: string[]
  datasets: ChartDataset[]
}

export interface ChartDataset {
  label: string
  data: number[]
  backgroundColor?: string | string[]
  borderColor?: string | string[]
  borderWidth?: number
}

// Application configuration
export interface AppConfig {
  apiUrl: string
  uploadMaxSize: number
  supportedFileTypes: string[]
  features: {
    fileUpload: boolean
    multipleComparisons: boolean
    modelTraining: boolean
    analytics: boolean
  }
}