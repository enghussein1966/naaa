import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { useMutation } from '@tanstack/react-query'
import {
  Upload as UploadIcon,
  File,
  Image,
  Video,
  Music,
  FileText,
  X,
  CheckCircle,
  AlertCircle,
  Loader2,
} from 'lucide-react'
import toast from 'react-hot-toast'
import { api } from '../lib/api'

interface UploadedFile {
  id: string
  file: File
  status: 'uploading' | 'completed' | 'error'
  progress: number
  error?: string
}

const Upload = () => {
  const [uploadedFiles, setUploadedFiles] = useState<UploadedFile[]>([])
  const [isUploading, setIsUploading] = useState(false)

  const uploadMutation = useMutation({
    mutationFn: async (files: File[]) => {
      const formData = new FormData()
      files.forEach((file) => {
        formData.append('files', file)
      })
      
      const response = await api.post('/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })
      return response.data
    },
    onSuccess: (data) => {
      toast.success('Files uploaded successfully!')
      setUploadedFiles((prev) =>
        prev.map((file) => ({
          ...file,
          status: 'completed',
          progress: 100,
        }))
      )
    },
    onError: (error: any) => {
      toast.error('Upload failed. Please try again.')
      setUploadedFiles((prev) =>
        prev.map((file) => ({
          ...file,
          status: 'error',
          error: error.response?.data?.message || 'Upload failed',
        }))
      )
    },
  })

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const newFiles: UploadedFile[] = acceptedFiles.map((file) => ({
      id: Math.random().toString(36).substr(2, 9),
      file,
      status: 'uploading',
      progress: 0,
    }))

    setUploadedFiles((prev) => [...prev, ...newFiles])
    setIsUploading(true)

    // Simulate upload progress
    newFiles.forEach((uploadedFile) => {
      let progress = 0
      const interval = setInterval(() => {
        progress += Math.random() * 30
        if (progress >= 100) {
          progress = 100
          clearInterval(interval)
        }
        setUploadedFiles((prev) =>
          prev.map((file) =>
            file.id === uploadedFile.id ? { ...file, progress } : file
          )
        )
      }, 200)
    })

    // Start actual upload after a short delay
    setTimeout(() => {
      uploadMutation.mutate(acceptedFiles)
    }, 1000)
  }, [uploadMutation])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'],
      'video/*': ['.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm'],
      'audio/*': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.m4a'],
      'text/*': ['.txt', '.csv', '.json', '.xml', '.md'],
    },
    maxSize: 100 * 1024 * 1024, // 100MB
    multiple: true,
  })

  const removeFile = (fileId: string) => {
    setUploadedFiles((prev) => prev.filter((file) => file.id !== fileId))
  }

  const getFileIcon = (file: File) => {
    if (file.type.startsWith('image/')) return Image
    if (file.type.startsWith('video/')) return Video
    if (file.type.startsWith('audio/')) return Music
    if (file.type.startsWith('text/')) return FileText
    return File
  }

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-500" />
      case 'error':
        return <AlertCircle className="w-5 h-5 text-red-500" />
      case 'uploading':
        return <Loader2 className="w-5 h-5 text-blue-500 animate-spin" />
      default:
        return null
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Upload Files</h1>
          <p className="text-gray-600 mt-2">
            Upload your multimodal files for comparison and analysis.
          </p>
        </div>

        {/* Upload Area */}
        <div className="mb-8">
          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-lg p-12 text-center cursor-pointer transition-colors ${
              isDragActive
                ? 'border-primary bg-primary/5'
                : 'border-gray-300 hover:border-gray-400'
            }`}
          >
            <input {...getInputProps()} />
            <UploadIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            {isDragActive ? (
              <p className="text-lg text-primary">Drop the files here...</p>
            ) : (
              <div>
                <p className="text-lg text-gray-900 mb-2">
                  Drag & drop files here, or click to select
                </p>
                <p className="text-sm text-gray-500">
                  Supports images, videos, audio, and text files (max 100MB each)
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Uploaded Files */}
        {uploadedFiles.length > 0 && (
          <div className="space-y-4">
            <h2 className="text-xl font-semibold text-gray-900">
              Uploaded Files ({uploadedFiles.length})
            </h2>
            
            <div className="space-y-3">
              {uploadedFiles.map((uploadedFile) => {
                const FileIcon = getFileIcon(uploadedFile.file)
                return (
                  <div
                    key={uploadedFile.id}
                    className="card p-4 flex items-center space-x-4"
                  >
                    <div className="flex-shrink-0">
                      <div className="w-10 h-10 bg-gray-100 rounded-lg flex items-center justify-center">
                        <FileIcon className="w-5 h-5 text-gray-600" />
                      </div>
                    </div>
                    
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium text-gray-900 truncate">
                        {uploadedFile.file.name}
                      </p>
                      <p className="text-sm text-gray-500">
                        {formatFileSize(uploadedFile.file.size)}
                      </p>
                      
                      {uploadedFile.status === 'uploading' && (
                        <div className="mt-2">
                          <div className="w-full bg-gray-200 rounded-full h-2">
                            <div
                              className="bg-primary h-2 rounded-full transition-all duration-300"
                              style={{ width: `${uploadedFile.progress}%` }}
                            />
                          </div>
                          <p className="text-xs text-gray-500 mt-1">
                            {Math.round(uploadedFile.progress)}% uploaded
                          </p>
                        </div>
                      )}
                      
                      {uploadedFile.status === 'error' && uploadedFile.error && (
                        <p className="text-sm text-red-600 mt-1">
                          {uploadedFile.error}
                        </p>
                      )}
                    </div>
                    
                    <div className="flex items-center space-x-2">
                      {getStatusIcon(uploadedFile.status)}
                      <button
                        onClick={() => removeFile(uploadedFile.id)}
                        className="text-gray-400 hover:text-red-500 transition-colors"
                      >
                        <X className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
        )}

        {/* Supported Formats */}
        <div className="mt-12">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            Supported File Formats
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="card p-4">
              <div className="flex items-center space-x-3">
                <Image className="w-6 h-6 text-blue-500" />
                <div>
                  <h4 className="text-sm font-medium text-gray-900">Images</h4>
                  <p className="text-xs text-gray-500">PNG, JPG, GIF, WebP</p>
                </div>
              </div>
            </div>
            
            <div className="card p-4">
              <div className="flex items-center space-x-3">
                <Video className="w-6 h-6 text-red-500" />
                <div>
                  <h4 className="text-sm font-medium text-gray-900">Videos</h4>
                  <p className="text-xs text-gray-500">MP4, AVI, MOV, WebM</p>
                </div>
              </div>
            </div>
            
            <div className="card p-4">
              <div className="flex items-center space-x-3">
                <Music className="w-6 h-6 text-green-500" />
                <div>
                  <h4 className="text-sm font-medium text-gray-900">Audio</h4>
                  <p className="text-xs text-gray-500">MP3, WAV, FLAC, AAC</p>
                </div>
              </div>
            </div>
            
            <div className="card p-4">
              <div className="flex items-center space-x-3">
                <FileText className="w-6 h-6 text-purple-500" />
                <div>
                  <h4 className="text-sm font-medium text-gray-900">Text</h4>
                  <p className="text-xs text-gray-500">TXT, CSV, JSON, XML</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Upload
