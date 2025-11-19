import { useState } from 'react'
import { useForm } from 'react-hook-form'
import {
  Bell,
  Shield,
  Palette,
  Globe,
  Save,
  Loader2,
  Moon,
  Sun,
  Monitor,
} from 'lucide-react'

interface SettingsForm {
  notifications: {
    email: boolean
    push: boolean
    comparisonComplete: boolean
    systemUpdates: boolean
  }
  privacy: {
    dataSharing: boolean
    analytics: boolean
    marketing: boolean
  }
  appearance: {
    theme: 'light' | 'dark' | 'system'
    language: string
  }
  api: {
    rateLimit: number
    timeout: number
  }
}

const Settings = () => {
  const [isSaving, setIsSaving] = useState(false)
  const [activeTab, setActiveTab] = useState('notifications')

  const { register, handleSubmit, watch, setValue } = useForm<SettingsForm>({
    defaultValues: {
      notifications: {
        email: true,
        push: true,
        comparisonComplete: true,
        systemUpdates: false,
      },
      privacy: {
        dataSharing: false,
        analytics: true,
        marketing: false,
      },
      appearance: {
        theme: 'system',
        language: 'en',
      },
      api: {
        rateLimit: 100,
        timeout: 30,
      },
    },
  })

  const onSubmit = async (data: SettingsForm) => {
    setIsSaving(true)
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000))
      console.log('Settings saved:', data)
    } catch (error) {
      console.error('Failed to save settings:', error)
    } finally {
      setIsSaving(false)
    }
  }

  const tabs = [
    { id: 'notifications', name: 'Notifications', icon: Bell },
    { id: 'privacy', name: 'Privacy', icon: Shield },
    { id: 'appearance', name: 'Appearance', icon: Palette },
    { id: 'api', name: 'API Settings', icon: Globe },
  ]

  const themes = [
    { value: 'light', label: 'Light', icon: Sun },
    { value: 'dark', label: 'Dark', icon: Moon },
    { value: 'system', label: 'System', icon: Monitor },
  ]

  const languages = [
    { value: 'en', label: 'English' },
    { value: 'es', label: 'Spanish' },
    { value: 'fr', label: 'French' },
    { value: 'de', label: 'German' },
    { value: 'zh', label: 'Chinese' },
  ]

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Settings</h1>
          <p className="text-gray-600 mt-2">
            Manage your application preferences and account settings.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
          {/* Sidebar */}
          <div className="lg:col-span-1">
            <nav className="space-y-1">
              {tabs.map((tab) => {
                const Icon = tab.icon
                return (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`w-full flex items-center px-3 py-2 text-sm font-medium rounded-md transition-colors ${
                      activeTab === tab.id
                        ? 'bg-primary text-white'
                        : 'text-gray-700 hover:text-gray-900 hover:bg-gray-100'
                    }`}
                  >
                    <Icon className="w-4 h-4 mr-3" />
                    {tab.name}
                  </button>
                )
              })}
            </nav>
          </div>

          {/* Content */}
          <div className="lg:col-span-3">
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
              {/* Notifications Tab */}
              {activeTab === 'notifications' && (
                <div className="card p-6">
                  <h2 className="text-xl font-semibold text-gray-900 mb-6">
                    Notification Preferences
                  </h2>
                  
                  <div className="space-y-6">
                    <div>
                      <h3 className="text-lg font-medium text-gray-900 mb-4">
                        Email Notifications
                      </h3>
                      <div className="space-y-4">
                        <label className="flex items-center">
                          <input
                            {...register('notifications.email')}
                            type="checkbox"
                            className="h-4 w-4 text-primary focus:ring-primary border-gray-300 rounded"
                          />
                          <span className="ml-3 text-sm text-gray-700">
                            Send email notifications
                          </span>
                        </label>
                        
                        <label className="flex items-center">
                          <input
                            {...register('notifications.comparisonComplete')}
                            type="checkbox"
                            className="h-4 w-4 text-primary focus:ring-primary border-gray-300 rounded"
                          />
                          <span className="ml-3 text-sm text-gray-700">
                            Notify when comparisons are completed
                          </span>
                        </label>
                        
                        <label className="flex items-center">
                          <input
                            {...register('notifications.systemUpdates')}
                            type="checkbox"
                            className="h-4 w-4 text-primary focus:ring-primary border-gray-300 rounded"
                          />
                          <span className="ml-3 text-sm text-gray-700">
                            Notify about system updates
                          </span>
                        </label>
                      </div>
                    </div>

                    <div>
                      <h3 className="text-lg font-medium text-gray-900 mb-4">
                        Push Notifications
                      </h3>
                      <label className="flex items-center">
                        <input
                          {...register('notifications.push')}
                          type="checkbox"
                          className="h-4 w-4 text-primary focus:ring-primary border-gray-300 rounded"
                        />
                        <span className="ml-3 text-sm text-gray-700">
                          Enable push notifications
                        </span>
                      </label>
                    </div>
                  </div>
                </div>
              )}

              {/* Privacy Tab */}
              {activeTab === 'privacy' && (
                <div className="card p-6">
                  <h2 className="text-xl font-semibold text-gray-900 mb-6">
                    Privacy Settings
                  </h2>
                  
                  <div className="space-y-6">
                    <div>
                      <h3 className="text-lg font-medium text-gray-900 mb-4">
                        Data Sharing
                      </h3>
                      <div className="space-y-4">
                        <label className="flex items-center">
                          <input
                            {...register('privacy.dataSharing')}
                            type="checkbox"
                            className="h-4 w-4 text-primary focus:ring-primary border-gray-300 rounded"
                          />
                          <span className="ml-3 text-sm text-gray-700">
                            Allow data sharing for research purposes
                          </span>
                        </label>
                        
                        <label className="flex items-center">
                          <input
                            {...register('privacy.analytics')}
                            type="checkbox"
                            className="h-4 w-4 text-primary focus:ring-primary border-gray-300 rounded"
                          />
                          <span className="ml-3 text-sm text-gray-700">
                            Enable usage analytics
                          </span>
                        </label>
                        
                        <label className="flex items-center">
                          <input
                            {...register('privacy.marketing')}
                            type="checkbox"
                            className="h-4 w-4 text-primary focus:ring-primary border-gray-300 rounded"
                          />
                          <span className="ml-3 text-sm text-gray-700">
                            Receive marketing communications
                          </span>
                        </label>
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {/* Appearance Tab */}
              {activeTab === 'appearance' && (
                <div className="card p-6">
                  <h2 className="text-xl font-semibold text-gray-900 mb-6">
                    Appearance Settings
                  </h2>
                  
                  <div className="space-y-6">
                    <div>
                      <h3 className="text-lg font-medium text-gray-900 mb-4">
                        Theme
                      </h3>
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        {themes.map((theme) => {
                          const Icon = theme.icon
                          return (
                            <label
                              key={theme.value}
                              className={`relative flex items-center p-4 border rounded-lg cursor-pointer ${
                                watch('appearance.theme') === theme.value
                                  ? 'border-primary bg-primary/5'
                                  : 'border-gray-200 hover:border-gray-300'
                              }`}
                            >
                              <input
                                {...register('appearance.theme')}
                                type="radio"
                                value={theme.value}
                                className="sr-only"
                              />
                              <Icon className="w-5 h-5 mr-3 text-gray-600" />
                              <span className="text-sm font-medium text-gray-700">
                                {theme.label}
                              </span>
                            </label>
                          )
                        })}
                      </div>
                    </div>

                    <div>
                      <h3 className="text-lg font-medium text-gray-900 mb-4">
                        Language
                      </h3>
                      <select
                        {...register('appearance.language')}
                        className="input max-w-xs"
                      >
                        {languages.map((lang) => (
                          <option key={lang.value} value={lang.value}>
                            {lang.label}
                          </option>
                        ))}
                      </select>
                    </div>
                  </div>
                </div>
              )}

              {/* API Settings Tab */}
              {activeTab === 'api' && (
                <div className="card p-6">
                  <h2 className="text-xl font-semibold text-gray-900 mb-6">
                    API Settings
                  </h2>
                  
                  <div className="space-y-6">
                    <div>
                      <h3 className="text-lg font-medium text-gray-900 mb-4">
                        Rate Limiting
                      </h3>
                      <div className="max-w-xs">
                        <label className="label">Requests per minute</label>
                        <input
                          {...register('api.rateLimit', { valueAsNumber: true })}
                          type="number"
                          min="1"
                          max="1000"
                          className="input"
                        />
                      </div>
                    </div>

                    <div>
                      <h3 className="text-lg font-medium text-gray-900 mb-4">
                        Timeout Settings
                      </h3>
                      <div className="max-w-xs">
                        <label className="label">Request timeout (seconds)</label>
                        <input
                          {...register('api.timeout', { valueAsNumber: true })}
                          type="number"
                          min="5"
                          max="300"
                          className="input"
                        />
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {/* Save Button */}
              <div className="flex justify-end">
                <button
                  type="submit"
                  disabled={isSaving}
                  className="btn btn-primary"
                >
                  {isSaving ? (
                    <>
                      <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                      Saving...
                    </>
                  ) : (
                    <>
                      <Save className="w-4 h-4 mr-2" />
                      Save Settings
                    </>
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Settings
