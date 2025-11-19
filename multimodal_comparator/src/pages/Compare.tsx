import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import {
  FileText,
  Settings,
  Play,
  Download,
  BarChart3,
  Image,
  Video,
  Music,
  File,
} from 'lucide-react'
import { api } from '../lib/api'

interface ComparisonConfig {
  name: string
  description: string
  algorithm: string
  parameters: Record<string, any>
}

const Compare = () => {
  const [config, setConfig] = useState<ComparisonConfig>({
    name: '',
    description: '',
    algorithm: 'cosine_similarity',
    parameters: {},
  })

  const { data: availableFiles, isLoading: filesLoading } = useQuery({
    queryKey: ['available-files'],
    queryFn: async () => {
      const response = await api.get('/files')
      return response.data.files || []
    },
  })

  const { data: algorithms, isLoading: algorithmsLoading } = useQuery({
    queryKey: ['algorithms'],
    queryFn: async () => {
      const response = await api.get('/algorithms')
      return response.data.algorithms || []
    },
  })

  const handleStartComparison = async () => {
    try {
      const response = await api.post('/comparisons', config)
      if (response.data.success) {
        // Redirect to results or show success message
        console.log('Comparison started successfully')
      }
    } catch (error) {
      console.error('Failed to start comparison:', error)
    }
  }

  const getFileIcon = (fileType: string) => {
    if (fileType.startsWith('image/')) return Image
    if (fileType.startsWith('video/')) return Video
    if (fileType.startsWith('audio/')) return Music
    return File
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Create Comparison</h1>
          <p className="text-gray-600 mt-2">
            Configure and start a new multimodal comparison analysis.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Configuration Panel */}
          <div className="lg:col-span-2 space-y-6">
            {/* Basic Settings */}
            <div className="card p-6">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">
                Basic Settings
              </h2>
              
              <div className="space-y-4">
                <div>
                  <label className="label">Comparison Name</label>
                  <input
                    type="text"
                    value={config.name}
                    onChange={(e) => setConfig({ ...config, name: e.target.value })}
                    className="input"
                    placeholder="Enter comparison name"
                  />
                </div>
                
                <div>
                  <label className="label">Description</label>
                  <textarea
                    value={config.description}
                    onChange={(e) => setConfig({ ...config, description: e.target.value })}
                    className="input min-h-[100px]"
                    placeholder="Enter description (optional)"
                  />
                </div>
              </div>
            </div>

            {/* Algorithm Selection */}
            <div className="card p-6">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">
                Algorithm Selection
              </h2>
              
              <div className="space-y-4">
                <div>
                  <label className="label">Comparison Algorithm</label>
                  <select
                    value={config.algorithm}
                    onChange={(e) => setConfig({ ...config, algorithm: e.target.value })}
                    className="input"
                  >
                    <option value="cosine_similarity">Cosine Similarity</option>
                    <option value="euclidean_distance">Euclidean Distance</option>
                    <option value="manhattan_distance">Manhattan Distance</option>
                    <option value="pearson_correlation">Pearson Correlation</option>
                    <option value="jaccard_similarity">Jaccard Similarity</option>
                  </select>
                </div>
                
                <div className="text-sm text-gray-600">
                  <p>
                    <strong>Cosine Similarity:</strong> Measures the cosine of the angle between two vectors.
                    Best for high-dimensional data and when magnitude doesn't matter.
                  </p>
                </div>
              </div>
            </div>

            {/* Advanced Parameters */}
            <div className="card p-6">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">
                Advanced Parameters
              </h2>
              
              <div className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="label">Threshold</label>
                    <input
                      type="number"
                      step="0.01"
                      min="0"
                      max="1"
                      value={config.parameters.threshold || 0.5}
                      onChange={(e) => setConfig({
                        ...config,
                        parameters: { ...config.parameters, threshold: parseFloat(e.target.value) }
                      })}
                      className="input"
                    />
                  </div>
                  
                  <div>
                    <label className="label">Max Results</label>
                    <input
                      type="number"
                      min="1"
                      max="1000"
                      value={config.parameters.maxResults || 100}
                      onChange={(e) => setConfig({
                        ...config,
                        parameters: { ...config.parameters, maxResults: parseInt(e.target.value) }
                      })}
                      className="input"
                    />
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* File Selection & Actions */}
          <div className="space-y-6">
            {/* File Selection */}
            <div className="card p-6">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">
                Select Files
              </h2>
              
              {filesLoading ? (
                <div className="text-center py-8">
                  <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary mx-auto"></div>
                  <p className="text-gray-500 mt-2">Loading files...</p>
                </div>
              ) : availableFiles && availableFiles.length > 0 ? (
                <div className="space-y-3 max-h-96 overflow-y-auto">
                  {availableFiles.map((file: any) => {
                    const FileIcon = getFileIcon(file.type)
                    return (
                      <div key={file.id} className="flex items-center space-x-3 p-3 border border-gray-200 rounded-lg hover:bg-gray-50">
                        <FileIcon className="w-5 h-5 text-gray-500" />
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-medium text-gray-900 truncate">
                            {file.name}
                          </p>
                          <p className="text-xs text-gray-500">
                            {file.type} • {file.size}
                          </p>
                        </div>
                        <input
                          type="checkbox"
                          className="h-4 w-4 text-primary focus:ring-primary border-gray-300 rounded"
                        />
                      </div>
                    )
                  })}
                </div>
              ) : (
                <div className="text-center py-8">
                  <FileText className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                  <p className="text-gray-500">No files available</p>
                  <p className="text-sm text-gray-400">Upload files first to start comparing</p>
                </div>
              )}
            </div>

            {/* Actions */}
            <div className="card p-6">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">
                Actions
              </h2>
              
              <div className="space-y-3">
                <button
                  onClick={handleStartComparison}
                  disabled={!config.name || !availableFiles?.length}
                  className="btn btn-primary w-full btn-lg"
                >
                  <Play className="w-4 h-4 mr-2" />
                  Start Comparison
                </button>
                
                <button className="btn btn-outline w-full">
                  <Settings className="w-4 h-4 mr-2" />
                  Save Configuration
                </button>
                
                <button className="btn btn-outline w-full">
                  <Download className="w-4 h-4 mr-2" />
                  Export Config
                </button>
              </div>
            </div>

            {/* Quick Stats */}
            <div className="card p-6">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">
                Quick Stats
              </h2>
              
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Selected Files:</span>
                  <span className="text-sm font-medium">0</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Algorithm:</span>
                  <span className="text-sm font-medium capitalize">
                    {config.algorithm.replace('_', ' ')}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Estimated Time:</span>
                  <span className="text-sm font-medium">~2-5 min</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Compare
