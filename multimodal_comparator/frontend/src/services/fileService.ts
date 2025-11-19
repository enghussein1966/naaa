import { apiClient, ApiResponse, PaginatedResponse } from './apiClient'

// Types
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

export interface FileUploadProgress {
  fileId: string
  filename: string
  progress: number
  status: 'uploading' | 'processing' | 'completed' | 'error'
  error?: string
}

export interface FileSearchParams {
  search?: string
  fileType?: string
  status?: string
  dateFrom?: string
  dateTo?: string
  page?: number
  limit?: number
  sortBy?: 'name' | 'size' | 'created' | 'type'
  sortOrder?: 'asc' | 'desc'
}

export interface FileStats {
  totalFiles: number
  totalSize: number
  filesByType: Record<string, number>
  filesByStatus: Record<string, number>
}

class FileService {
  // File management
  async getFiles(params?: FileSearchParams): Promise<PaginatedResponse<FileInfo>> {
    const queryParams = new URLSearchParams()
    
    if (params) {
      Object.entries(params).forEach(([key, value]) => {
        if (value !== undefined && value !== '') {
          queryParams.append(key, value.toString())
        }
      })
    }

    const url = `/files${queryParams.toString() ? `?${queryParams.toString()}` : ''}`
    const response = await apiClient.get<FileInfo[]>(url)
    
    // For now, return with mock pagination until backend properly implements it
    return {
      ...response,
      pagination: {
        page: params?.page || 1,
        limit: params?.limit || 20,
        total: response.data.length,
        totalPages: Math.ceil(response.data.length / (params?.limit || 20))
      }
    } as PaginatedResponse<FileInfo>
  }

  async getFile(id: number): Promise<ApiResponse<FileInfo>> {
    return await apiClient.get<FileInfo>(`/files/${id}`)
  }

  async uploadFile(
    file: File,
    onProgress?: (progress: number) => void
  ): Promise<ApiResponse<FileInfo>> {
    return await apiClient.uploadFile<FileInfo>('/files/upload', file, onProgress)
  }

  async uploadFiles(
    files: File[],
    onProgress?: (progress: number) => void
  ): Promise<ApiResponse<FileInfo[]>> {
    return await apiClient.uploadFiles<FileInfo[]>('/files/upload-multiple', files, onProgress)
  }

  async deleteFile(id: number): Promise<ApiResponse<void>> {
    return await apiClient.delete<void>(`/files/${id}`)
  }

  async deleteFiles(ids: number[]): Promise<ApiResponse<void>> {
    return await apiClient.post<void>('/files/delete-multiple', { ids })
  }

  async downloadFile(id: number, filename: string): Promise<void> {
    await apiClient.downloadFile(`/files/${id}/download`, filename)
  }

  async getFileMetadata(id: number): Promise<ApiResponse<Record<string, any>>> {
    return await apiClient.get<Record<string, any>>(`/files/${id}/metadata`)
  }

  async updateFileMetadata(
    id: number,
    metadata: Record<string, any>
  ): Promise<ApiResponse<FileInfo>> {
    return await apiClient.put<FileInfo>(`/files/${id}/metadata`, { metadata })
  }

  // File processing
  async processFile(id: number): Promise<ApiResponse<void>> {
    return await apiClient.post<void>(`/files/${id}/process`)
  }

  async reprocessFile(id: number): Promise<ApiResponse<void>> {
    return await apiClient.post<void>(`/files/${id}/reprocess`)
  }

  async getProcessingStatus(id: number): Promise<ApiResponse<{ status: string; progress: number; error?: string }>> {
    return await apiClient.get(`/files/${id}/status`)
  }

  // File statistics
  async getFileStats(): Promise<ApiResponse<FileStats>> {
    return await apiClient.get<FileStats>('/files/stats')
  }

  async getUserQuota(): Promise<ApiResponse<{
    used: number
    limit: number
    remaining: number
    percentage: number
  }>> {
    return await apiClient.get('/files/quota')
  }

  // File sharing
  async shareFile(id: number, options: {
    expiresAt?: string
    password?: string
    allowDownload?: boolean
  }): Promise<ApiResponse<{ shareUrl: string; shareId: string }>> {
    return await apiClient.post(`/files/${id}/share`, options)
  }

  async getSharedFile(shareId: string, password?: string): Promise<ApiResponse<FileInfo>> {
    return await apiClient.get(`/files/shared/${shareId}`, {
      headers: password ? { 'X-Share-Password': password } : undefined
    })
  }

  // File validation
  validateFile(file: File): { valid: boolean; error?: string } {
    const maxSize = 500 * 1024 * 1024 // 500MB
    const allowedTypes = [
      // Images
      'image/jpeg', 'image/png', 'image/gif', 'image/webp', 'image/bmp', 'image/tiff',
      // Videos
      'video/mp4', 'video/avi', 'video/mov', 'video/wmv', 'video/flv', 'video/webm', 'video/mkv',
      // Audio
      'audio/mp3', 'audio/wav', 'audio/flac', 'audio/aac', 'audio/ogg', 'audio/m4a', 'audio/wma',
      // Text
      'text/plain', 'text/csv', 'application/json', 'text/xml', 'text/markdown',
      'application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    ]

    if (file.size > maxSize) {
      return {
        valid: false,
        error: `File size must be less than ${maxSize / (1024 * 1024)}MB`
      }
    }

    if (!allowedTypes.includes(file.type)) {
      return {
        valid: false,
        error: `File type ${file.type} is not supported`
      }
    }

    return { valid: true }
  }

  // Utility methods
  formatFileSize(bytes: number): string {
    const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB']
    if (bytes === 0) return '0 Bytes'
    
    const i = Math.floor(Math.log(bytes) / Math.log(1024))
    return Math.round(bytes / Math.pow(1024, i) * 100) / 100 + ' ' + sizes[i]
  }

  getFileTypeIcon(mimeType: string): string {
    if (mimeType.startsWith('image/')) return '🖼️'
    if (mimeType.startsWith('video/')) return '🎬'
    if (mimeType.startsWith('audio/')) return '🎵'
    if (mimeType.startsWith('text/') || mimeType.includes('document')) return '📄'
    return '📁'
  }

  isImageFile(mimeType: string): boolean {
    return mimeType.startsWith('image/')
  }

  isVideoFile(mimeType: string): boolean {
    return mimeType.startsWith('video/')
  }

  isAudioFile(mimeType: string): boolean {
    return mimeType.startsWith('audio/')
  }

  isTextFile(mimeType: string): boolean {
    return mimeType.startsWith('text/') || mimeType.includes('document')
  }
}

// Export singleton instance
export const fileService = new FileService()