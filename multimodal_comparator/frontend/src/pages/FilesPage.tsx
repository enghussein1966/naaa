import React, { useEffect, useState, useCallback } from 'react'
import { Card, CardHeader, CardTitle, CardContent, Button, Input } from '../components/ui'
import { useFileStore } from '../stores'
import { formatFileSize, formatDate } from '../utils'
import { FileSearchParams } from '../services/fileService'

export const FilesPage: React.FC = () => {
  const {
    files,
    selectedFiles,
    isLoading,
    error,
    searchParams,
    pagination,
    fetchFiles,
    uploadFile,
    deleteFile,
    selectFile,
    unselectFile,
    selectAllFiles,
    clearSelection,
    setSearchParams
  } = useFileStore()

  const [searchTerm, setSearchTerm] = useState('')
  const [fileTypeFilter, setFileTypeFilter] = useState('')

  // Fetch files on component mount
  useEffect(() => {
    fetchFiles()
  }, [fetchFiles])

  // Handle search with debouncing
  const handleSearch = useCallback((term: string) => {
    const params: FileSearchParams = {
      ...searchParams,
      search: term || undefined,
      page: 1
    }
    setSearchParams(params)
    fetchFiles(params)
  }, [searchParams, setSearchParams, fetchFiles])

  // Handle file type filter
  const handleFileTypeFilter = useCallback((type: string) => {
    const params: FileSearchParams = {
      ...searchParams,
      fileType: type || undefined,
      page: 1
    }
    setSearchParams(params)
    fetchFiles(params)
  }, [searchParams, setSearchParams, fetchFiles])

  // Handle file upload
  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const files = event.target.files
    if (!files) return

    for (const file of Array.from(files)) {
      try {
        await uploadFile(file)
      } catch (error) {
        console.error('Upload failed:', error)
      }
    }
    
    // Reset input
    event.target.value = ''
    
    // Refresh file list
    fetchFiles()
  }

  // Handle file selection
  const handleFileSelect = (file: any, checked: boolean) => {
    if (checked) {
      selectFile(file)
    } else {
      unselectFile(file.id)
    }
  }

  // Handle select all
  const handleSelectAll = (checked: boolean) => {
    if (checked) {
      selectAllFiles()
    } else {
      clearSelection()
    }
  }

  // Handle delete selected files
  const handleDeleteSelected = async () => {
    if (selectedFiles.length === 0) return
    
    const confirmed = window.confirm(`Are you sure you want to delete ${selectedFiles.length} file(s)?`)
    if (!confirmed) return

    try {
      for (const file of selectedFiles) {
        await deleteFile(file.id)
      }
      clearSelection()
      fetchFiles()
    } catch (error) {
      console.error('Delete failed:', error)
    }
  }

  // Handle pagination
  const handlePageChange = (page: number) => {
    const params: FileSearchParams = {
      ...searchParams,
      page
    }
    setSearchParams(params)
    fetchFiles(params)
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Files</h1>
          <p className="mt-2 text-gray-600">
            Manage your uploaded files and media content
          </p>
        </div>
        <div className="mt-4 sm:mt-0">
          <label className="relative">
            <input
              type="file"
              multiple
              onChange={handleFileUpload}
              className="hidden"
              accept="image/*,video/*,audio/*,.pdf,.doc,.docx,.txt,.csv,.json"
            />
            <span className="cursor-pointer">
              <Button>
                <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                </svg>
                Upload Files
              </Button>
            </span>
          </label>
        </div>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="p-6">
          <div className="flex flex-col sm:flex-row gap-4">
            <div className="flex-1">
              <Input
                placeholder="Search files..."
                value={searchTerm}
                onChange={(e) => {
                  setSearchTerm(e.target.value)
                  handleSearch(e.target.value)
                }}
                leftIcon={
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                  </svg>
                }
              />
            </div>
            <div className="sm:w-48">
              <select
                value={fileTypeFilter}
                onChange={(e) => {
                  setFileTypeFilter(e.target.value)
                  handleFileTypeFilter(e.target.value)
                }}
                className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
              >
                <option value="">All Types</option>
                <option value="image">Images</option>
                <option value="video">Videos</option>
                <option value="audio">Audio</option>
                <option value="text">Documents</option>
              </select>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Selected files actions */}
      {selectedFiles.length > 0 && (
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">
                {selectedFiles.length} file(s) selected
              </span>
              <div className="flex space-x-2">
                <Button variant="outline" size="sm" onClick={clearSelection}>
                  Clear Selection
                </Button>
                <Button variant="danger" size="sm" onClick={handleDeleteSelected}>
                  Delete Selected
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Files List */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle>Files ({pagination.total})</CardTitle>
            <div className="flex items-center space-x-2">
              <input
                type="checkbox"
                checked={files.length > 0 && selectedFiles.length === files.length}
                onChange={(e) => handleSelectAll(e.target.checked)}
                className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
              />
              <span className="text-sm text-gray-600">Select All</span>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="flex justify-center py-8">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
            </div>
          ) : error ? (
            <div className="text-center py-8 text-red-600">
              {error}
            </div>
          ) : files.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              No files found. Upload some files to get started.
            </div>
          ) : (
            <div className="space-y-3">
              {files.map((file) => (
                <div
                  key={file.id}
                  className="flex items-center space-x-4 p-4 border border-gray-200 rounded-lg hover:bg-gray-50"
                >
                  <input
                    type="checkbox"
                    checked={selectedFiles.some(f => f.id === file.id)}
                    onChange={(e) => handleFileSelect(file, e.target.checked)}
                    className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                  />
                  
                  <div className="flex-shrink-0">
                    <div className="w-12 h-12 bg-gray-100 rounded-lg flex items-center justify-center">
                      <span className="text-lg">
                        {file.fileType === 'image' && '🖼️'}
                        {file.fileType === 'video' && '🎬'}
                        {file.fileType === 'audio' && '🎵'}
                        {file.fileType === 'text' && '📄'}
                      </span>
                    </div>
                  </div>
                  
                  <div className="flex-1 min-w-0">
                    <h3 className="text-sm font-medium text-gray-900 truncate">
                      {file.originalFilename}
                    </h3>
                    <p className="text-sm text-gray-500">
                      {formatFileSize(file.fileSize)} • {formatDate(file.createdAt)}
                    </p>
                    <div className="flex items-center mt-1">
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                        file.processingStatus === 'completed' ? 'bg-green-100 text-green-800' :
                        file.processingStatus === 'processing' ? 'bg-yellow-100 text-yellow-800' :
                        file.processingStatus === 'failed' ? 'bg-red-100 text-red-800' :
                        'bg-gray-100 text-gray-800'
                      }`}>
                        {file.processingStatus}
                      </span>
                    </div>
                  </div>
                  
                  <div className="flex items-center space-x-2">
                    <Button variant="outline" size="sm">
                      View
                    </Button>
                    <Button variant="outline" size="sm">
                      Download
                    </Button>
                    <Button 
                      variant="danger" 
                      size="sm"
                      onClick={() => deleteFile(file.id)}
                    >
                      Delete
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Pagination */}
      {pagination.totalPages > 1 && (
        <div className="flex items-center justify-between">
          <div className="text-sm text-gray-700">
            Showing {((pagination.page - 1) * pagination.limit) + 1} to{' '}
            {Math.min(pagination.page * pagination.limit, pagination.total)} of{' '}
            {pagination.total} results
          </div>
          
          <div className="flex space-x-2">
            <Button
              variant="outline"
              size="sm"
              disabled={pagination.page === 1}
              onClick={() => handlePageChange(pagination.page - 1)}
            >
              Previous
            </Button>
            
            {Array.from({ length: pagination.totalPages }, (_, i) => i + 1)
              .filter(page => 
                page === 1 || 
                page === pagination.totalPages || 
                Math.abs(page - pagination.page) <= 2
              )
              .map((page, index, array) => (
                <React.Fragment key={page}>
                  {index > 0 && array[index - 1] !== page - 1 && (
                    <span className="px-3 py-2 text-gray-500">...</span>
                  )}
                  <Button
                    variant={page === pagination.page ? 'primary' : 'outline'}
                    size="sm"
                    onClick={() => handlePageChange(page)}
                  >
                    {page}
                  </Button>
                </React.Fragment>
              ))}
            
            <Button
              variant="outline"
              size="sm"
              disabled={pagination.page === pagination.totalPages}
              onClick={() => handlePageChange(pagination.page + 1)}
            >
              Next
            </Button>
          </div>
        </div>
      )}
    </div>
  )
}