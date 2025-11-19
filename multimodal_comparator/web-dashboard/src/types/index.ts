// User and Authentication Types
export interface User {
  id: string
  email: string
  first_name: string
  last_name: string
  role: UserRole
  subscription_plan: SubscriptionPlan
  is_active: boolean
  is_mfa_enabled: boolean
  created_at: string
  updated_at: string
  last_login: string | null
}

export enum UserRole {
  ADMIN = 'ADMIN',
  DOCTOR = 'DOCTOR',
  STUDENT = 'STUDENT',
  USER = 'USER'
}

export enum SubscriptionPlan {
  FREE = 'FREE',
  BASIC = 'BASIC',
  PRO = 'PRO',
  ENTERPRISE = 'ENTERPRISE'
}

// Authentication Types
export interface LoginRequest {
  email: string
  password: string
  totp_token?: string
}

export interface LoginResponse {
  access_token: string
  refresh_token: string
  token_type: string
  user: User
}

export interface AuthContextType {
  user: User | null
  login: (credentials: LoginRequest) => Promise<void>
  logout: () => void
  loading: boolean
  isAuthenticated: boolean
}

// Dataset Types
export interface Dataset {
  id: string
  name: string
  description: string | null
  user_id: string
  taxonomy_path: string
  total_files: number
  total_size: number
  train_split: number
  val_split: number
  test_split: number
  is_balanced: boolean
  created_at: string
  updated_at: string
  files: DatasetFile[]
}

export interface DatasetFile {
  id: string
  original_filename: string
  file_path: string
  file_size: number
  media_type: MediaType
  mime_type: string
  checksum: string
  metadata: Record<string, any>
  dataset_id: string
  split_assignment: DataSplit
  created_at: string
}

export enum MediaType {
  IMAGE = 'IMAGE',
  TEXT = 'TEXT',
  AUDIO = 'AUDIO',
  VIDEO = 'VIDEO'
}

export enum DataSplit {
  TRAIN = 'TRAIN',
  VALIDATION = 'VALIDATION',
  TEST = 'TEST'
}

// Training Job Types
export interface TrainingJob {
  id: string
  name: string
  description: string | null
  dataset_id: string
  user_id: string
  status: TrainingStatus
  progress: number
  config: TrainingConfig
  started_at: string | null
  completed_at: string | null
  error_message: string | null
  created_at: string
  updated_at: string
  artifacts: ModelArtifact[]
}

export enum TrainingStatus {
  PENDING = 'PENDING',
  RUNNING = 'RUNNING',
  COMPLETED = 'COMPLETED',
  FAILED = 'FAILED',
  CANCELLED = 'CANCELLED'
}

export interface TrainingConfig {
  model_type: string
  epochs: number
  batch_size: number
  learning_rate: number
  optimizer: string
  loss_function: string
  early_stopping: boolean
  validation_split?: number
  augmentation_enabled?: boolean
  custom_params?: Record<string, any>
}

export interface ModelArtifact {
  id: string
  training_job_id: string
  name: string
  artifact_type: ArtifactType
  file_path: string
  file_size: number
  metadata: Record<string, any>
  created_at: string
}

export enum ArtifactType {
  MODEL = 'MODEL',
  WEIGHTS = 'WEIGHTS',
  CONFIG = 'CONFIG',
  METRICS = 'METRICS',
  LOGS = 'LOGS'
}

// File Upload Types
export interface FileUploadRequest {
  files: File[]
  taxonomy_path: string
  dataset_name?: string
  description?: string
}

export interface FileUploadResponse {
  message: string
  files: UploadedFile[]
  dataset_id?: string
}

export interface UploadedFile {
  id: string
  original_filename: string
  file_path: string
  file_size: number
  media_type: MediaType
  checksum: string
}

// Taxonomy Types
export interface TaxonomyNode {
  id: string
  name: string
  path: string
  parent_path: string | null
  description: string | null
  children: TaxonomyNode[]
  file_count: number
}

export interface TaxonomyStructure {
  internal_organs: TaxonomyNode[]
  external_body: TaxonomyNode[]
  version: string
  last_updated: string
}

// API Response Types
export interface ApiResponse<T = any> {
  success: boolean
  data?: T
  message?: string
  error?: string
}

export interface PaginatedResponse<T = any> {
  items: T[]
  total: number
  page: number
  per_page: number
  pages: number
}

// Dashboard Statistics Types
export interface DashboardStats {
  total_users: number
  total_datasets: number
  total_files: number
  active_training_jobs: number
  total_storage_used: number
  recent_activities: Activity[]
}

export interface Activity {
  id: string
  user_id: string
  user_email: string
  action: string
  resource_type: string
  resource_id: string
  timestamp: string
  details?: Record<string, any>
}

// System Monitoring Types
export interface SystemMetrics {
  cpu_usage: number
  memory_usage: number
  disk_usage: number
  gpu_usage?: number
  active_connections: number
  queue_size: number
  error_rate: number
  response_time: number
  timestamp: string
}

// Form Types
export interface CreateDatasetForm {
  name: string
  description?: string
  taxonomy_path: string
  train_split: number
  val_split: number
  test_split: number
}

export interface CreateTrainingJobForm {
  name: string
  description?: string
  dataset_id: string
  model_type: string
  epochs: number
  batch_size: number
  learning_rate: number
  optimizer: string
  loss_function: string
  early_stopping: boolean
  validation_split?: number
  augmentation_enabled?: boolean
}

export interface UpdateUserForm {
  first_name: string
  last_name: string
  email: string
  role: UserRole
  subscription_plan: SubscriptionPlan
  is_active: boolean
}