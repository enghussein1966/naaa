import React, { useEffect, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import {
  ChartBarIcon,
  DocumentDuplicateIcon,
  UsersIcon,
  PlayIcon,
  CloudArrowUpIcon,
  ExclamationTriangleIcon,
} from '@heroicons/react/24/outline'
import api from '../services/api'
import { DashboardStats, SystemMetrics } from '../types'
import LoadingSpinner from '../components/UI/LoadingSpinner'

const Dashboard: React.FC = () => {
  const [systemMetrics, setSystemMetrics] = useState<SystemMetrics | null>(null)

  // Fetch dashboard statistics
  const { data: stats, isLoading: statsLoading } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: async () => {
      const response = await api.get<DashboardStats>('/admin/dashboard/stats')
      return response.data
    },
    refetchInterval: 30000, // Refetch every 30 seconds
  })

  // Fetch system metrics
  useEffect(() => {
    const fetchMetrics = async () => {
      try {
        const response = await api.get<SystemMetrics>('/admin/system/metrics')
        setSystemMetrics(response.data)
      } catch (error) {
        console.error('Failed to fetch system metrics:', error)
      }
    }

    fetchMetrics()
    const interval = setInterval(fetchMetrics, 10000) // Update every 10 seconds

    return () => clearInterval(interval)
  }, [])

  const formatBytes = (bytes: number) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  const formatNumber = (num: number) => {
    return new Intl.NumberFormat().format(num)
  }

  if (statsLoading) {
    return (
      <div className="flex justify-center items-center h-64">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  const statCards = [
    {
      name: 'Total Users',
      value: formatNumber(stats?.total_users || 0),
      icon: UsersIcon,
      color: 'bg-blue-500',
    },
    {
      name: 'Datasets',
      value: formatNumber(stats?.total_datasets || 0),
      icon: DocumentDuplicateIcon,
      color: 'bg-green-500',
    },
    {
      name: 'Files',
      value: formatNumber(stats?.total_files || 0),
      icon: CloudArrowUpIcon,
      color: 'bg-purple-500',
    },
    {
      name: 'Active Training Jobs',
      value: formatNumber(stats?.active_training_jobs || 0),
      icon: PlayIcon,
      color: 'bg-yellow-500',
    },
  ]

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="mt-2 text-sm text-gray-700">
          Overview of your training platform
        </p>
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        {statCards.map((stat) => (
          <div
            key={stat.name}
            className="relative overflow-hidden rounded-lg bg-white px-4 py-5 shadow sm:px-6 sm:py-6"
          >
            <dt>
              <div className={`absolute rounded-md ${stat.color} p-3`}>
                <stat.icon className="h-6 w-6 text-white" aria-hidden="true" />
              </div>
              <p className="ml-16 truncate text-sm font-medium text-gray-500">
                {stat.name}
              </p>
            </dt>
            <dd className="ml-16 flex items-baseline">
              <p className="text-2xl font-semibold text-gray-900">{stat.value}</p>
            </dd>
          </div>
        ))}
      </div>

      {/* System Metrics */}
      {systemMetrics && (
        <div className="bg-white shadow rounded-lg">
          <div className="px-4 py-5 sm:p-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">
              System Performance
            </h3>
            <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
              <div>
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-500">CPU Usage</span>
                  <span className="text-sm text-gray-900">
                    {systemMetrics.cpu_usage.toFixed(1)}%
                  </span>
                </div>
                <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
                  <div
                    className={`h-2 rounded-full ${
                      systemMetrics.cpu_usage > 80 ? 'bg-red-500' : 
                      systemMetrics.cpu_usage > 60 ? 'bg-yellow-500' : 'bg-green-500'
                    }`}
                    style={{ width: `${systemMetrics.cpu_usage}%` }}
                  ></div>
                </div>
              </div>

              <div>
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-500">Memory Usage</span>
                  <span className="text-sm text-gray-900">
                    {systemMetrics.memory_usage.toFixed(1)}%
                  </span>
                </div>
                <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
                  <div
                    className={`h-2 rounded-full ${
                      systemMetrics.memory_usage > 80 ? 'bg-red-500' : 
                      systemMetrics.memory_usage > 60 ? 'bg-yellow-500' : 'bg-green-500'
                    }`}
                    style={{ width: `${systemMetrics.memory_usage}%` }}
                  ></div>
                </div>
              </div>

              <div>
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-500">Disk Usage</span>
                  <span className="text-sm text-gray-900">
                    {systemMetrics.disk_usage.toFixed(1)}%
                  </span>
                </div>
                <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
                  <div
                    className={`h-2 rounded-full ${
                      systemMetrics.disk_usage > 80 ? 'bg-red-500' : 
                      systemMetrics.disk_usage > 60 ? 'bg-yellow-500' : 'bg-green-500'
                    }`}
                    style={{ width: `${systemMetrics.disk_usage}%` }}
                  ></div>
                </div>
              </div>

              <div>
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-500">Queue Size</span>
                  <span className="text-sm text-gray-900">
                    {systemMetrics.queue_size}
                  </span>
                </div>
                <div className="mt-2 flex items-center">
                  {systemMetrics.queue_size > 10 ? (
                    <ExclamationTriangleIcon className="h-4 w-4 text-yellow-500 mr-1" />
                  ) : (
                    <div className="h-4 w-4 bg-green-500 rounded-full mr-1"></div>
                  )}
                  <span className="text-xs text-gray-500">
                    {systemMetrics.queue_size > 10 ? 'High queue' : 'Normal'}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Storage Usage */}
      <div className="bg-white shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">
            Storage Usage
          </h3>
          <div className="flex items-center">
            <ChartBarIcon className="h-8 w-8 text-gray-400 mr-3" />
            <div>
              <p className="text-2xl font-semibold text-gray-900">
                {formatBytes(stats?.total_storage_used || 0)}
              </p>
              <p className="text-sm text-gray-500">Total storage used</p>
            </div>
          </div>
        </div>
      </div>

      {/* Recent Activities */}
      {stats?.recent_activities && stats.recent_activities.length > 0 && (
        <div className="bg-white shadow rounded-lg">
          <div className="px-4 py-5 sm:p-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">
              Recent Activities
            </h3>
            <div className="flow-root">
              <ul role="list" className="-mb-8">
                {stats.recent_activities.slice(0, 5).map((activity, index) => (
                  <li key={activity.id}>
                    <div className="relative pb-8">
                      {index !== stats.recent_activities.length - 1 && index !== 4 ? (
                        <span
                          className="absolute left-4 top-4 -ml-px h-full w-0.5 bg-gray-200"
                          aria-hidden="true"
                        />
                      ) : null}
                      <div className="relative flex space-x-3">
                        <div>
                          <span className="h-8 w-8 rounded-full bg-primary-500 flex items-center justify-center ring-8 ring-white">
                            <ChartBarIcon className="h-4 w-4 text-white" aria-hidden="true" />
                          </span>
                        </div>
                        <div className="flex min-w-0 flex-1 justify-between space-x-4 pt-1.5">
                          <div>
                            <p className="text-sm text-gray-500">
                              <span className="font-medium text-gray-900">
                                {activity.user_email}
                              </span>{' '}
                              {activity.action.toLowerCase().replace('_', ' ')} {activity.resource_type.toLowerCase()}
                            </p>
                          </div>
                          <div className="whitespace-nowrap text-right text-sm text-gray-500">
                            {new Date(activity.timestamp).toLocaleString()}
                          </div>
                        </div>
                      </div>
                    </div>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default Dashboard