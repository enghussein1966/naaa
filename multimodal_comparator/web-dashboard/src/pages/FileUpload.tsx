import React, { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { useForm } from 'react-hook-form'
import { useMutation, useQuery } from '@tanstack/react-query'
import { toast } from 'react-hot-toast'
import { CloudArrowUpIcon, XMarkIcon, DocumentIcon, PhotoIcon, MusicalNoteIcon, VideoCameraIcon } from '@heroicons/react/24/outline'
import api from '../services/api'
import { FileUploadRequest, TaxonomyStructure, MediaType } from '../types'
import LoadingSpinner from '../components/UI/LoadingSpinner'

interface UploadFormData {
  taxonomy_path: string
  dataset_name?: string
  description?: string
}

const FileUpload: React.FC = () => {
  const [selectedFiles, setSelectedFiles] = useState<File[]>([])
  const [uploading, setUploading] = useState(false)

  const { register, handleSubmit, formState: { errors }, reset } = useForm<UploadFormData>()

  // Fetch taxonomy structure
  const { data: taxonomy, isLoading: taxonomyLoading } = useQuery({
    queryKey: ['taxonomy'],
    queryFn: async () => {
      const response = await api.get<TaxonomyStructure>('/taxonomy')
      return response.data
    },
  })

  const uploadMutation = useMutation({
    mutationFn: async (data: FileUploadRequest) => {
      const formData = new FormData()
      
      data.files.forEach((file, index) => {
        formData.append(`files`, file)
      })
      
      formData.append('taxonomy_path', data.taxonomy_path)
      if (data.dataset_name) formData.append('dataset_name', data.dataset_name)
      if (data.description) formData.append('description', data.description)

      const response = await api.post('/upload/files', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })
      return response.data
    },
    onSuccess: () => {
      toast.success('Files uploaded successfully!')
      setSelectedFiles([])
      reset()
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Upload failed')
    },
  })

  const onDrop = useCallback((acceptedFiles: File[]) => {
    setSelectedFiles(prev => [...prev, ...acceptedFiles])
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'],
      'text/*': ['.txt', '.csv', '.json', '.xml'],
      'audio/*': ['.mp3', '.wav', '.flac', '.aac'],
      'video/*': ['.mp4', '.avi', '.mov', '.mkv'],
      'application/pdf': ['.pdf'],
    },
    maxFileSize: 100 * 1024 * 1024, // 100MB limit
  })

  const removeFile = (index: number) => {
    setSelectedFiles(prev => prev.filter((_, i) => i !== index))
  }

  const getFileIcon = (file: File) => {
    if (file.type.startsWith('image/')) return PhotoIcon
    if (file.type.startsWith('audio/')) return MusicalNoteIcon
    if (file.type.startsWith('video/')) return VideoCameraIcon
    return DocumentIcon
  }

  const getMediaType = (file: File): MediaType => {
    if (file.type.startsWith('image/')) return MediaType.IMAGE
    if (file.type.startsWith('audio/')) return MediaType.AUDIO
    if (file.type.startsWith('video/')) return MediaType.VIDEO
    return MediaType.TEXT
  }

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  const onSubmit = async (data: UploadFormData) => {
    if (selectedFiles.length === 0) {
      toast.error('Please select files to upload')
      return
    }

    setUploading(true)
    try {
      await uploadMutation.mutateAsync({
        files: selectedFiles,
        taxonomy_path: data.taxonomy_path,
        dataset_name: data.dataset_name,
        description: data.description,
      })
    } finally {
      setUploading(false)
    }
  }

  const renderTaxonomyOptions = () => {
    if (!taxonomy) return null

    const options: JSX.Element[] = []

    // Internal organs
    taxonomy.internal_organs.forEach((organ) => {
      options.push(
        <option key={organ.path} value={organ.path}>
          Internal Organs - {organ.name}
        </option>
      )
      organ.children.forEach((child) => {
        options.push(
          <option key={child.path} value={child.path}>
            &nbsp;&nbsp;├─ {child.name}
          </option>
        )
      })
    })

    // External body
    taxonomy.external_body.forEach((part) => {
      options.push(
        <option key={part.path} value={part.path}>
          External Body - {part.name}
        </option>
      )
      part.children.forEach((child) => {
        options.push(
          <option key={child.path} value={child.path}>
            &nbsp;&nbsp;├─ {child.name}
          </option>
        )
      })
    })

    return options
  }

  if (taxonomyLoading) {
    return (
      <div className="flex justify-center items-center h-64">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">File Upload</h1>
        <p className="mt-2 text-sm text-gray-700">
          Upload files to create datasets for training
        </p>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        {/* Upload Configuration */}
        <div className="bg-white shadow rounded-lg p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">
            Upload Configuration
          </h3>
          
          <div className="grid grid-cols-1 gap-6 sm:grid-cols-2">
            <div>
              <label className="block text-sm font-medium text-gray-700">
                Taxonomy Path *
              </label>
              <select
                {...register('taxonomy_path', { required: 'Taxonomy path is required' })}
                className="mt-1 input-field"
              >
                <option value="">Select taxonomy path</option>
                {renderTaxonomyOptions()}
              </select>
              {errors.taxonomy_path && (
                <p className="mt-1 text-sm text-red-600">{errors.taxonomy_path.message}</p>
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700">
                Dataset Name
              </label>
              <input
                type="text"
                {...register('dataset_name')}
                className="mt-1 input-field"
                placeholder="Optional: Create new dataset"
              />
            </div>

            <div className="sm:col-span-2">
              <label className="block text-sm font-medium text-gray-700">
                Description
              </label>
              <textarea
                {...register('description')}
                rows={3}
                className="mt-1 input-field"
                placeholder="Optional: Describe the files or dataset"
              />
            </div>
          </div>
        </div>

        {/* File Drop Zone */}
        <div className="bg-white shadow rounded-lg p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">
            Select Files
          </h3>

          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-colors ${
              isDragActive
                ? 'border-primary-500 bg-primary-50'
                : 'border-gray-300 hover:border-gray-400'
            }`}
          >
            <input {...getInputProps()} />
            <CloudArrowUpIcon className="mx-auto h-12 w-12 text-gray-400" />
            <p className="mt-2 text-sm text-gray-600">
              {isDragActive
                ? 'Drop the files here...'
                : 'Drag & drop files here, or click to select files'}
            </p>
            <p className="text-xs text-gray-500 mt-1">
              Supports images, text, audio, and video files (max 100MB each)
            </p>
          </div>

          {/* Selected Files */}
          {selectedFiles.length > 0 && (
            <div className="mt-6">
              <h4 className="text-sm font-medium text-gray-900 mb-3">
                Selected Files ({selectedFiles.length})
              </h4>
              <div className="space-y-2 max-h-60 overflow-y-auto">
                {selectedFiles.map((file, index) => {
                  const IconComponent = getFileIcon(file)
                  return (
                    <div
                      key={index}
                      className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
                    >
                      <div className="flex items-center space-x-3">
                        <IconComponent className="h-5 w-5 text-gray-400" />
                        <div>
                          <p className="text-sm font-medium text-gray-900 truncate max-w-xs">
                            {file.name}
                          </p>
                          <p className="text-xs text-gray-500">
                            {formatFileSize(file.size)} • {getMediaType(file)}
                          </p>
                        </div>
                      </div>
                      <button
                        type="button"
                        onClick={() => removeFile(index)}
                        className="text-gray-400 hover:text-red-500"
                      >
                        <XMarkIcon className="h-5 w-5" />
                      </button>
                    </div>
                  )
                })}
              </div>
            </div>
          )}
        </div>

        {/* Submit Button */}
        <div className="flex justify-end">
          <button
            type="submit"
            disabled={uploading || selectedFiles.length === 0}
            className="btn-primary"
          >
            {uploading ? (
              <>
                <LoadingSpinner size="sm" className="mr-2" />
                Uploading...
              </>
            ) : (
              'Upload Files'
            )}
          </button>
        </div>
      </form>
    </div>
  )
}

export default FileUpload