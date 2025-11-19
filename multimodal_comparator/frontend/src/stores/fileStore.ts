import { create } from 'zustand'
import { FileInfo, FileSearchParams } from '../types'
import { fileService } from '../services/fileService'

interface FileStore {
  files: FileInfo[]
  selectedFiles: FileInfo[]
  uploadProgress: Record<string, number>
  isLoading: boolean
  error: string | null
  searchParams: FileSearchParams
  pagination: {
    page: number
    limit: number
    total: number
    totalPages: number
  }

  // Actions
  fetchFiles: (params?: FileSearchParams) => Promise<void>
  uploadFile: (file: File) => Promise<void>
  uploadFiles: (files: File[]) => Promise<void>
  deleteFile: (id: number) => Promise<void>
  deleteFiles: (ids: number[]) => Promise<void>
  selectFile: (file: FileInfo) => void
  unselectFile: (id: number) => void
  selectAllFiles: () => void
  clearSelection: () => void
  setSearchParams: (params: FileSearchParams) => void
  clearError: () => void
}

export const useFileStore = create<FileStore>((set, get) => ({
  files: [],
  selectedFiles: [],
  uploadProgress: {},
  isLoading: false,
  error: null,
  searchParams: {},
  pagination: {
    page: 1,
    limit: 20,
    total: 0,
    totalPages: 0
  },

  fetchFiles: async (params?: FileSearchParams) => {
    set({ isLoading: true, error: null })
    try {
      const searchParams = params || get().searchParams
      const response = await fileService.getFiles(searchParams)
      
      set({
        files: response.data,
        pagination: response.pagination,
        searchParams,
        isLoading: false
      })
    } catch (error: any) {
      set({
        isLoading: false,
        error: error.response?.data?.message || 'Failed to fetch files'
      })
    }
  },

  uploadFile: async (file: File) => {
    const fileId = Math.random().toString(36).substr(2, 9)
    
    try {
      set(state => ({
        uploadProgress: { ...state.uploadProgress, [fileId]: 0 }
      }))

      const response = await fileService.uploadFile(file, (progress) => {
        set(state => ({
          uploadProgress: { ...state.uploadProgress, [fileId]: progress }
        }))
      })

      set(state => ({
        files: [response.data, ...state.files],
        uploadProgress: { ...state.uploadProgress, [fileId]: 100 }
      }))

      // Remove progress after 2 seconds
      setTimeout(() => {
        set(state => {
          const { [fileId]: removed, ...rest } = state.uploadProgress
          return { uploadProgress: rest }
        })
      }, 2000)

    } catch (error: any) {
      set(state => {
        const { [fileId]: removed, ...rest } = state.uploadProgress
        return {
          uploadProgress: rest,
          error: error.response?.data?.message || 'File upload failed'
        }
      })
      throw error
    }
  },

  uploadFiles: async (files: File[]) => {
    const fileId = Math.random().toString(36).substr(2, 9)
    
    try {
      set(state => ({
        uploadProgress: { ...state.uploadProgress, [fileId]: 0 }
      }))

      const response = await fileService.uploadFiles(files, (progress) => {
        set(state => ({
          uploadProgress: { ...state.uploadProgress, [fileId]: progress }
        }))
      })

      set(state => ({
        files: [...response.data, ...state.files],
        uploadProgress: { ...state.uploadProgress, [fileId]: 100 }
      }))

      // Remove progress after 2 seconds
      setTimeout(() => {
        set(state => {
          const { [fileId]: removed, ...rest } = state.uploadProgress
          return { uploadProgress: rest }
        })
      }, 2000)

    } catch (error: any) {
      set(state => {
        const { [fileId]: removed, ...rest } = state.uploadProgress
        return {
          uploadProgress: rest,
          error: error.response?.data?.message || 'File upload failed'
        }
      })
      throw error
    }
  },

  deleteFile: async (id: number) => {
    try {
      await fileService.deleteFile(id)
      set(state => ({
        files: state.files.filter(f => f.id !== id),
        selectedFiles: state.selectedFiles.filter(f => f.id !== id)
      }))
    } catch (error: any) {
      set({
        error: error.response?.data?.message || 'Failed to delete file'
      })
      throw error
    }
  },

  deleteFiles: async (ids: number[]) => {
    try {
      await fileService.deleteFiles(ids)
      set(state => ({
        files: state.files.filter(f => !ids.includes(f.id)),
        selectedFiles: state.selectedFiles.filter(f => !ids.includes(f.id))
      }))
    } catch (error: any) {
      set({
        error: error.response?.data?.message || 'Failed to delete files'
      })
      throw error
    }
  },

  selectFile: (file: FileInfo) => {
    set(state => {
      const isAlreadySelected = state.selectedFiles.some(f => f.id === file.id)
      if (isAlreadySelected) return state
      
      return {
        selectedFiles: [...state.selectedFiles, file]
      }
    })
  },

  unselectFile: (id: number) => {
    set(state => ({
      selectedFiles: state.selectedFiles.filter(f => f.id !== id)
    }))
  },

  selectAllFiles: () => {
    set(state => ({
      selectedFiles: [...state.files]
    }))
  },

  clearSelection: () => {
    set({ selectedFiles: [] })
  },

  setSearchParams: (params: FileSearchParams) => {
    set({ searchParams: params })
  },

  clearError: () => {
    set({ error: null })
  }
}))