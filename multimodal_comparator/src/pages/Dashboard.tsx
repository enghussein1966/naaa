import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import {
  Upload,
  BarChart3,
  FileText,
  Clock,
  TrendingUp,
  Users,
  Activity,
  ArrowRight,
  Plus,
} from 'lucide-react'
import { api } from '../lib/api'

interface DashboardStats {
  totalFiles: number
  totalComparisons: number
  recentActivity: number
  successRate: number
}

interface RecentComparison {
  id: string
  name: string
  status: 'completed' | 'processing' | 'failed'
  createdAt: string
  type: string
}

const Dashboard = () => {
  const [stats, setStats] = useState<DashboardStats>({
    totalFiles: 0,
    totalComparisons: 0,
    recentActivity: 0,
    successRate: 0,
  })

  const { data: recentComparisons, isLoading } = useQuery({
    queryKey: ['recent-comparisons'],
    queryFn: async () => {
      const response = await api.get('/comparisons/recent')
      return response.data.comparisons || []
    },
  })

  useEffect(() => {
    // Simulate fetching dashboard stats
    setStats({
      totalFiles: 1247,
      totalComparisons: 89,
      recentActivity: 12,
      successRate: 98.5,
    })
  }, [])

  const statCards = [
    {
      title: 'Total Files',
      value: stats.totalFiles.toLocaleString(),
      icon: FileText,
      color: 'text-blue-600',
      bgColor: 'bg-blue-100',
    },
    {
      title: 'Comparisons',
      value: stats.totalComparisons.toLocaleString(),
      icon: BarChart3,
      color: 'text-green-600',
      bgColor: 'bg-green-100',
    },
    {
      title: 'Recent Activity',
      value: stats.recentActivity.toLocaleString(),
      icon: Activity,
      color: 'text-purple-600',
      bgColor: 'bg-purple-100',
    },
    {
      title: 'Success Rate',
      value: `${stats.successRate}%`,
      icon: TrendingUp,
      color: 'text-orange-600',
      bgColor: 'bg-orange-100',
    },
  ]

  const quickActions = [
    {
      title: 'Upload Files',
      description: 'Upload new files for comparison',
      icon: Upload,
      href: '/upload',
      color: 'bg-blue-500',
    },
    {
      title: 'New Comparison',
      description: 'Start a new comparison analysis',
      icon: BarChart3,
      href: '/compare',
      color: 'bg-green-500',
    },
    {
      title: 'View Results',
      description: 'Browse previous comparison results',
      icon: FileText,
      href: '/results',
      color: 'bg-purple-500',
    },
  ]

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'text-green-600 bg-green-100'
      case 'processing':
        return 'text-yellow-600 bg-yellow-100'
      case 'failed':
        return 'text-red-600 bg-red-100'
      default:
        return 'text-gray-600 bg-gray-100'
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600 mt-2">
            Welcome back! Here's what's happening with your multimodal comparisons.
          </p>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          {statCards.map((stat, index) => {
            const Icon = stat.icon
            return (
              <div key={index} className="card p-6">
                <div className="flex items-center">
                  <div className={`p-3 rounded-lg ${stat.bgColor}`}>
                    <Icon className={`w-6 h-6 ${stat.color}`} />
                  </div>
                  <div className="ml-4">
                    <p className="text-sm font-medium text-gray-600">{stat.title}</p>
                    <p className="text-2xl font-bold text-gray-900">{stat.value}</p>
                  </div>
                </div>
              </div>
            )
          })}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Quick Actions */}
          <div className="lg:col-span-1">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Quick Actions</h2>
            <div className="space-y-4">
              {quickActions.map((action, index) => {
                const Icon = action.icon
                return (
                  <Link
                    key={index}
                    to={action.href}
                    className="block p-4 bg-white rounded-lg border border-gray-200 hover:border-gray-300 hover:shadow-md transition-all"
                  >
                    <div className="flex items-center">
                      <div className={`p-2 rounded-lg ${action.color}`}>
                        <Icon className="w-5 h-5 text-white" />
                      </div>
                      <div className="ml-3 flex-1">
                        <h3 className="text-sm font-medium text-gray-900">
                          {action.title}
                        </h3>
                        <p className="text-sm text-gray-500">{action.description}</p>
                      </div>
                      <ArrowRight className="w-4 h-4 text-gray-400" />
                    </div>
                  </Link>
                )
              })}
            </div>
          </div>

          {/* Recent Activity */}
          <div className="lg:col-span-2">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-semibold text-gray-900">Recent Activity</h2>
              <Link
                to="/results"
                className="text-sm text-primary hover:text-primary/80 flex items-center"
              >
                View all
                <ArrowRight className="w-4 h-4 ml-1" />
              </Link>
            </div>

            <div className="card">
              {isLoading ? (
                <div className="p-6 text-center">
                  <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary mx-auto"></div>
                  <p className="text-gray-500 mt-2">Loading recent activity...</p>
                </div>
              ) : recentComparisons && recentComparisons.length > 0 ? (
                <div className="divide-y divide-gray-200">
                  {recentComparisons.map((comparison: RecentComparison) => (
                    <div key={comparison.id} className="p-4 hover:bg-gray-50">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center space-x-3">
                          <div className="flex-shrink-0">
                            <div className="w-8 h-8 bg-gray-100 rounded-lg flex items-center justify-center">
                              <FileText className="w-4 h-4 text-gray-600" />
                            </div>
                          </div>
                          <div>
                            <p className="text-sm font-medium text-gray-900">
                              {comparison.name}
                            </p>
                            <p className="text-sm text-gray-500">
                              {comparison.type} • {comparison.createdAt}
                            </p>
                          </div>
                        </div>
                        <div className="flex items-center space-x-2">
                          <span
                            className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(
                              comparison.status
                            )}`}
                          >
                            {comparison.status}
                          </span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="p-6 text-center">
                  <FileText className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                  <h3 className="text-sm font-medium text-gray-900 mb-2">
                    No recent activity
                  </h3>
                  <p className="text-sm text-gray-500 mb-4">
                    Get started by uploading files or creating a new comparison.
                  </p>
                  <Link
                    to="/upload"
                    className="btn btn-primary btn-sm inline-flex items-center"
                  >
                    <Plus className="w-4 h-4 mr-2" />
                    Upload Files
                  </Link>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Dashboard
