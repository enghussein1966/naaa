import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import {
  Search,
  Filter,
  Download,
  Eye,
  BarChart3,
  Calendar,
  Clock,
  CheckCircle,
  AlertCircle,
  Loader2,
} from 'lucide-react'
import { api } from '../lib/api'

interface ComparisonResult {
  id: string
  name: string
  status: 'completed' | 'processing' | 'failed'
  createdAt: string
  completedAt?: string
  algorithm: string
  totalFiles: number
  similarityScore: number
  topMatches: Array<{
    file1: string
    file2: string
    score: number
  }>
}

const Results = () => {
  const [searchTerm, setSearchTerm] = useState('')
  const [statusFilter, setStatusFilter] = useState('all')
  const [sortBy, setSortBy] = useState('createdAt')

  const { data: results, isLoading } = useQuery({
    queryKey: ['comparison-results', searchTerm, statusFilter, sortBy],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (searchTerm) params.append('search', searchTerm)
      if (statusFilter !== 'all') params.append('status', statusFilter)
      params.append('sort', sortBy)
      
      const response = await api.get(`/comparisons?${params.toString()}`)
      return response.data.results || []
    },
  })

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-500" />
      case 'processing':
        return <Loader2 className="w-5 h-5 text-blue-500 animate-spin" />
      case 'failed':
        return <AlertCircle className="w-5 h-5 text-red-500" />
      default:
        return null
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'text-green-600 bg-green-100'
      case 'processing':
        return 'text-blue-600 bg-blue-100'
      case 'failed':
        return 'text-red-600 bg-red-100'
      default:
        return 'text-gray-600 bg-gray-100'
    }
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  }

  const formatDuration = (startDate: string, endDate?: string) => {
    const start = new Date(startDate)
    const end = endDate ? new Date(endDate) : new Date()
    const diffMs = end.getTime() - start.getTime()
    const diffMins = Math.floor(diffMs / 60000)
    
    if (diffMins < 1) return '< 1 min'
    if (diffMins < 60) return `${diffMins} min`
    
    const diffHours = Math.floor(diffMins / 60)
    const remainingMins = diffMins % 60
    return `${diffHours}h ${remainingMins}m`
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Comparison Results</h1>
          <p className="text-gray-600 mt-2">
            View and analyze your multimodal comparison results.
          </p>
        </div>

        {/* Filters and Search */}
        <div className="card p-6 mb-6">
          <div className="flex flex-col md:flex-row gap-4">
            {/* Search */}
            <div className="flex-1">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400" />
                <input
                  type="text"
                  placeholder="Search comparisons..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="input pl-10"
                />
              </div>
            </div>

            {/* Status Filter */}
            <div className="md:w-48">
              <select
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="input"
              >
                <option value="all">All Status</option>
                <option value="completed">Completed</option>
                <option value="processing">Processing</option>
                <option value="failed">Failed</option>
              </select>
            </div>

            {/* Sort */}
            <div className="md:w-48">
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value)}
                className="input"
              >
                <option value="createdAt">Date Created</option>
                <option value="name">Name</option>
                <option value="status">Status</option>
                <option value="similarityScore">Similarity Score</option>
              </select>
            </div>
          </div>
        </div>

        {/* Results List */}
        {isLoading ? (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto"></div>
            <p className="text-gray-500 mt-4">Loading results...</p>
          </div>
        ) : results && results.length > 0 ? (
          <div className="space-y-4">
            {results.map((result: ComparisonResult) => (
              <div key={result.id} className="card p-6 hover:shadow-md transition-shadow">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3 mb-2">
                      <h3 className="text-lg font-semibold text-gray-900">
                        {result.name}
                      </h3>
                      <span
                        className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(
                          result.status
                        )}`}
                      >
                        {getStatusIcon(result.status)}
                        <span className="ml-1 capitalize">{result.status}</span>
                      </span>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-4">
                      <div className="flex items-center space-x-2 text-sm text-gray-600">
                        <Calendar className="w-4 h-4" />
                        <span>Created: {formatDate(result.createdAt)}</span>
                      </div>
                      
                      <div className="flex items-center space-x-2 text-sm text-gray-600">
                        <Clock className="w-4 h-4" />
                        <span>
                          Duration: {formatDuration(result.createdAt, result.completedAt)}
                        </span>
                      </div>
                      
                      <div className="flex items-center space-x-2 text-sm text-gray-600">
                        <BarChart3 className="w-4 h-4" />
                        <span>Algorithm: {result.algorithm.replace('_', ' ')}</span>
                      </div>
                      
                      <div className="flex items-center space-x-2 text-sm text-gray-600">
                        <span>Files: {result.totalFiles}</span>
                      </div>
                    </div>

                    {result.status === 'completed' && result.topMatches && result.topMatches.length > 0 && (
                      <div className="mb-4">
                        <h4 className="text-sm font-medium text-gray-900 mb-2">
                          Top Matches:
                        </h4>
                        <div className="space-y-1">
                          {result.topMatches.slice(0, 3).map((match, index) => (
                            <div key={index} className="flex items-center justify-between text-sm">
                              <span className="text-gray-600">
                                {match.file1} ↔ {match.file2}
                              </span>
                              <span className="font-medium text-primary">
                                {(match.score * 100).toFixed(1)}%
                              </span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    <div className="flex items-center space-x-4">
                      <button className="btn btn-outline btn-sm">
                        <Eye className="w-4 h-4 mr-2" />
                        View Details
                      </button>
                      
                      {result.status === 'completed' && (
                        <button className="btn btn-outline btn-sm">
                          <Download className="w-4 h-4 mr-2" />
                          Download Report
                        </button>
                      )}
                    </div>
                  </div>

                  {result.status === 'completed' && (
                    <div className="text-right">
                      <div className="text-2xl font-bold text-primary">
                        {(result.similarityScore * 100).toFixed(1)}%
                      </div>
                      <div className="text-sm text-gray-500">Similarity Score</div>
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-12">
            <BarChart3 className="w-16 h-16 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">
              No comparison results found
            </h3>
            <p className="text-gray-500 mb-6">
              Start by creating your first comparison to see results here.
            </p>
            <button className="btn btn-primary">
              Create Comparison
            </button>
          </div>
        )}
      </div>
    </div>
  )
}

export default Results
