// User types
export interface User {
  id: number
  email: string
  name: string
  role: string
  is_active: boolean
  created_at: string
  updated_at: string
  last_login?: string
}

// File types
export interface File {
  id: number
  filename: string
  original_filename: string
  file_size: number
  file_type: 'image' | 'video' | 'audio' | 'text'
  mime_type: string
  processing_status: 'pending' | 'processing' | 'completed' | 'failed'
  created_at: string
  metadata: Record<string, any>
}

// Comparison types
export interface Comparison {
  id: number
  name: string
  description?: string
  algorithm: string
  parameters: Record<string, any>
  status: 'pending' | 'processing' | 'completed' | 'failed'
  progress: number
  created_at: string
  started_at?: string
  completed_at?: string
  error_message?: string
  results: ComparisonResults
  statistics: ComparisonStatistics
}

export interface ComparisonResults {
  similarity_score: number
  top_matches: Array<{
    file1: string
    file2: string
    score: number
  }>
  detailed_results: Array<{
    file1_id: number
    file2_id: number
    similarity: number
    distance: number
  }>
}

export interface ComparisonStatistics {
  total_files: number
  total_comparisons: number
  average_similarity: number
  processing_time: number
  algorithm_used: string
}

// Algorithm types
export interface Algorithm {
  id: string
  name: string
  description: string
  parameters: Record<string, AlgorithmParameter>
}

export interface AlgorithmParameter {
  type: 'float' | 'int' | 'string' | 'boolean'
  default: any
  min?: number
  max?: number
  options?: string[]
}

// API response types
export interface ApiResponse<T = any> {
  success: boolean
  message?: string
  data?: T
}

export interface PaginatedResponse<T> {
  success: boolean
  data: T[]
  pagination: {
    page: number
    pages: number
    per_page: number
    total: number
  }
}

// Form types
export interface LoginForm {
  email: string
  password: string
}

export interface RegisterForm {
  name: string
  email: string
  password: string
  confirmPassword: string
}

export interface ProfileForm {
  name: string
  email: string
  currentPassword?: string
  newPassword?: string
  confirmPassword?: string
}

export interface ComparisonForm {
  name: string
  description?: string
  algorithm: string
  parameters: Record<string, any>
  fileIds: number[]
}

// Statistics types
export interface UserStatistics {
  files: {
    total: number
    by_type: Record<string, number>
  }
  comparisons: {
    total: number
    completed: number
    success_rate: number
  }
  recent_activity: {
    files: File[]
    comparisons: Comparison[]
  }
}

// Upload types
export interface UploadedFile {
  id: string
  file: globalThis.File
  status: 'uploading' | 'completed' | 'error'
  progress: number
  error?: string
}

// Settings types
export interface AppSettings {
  notifications: {
    email: boolean
    push: boolean
    comparisonComplete: boolean
    systemUpdates: boolean
  }
  privacy: {
    dataSharing: boolean
    analytics: boolean
    marketing: boolean
  }
  appearance: {
    theme: 'light' | 'dark' | 'system'
    language: string
  }
  api: {
    rateLimit: number
    timeout: number
  }
}

// Error types
export interface ApiError {
  success: false
  message: string
  code?: string
  details?: Record<string, any>
}

// Component props types
export interface BaseComponentProps {
  className?: string
  children?: React.ReactNode
}

export interface ButtonProps extends BaseComponentProps {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost'
  size?: 'sm' | 'md' | 'lg'
  disabled?: boolean
  loading?: boolean
  onClick?: () => void
  type?: 'button' | 'submit' | 'reset'
}

export interface InputProps extends BaseComponentProps {
  type?: 'text' | 'email' | 'password' | 'number' | 'tel' | 'url'
  placeholder?: string
  value?: string
  onChange?: (value: string) => void
  disabled?: boolean
  required?: boolean
  error?: string
}

export interface SelectProps extends BaseComponentProps {
  options: Array<{ value: string; label: string }>
  value?: string
  onChange?: (value: string) => void
  placeholder?: string
  disabled?: boolean
}

export interface ModalProps extends BaseComponentProps {
  isOpen: boolean
  onClose: () => void
  title?: string
  size?: 'sm' | 'md' | 'lg' | 'xl'
}

// Hook types
export interface UseApiOptions {
  enabled?: boolean
  refetchOnWindowFocus?: boolean
  retry?: number
  staleTime?: number
}

export interface UsePaginationOptions {
  page?: number
  perPage?: number
  search?: string
  filters?: Record<string, any>
  sortBy?: string
  sortOrder?: 'asc' | 'desc'
}
