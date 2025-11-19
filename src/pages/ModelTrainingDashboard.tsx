import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Legend, 
  ResponsiveContainer,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell
} from 'recharts';
import { 
  Play, 
  Pause, 
  RotateCcw, 
  Zap, 
  Clock, 
  CheckCircle, 
  AlertTriangle, 
  XCircle,
  Database,
  Cpu,
  MemoryStick,
  TrendingUp,
  TrendingDown,
  Minus
} from 'lucide-react';
import { modelTrainingService } from '@/services/modelTrainingService';
import type { ModelVersion, CacheStats } from '@/services/modelTrainingService';

// Define TrainingJob interface
interface TrainingJob {
  job_id: string;
  model_name: string;
  status: string;
  started_at: string;
  completed_at: string;
  progress: number;
}

const ModelTrainingDashboard = () => {
  const [activeModels, setActiveModels] = useState<ModelVersion[]>([]);
  const [modelHistory, setModelHistory] = useState<ModelVersion[]>([]);
  const [trainingJobs, setTrainingJobs] = useState<TrainingJob[]>([]);
  const [cacheStats, setCacheStats] = useState<CacheStats | null>(null);
  const [selectedTab, setSelectedTab] = useState('overview');
  const [loading, setLoading] = useState(true);

  // Fetch data on component mount
  useEffect(() => {
    const fetchData = async () => {
      try {
        // Fetch active models
        // For demonstration, we'll use mock data since we don't have actual endpoints
        // In a real implementation, you would call:
        // const activeModelsResponse = await modelTrainingService.getActiveModels();
        
        const mockActiveModels: ModelVersion[] = [
          {
            model_name: "xray_classifier",
            version: "20251103_143022",
            metrics: {
              precision: 0.92,
              recall: 0.88,
              f1_score: 0.90,
              roc_auc: 0.94,
              specificity: 0.91
            },
            status: "active",
            created_at: "2025-11-03T14:30:22",
            dataset_size: 12500,
            training_duration: 1800
          },
          {
            model_name: "blood_analyzer",
            version: "20251102_091545",
            metrics: {
              precision: 0.89,
              recall: 0.85,
              f1_score: 0.87,
              roc_auc: 0.91,
              specificity: 0.88
            },
            status: "active",
            created_at: "2025-11-02T09:15:45",
            dataset_size: 8750,
            training_duration: 1200
          }
        ];

        // Fetch model history
        // const historyResponse = await modelTrainingService.getModelHistory();
        const mockModelHistory: ModelVersion[] = [
          ...mockActiveModels,
          {
            model_name: "xray_classifier",
            version: "20251028_112030",
            metrics: {
              precision: 0.88,
              recall: 0.84,
              f1_score: 0.86,
              roc_auc: 0.90,
              specificity: 0.87
            },
            status: "archived",
            created_at: "2025-10-28T11:20:30",
            dataset_size: 11200,
            training_duration: 1650
          },
          {
            model_name: "xray_classifier",
            version: "20251020_164512",
            metrics: {
              precision: 0.85,
              recall: 0.81,
              f1_score: 0.83,
              roc_auc: 0.87,
              specificity: 0.84
            },
            status: "archived",
            created_at: "2025-10-20T16:45:12",
            dataset_size: 9800,
            training_duration: 1500
          }
        ];

        // Fetch training jobs
        const mockTrainingJobs: TrainingJob[] = [
          {
            job_id: "job_7f8e9d2a",
            model_name: "mri_segmentation",
            status: "running",
            started_at: "2025-11-03T15:30:00",
            completed_at: "",
            progress: 65
          },
          {
            job_id: "job_3c5b1a4f",
            model_name: "ecg_analyzer",
            status: "pending",
            started_at: "",
            completed_at: "",
            progress: 0
          }
        ];

        // Fetch cache stats
        // const cacheResponse = await modelTrainingService.getCacheStats();
        const mockCacheStats: CacheStats = {
          cache_size: 3,
          access_stats: {
            "xray_classifier:20251103_143022": 1247,
            "blood_analyzer:20251102_091545": 892,
            "mri_segmentation:20251015_102533": 456
          },
          last_access: {
            "xray_classifier:20251103_143022": Date.now() - 300000,
            "blood_analyzer:20251102_091545": Date.now() - 1200000,
            "mri_segmentation:20251015_102533": Date.now() - 3600000
          }
        };

        setActiveModels(mockActiveModels);
        setModelHistory(mockModelHistory);
        setTrainingJobs(mockTrainingJobs);
        setCacheStats(mockCacheStats);
      } catch (error) {
        console.error('Error fetching model training data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
    
    // Set up polling for real-time updates
    const interval = setInterval(fetchData, 30000);
    return () => clearInterval(interval);
  }, []);

  const triggerTraining = async (modelName: string) => {
    try {
      // In a real implementation:
      // await modelTrainingService.triggerTraining({
      //   model_name: modelName,
      //   modality: modelName.split('_')[0],
      //   department: 'radiology',
      //   site: 'main_hospital',
      //   force_retrain: true
      // });
      
      alert(`Training triggered for ${modelName}`);
    } catch (error) {
      console.error('Error triggering training:', error);
    }
  };

  const promoteModel = async (modelName: string, version: string) => {
    try {
      // In a real implementation:
      // await modelTrainingService.promoteModel({
      //   model_name: modelName,
      //   version: version
      // });
      
      alert(`Model ${modelName} version ${version} promoted to active`);
    } catch (error) {
      console.error('Error promoting model:', error);
    }
  };

  const rollbackModel = async (modelName: string) => {
    try {
      // In a real implementation:
      // await modelTrainingService.rollbackModel(modelName);
      
      alert(`Model ${modelName} rolled back to previous version`);
    } catch (error) {
      console.error('Error rolling back model:', error);
    }
  };

  const warmUpCache = async () => {
    try {
      // In a real implementation:
      // await modelTrainingService.warmUpCache();
      
      alert('Cache warm-up initiated');
    } catch (error) {
      console.error('Error warming up cache:', error);
    }
  };

  // Prepare data for charts
  const performanceData = activeModels.map(model => ({
    name: model.model_name,
    precision: model.metrics.precision,
    recall: model.metrics.recall,
    f1: model.metrics.f1_score,
    auc: model.metrics.roc_auc
  }));

  const trainingHistoryData = modelHistory
    .filter(model => model.model_name === 'xray_classifier')
    .map(model => ({
      version: model.version.substring(0, 8),
      f1: model.metrics.f1_score,
      precision: model.metrics.precision,
      recall: model.metrics.recall
    }))
    .slice(0, 5);

  const statusColors = {
    active: '#10B981',
    candidate: '#3B82F6',
    archived: '#9CA3AF',
    running: '#F59E0B',
    pending: '#6B7280',
    completed: '#10B981'
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading model training dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Model Training Dashboard</h1>
            <p className="text-gray-600">Monitor and manage automated model training</p>
          </div>
          <div className="flex space-x-2">
            <Button onClick={warmUpCache} variant="outline">
              <Zap className="h-4 w-4 mr-2" />
              Warm Up Cache
            </Button>
            <Button>
              <Play className="h-4 w-4 mr-2" />
              Start All Training
            </Button>
          </div>
        </div>

        {/* Quick Stats */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Active Models</CardTitle>
              <CheckCircle className="h-4 w-4 text-green-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{activeModels.length}</div>
              <p className="text-xs text-muted-foreground">Currently serving predictions</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Training Jobs</CardTitle>
              <Cpu className="h-4 w-4 text-blue-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {trainingJobs.filter(job => job.status === 'running').length}
              </div>
              <p className="text-xs text-muted-foreground">
                {trainingJobs.filter(job => job.status === 'pending').length} pending
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Model Versions</CardTitle>
              <Database className="h-4 w-4 text-purple-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{modelHistory.length}</div>
              <p className="text-xs text-muted-foreground">Total versions tracked</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Cache Efficiency</CardTitle>
              <MemoryStick className="h-4 w-4 text-yellow-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {cacheStats ? Math.round((Object.keys(cacheStats.access_stats).length / (cacheStats.cache_size || 1)) * 100) : 0}%
              </div>
              <p className="text-xs text-muted-foreground">Hit rate last 24h</p>
            </CardContent>
          </Card>
        </div>

        {/* Tabs */}
        <Tabs value={selectedTab} onValueChange={setSelectedTab}>
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="models">Models</TabsTrigger>
            <TabsTrigger value="training">Training</TabsTrigger>
            <TabsTrigger value="performance">Performance</TabsTrigger>
          </TabsList>

          {/* Overview Tab */}
          <TabsContent value="overview" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Active Models */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <CheckCircle className="h-5 w-5 mr-2" />
                    Active Models
                  </CardTitle>
                  <CardDescription>Currently serving predictions</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {activeModels.map((model, index) => (
                      <div key={index} className="flex items-center justify-between p-4 border rounded-lg">
                        <div>
                          <h3 className="font-medium">{model.model_name}</h3>
                          <p className="text-sm text-gray-500">Version: {model.version}</p>
                          <div className="flex items-center mt-1">
                            <Badge variant="default">F1: {model.metrics.f1_score.toFixed(3)}</Badge>
                            <Badge variant="secondary" className="ml-2">
                              AUC: {model.metrics.roc_auc.toFixed(3)}
                            </Badge>
                          </div>
                        </div>
                        <div className="flex space-x-2">
                          <Button size="sm" variant="outline" onClick={() => rollbackModel(model.model_name)}>
                            <RotateCcw className="h-4 w-4" />
                          </Button>
                          <Button size="sm" onClick={() => triggerTraining(model.model_name)}>
                            <Play className="h-4 w-4" />
                          </Button>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>

              {/* Training Jobs */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Cpu className="h-5 w-5 mr-2" />
                    Training Jobs
                  </CardTitle>
                  <CardDescription>Current and pending training tasks</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {trainingJobs.map((job, index) => (
                      <div key={index} className="flex items-center justify-between p-4 border rounded-lg">
                        <div>
                          <h3 className="font-medium">{job.model_name}</h3>
                          <p className="text-sm text-gray-500">Job ID: {job.job_id.substring(0, 8)}...</p>
                          <div className="flex items-center mt-1">
                            <Badge 
                              variant={
                                job.status === 'running' ? 'default' : 
                                job.status === 'pending' ? 'secondary' : 'outline'
                              }
                            >
                              {job.status}
                            </Badge>
                            {job.status === 'running' && (
                              <div className="ml-2 w-24 bg-gray-200 rounded-full h-2">
                                <div 
                                  className="bg-blue-600 h-2 rounded-full" 
                                  style={{ width: `${job.progress}%` }}
                                ></div>
                              </div>
                            )}
                          </div>
                        </div>
                        <div className="flex space-x-2">
                          <Button size="sm" variant="outline">
                            <Pause className="h-4 w-4" />
                          </Button>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* Performance Chart */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <TrendingUp className="h-5 w-5 mr-2" />
                  Model Performance Comparison
                </CardTitle>
                <CardDescription>Key metrics across active models</CardDescription>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={performanceData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis domain={[0.8, 1]} />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="precision" fill="#8884d8" name="Precision" />
                    <Bar dataKey="recall" fill="#82ca9d" name="Recall" />
                    <Bar dataKey="f1" fill="#ffc658" name="F1-Score" />
                    <Bar dataKey="auc" fill="#ff7300" name="ROC-AUC" />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Models Tab */}
          <TabsContent value="models" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Model Registry</CardTitle>
                <CardDescription>Complete history of all model versions</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Model</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Version</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">F1-Score</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">AUC</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Dataset Size</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Created</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-200">
                      {modelHistory.map((model, index) => (
                        <tr key={index}>
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                            {model.model_name}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            {model.version}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <Badge 
                              variant="outline" 
                              style={{ 
                                backgroundColor: statusColors[model.status as keyof typeof statusColors] + '20',
                                color: statusColors[model.status as keyof typeof statusColors]
                              }}
                            >
                              {model.status}
                            </Badge>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                            {model.metrics.f1_score.toFixed(3)}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                            {model.metrics.roc_auc.toFixed(3)}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            {model.dataset_size.toLocaleString()}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            {new Date(model.created_at).toLocaleDateString()}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                            <div className="flex space-x-2">
                              {model.status === 'candidate' && (
                                <Button 
                                  size="sm" 
                                  variant="outline" 
                                  onClick={() => promoteModel(model.model_name, model.version)}
                                >
                                  Promote
                                </Button>
                              )}
                              {model.status === 'active' && (
                                <Button 
                                  size="sm" 
                                  variant="outline" 
                                  onClick={() => rollbackModel(model.model_name)}
                                >
                                  Rollback
                                </Button>
                              )}
                              <Button size="sm" variant="outline" onClick={() => triggerTraining(model.model_name)}>
                                Retrain
                              </Button>
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Training Tab */}
          <TabsContent value="training" className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Training Jobs */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Cpu className="h-5 w-5 mr-2" />
                    Training Pipeline
                  </CardTitle>
                  <CardDescription>Current and queued training jobs</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {trainingJobs.map((job, index) => (
                      <div key={index} className="p-4 border rounded-lg">
                        <div className="flex justify-between">
                          <div>
                            <h3 className="font-medium">{job.model_name}</h3>
                            <p className="text-sm text-gray-500">Job ID: {job.job_id}</p>
                          </div>
                          <Badge 
                            variant={
                              job.status === 'running' ? 'default' : 
                              job.status === 'pending' ? 'secondary' : 'outline'
                            }
                          >
                            {job.status}
                          </Badge>
                        </div>
                        
                        {job.status === 'running' && (
                          <div className="mt-3">
                            <div className="flex justify-between text-sm mb-1">
                              <span>Progress</span>
                              <span>{job.progress}%</span>
                            </div>
                            <div className="w-full bg-gray-200 rounded-full h-2">
                              <div 
                                className="bg-blue-600 h-2 rounded-full" 
                                style={{ width: `${job.progress}%` }}
                              ></div>
                            </div>
                            <div className="flex justify-between text-xs text-gray-500 mt-1">
                              <span>Started: {new Date(job.started_at).toLocaleTimeString()}</span>
                              <span>
                                ETA: {Math.round((100 - job.progress) * 0.5)} min
                              </span>
                            </div>
                          </div>
                        )}
                        
                        {job.status === 'pending' && (
                          <div className="mt-3 text-sm text-gray-500">
                            Waiting in queue...
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>

              {/* Resource Usage */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <MemoryStick className="h-5 w-5 mr-2" />
                    Resource Usage
                  </CardTitle>
                  <CardDescription>Training resource consumption</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="flex items-center justify-between p-3 bg-blue-50 rounded-lg">
                      <div className="flex items-center">
                        <Cpu className="h-5 w-5 text-blue-600 mr-2" />
                        <span>GPU Utilization</span>
                      </div>
                      <Badge variant="default">78%</Badge>
                    </div>
                    
                    <div className="flex items-center justify-between p-3 bg-green-50 rounded-lg">
                      <div className="flex items-center">
                        <MemoryStick className="h-5 w-5 text-green-600 mr-2" />
                        <span>Memory Usage</span>
                      </div>
                      <Badge variant="default">65%</Badge>
                    </div>
                    
                    <div className="flex items-center justify-between p-3 bg-yellow-50 rounded-lg">
                      <div className="flex items-center">
                        <Database className="h-5 w-5 text-yellow-600 mr-2" />
                        <span>Storage</span>
                      </div>
                      <Badge variant="secondary">42 GB / 128 GB</Badge>
                    </div>
                    
                    <div className="pt-4 border-t">
                      <h4 className="font-medium mb-2">Training Queue</h4>
                      <div className="space-y-2">
                        <div className="flex items-center justify-between text-sm">
                          <span>High Priority</span>
                          <Badge variant="outline">3 jobs</Badge>
                        </div>
                        <div className="flex items-center justify-between text-sm">
                          <span>Normal Priority</span>
                          <Badge variant="outline">7 jobs</Badge>
                        </div>
                        <div className="flex items-center justify-between text-sm">
                          <span>Low Priority</span>
                          <Badge variant="outline">12 jobs</Badge>
                        </div>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          {/* Performance Tab */}
          <TabsContent value="performance" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Training History */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <TrendingUp className="h-5 w-5 mr-2" />
                    Training History
                  </CardTitle>
                  <CardDescription>X-Ray Classifier performance trend</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <LineChart data={trainingHistoryData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="version" />
                      <YAxis domain={[0.8, 1]} />
                      <Tooltip />
                      <Legend />
                      <Line 
                        type="monotone" 
                        dataKey="f1" 
                        stroke="#8884d8" 
                        name="F1-Score" 
                        strokeWidth={2}
                        dot={{ r: 4 }}
                        activeDot={{ r: 6 }}
                      />
                      <Line 
                        type="monotone" 
                        dataKey="precision" 
                        stroke="#82ca9d" 
                        name="Precision" 
                        strokeWidth={2}
                      />
                      <Line 
                        type="monotone" 
                        dataKey="recall" 
                        stroke="#ffc658" 
                        name="Recall" 
                        strokeWidth={2}
                      />
                    </LineChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Model Distribution */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Database className="h-5 w-5 mr-2" />
                    Model Distribution
                  </CardTitle>
                  <CardDescription>Model versions by status</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="flex items-center justify-center h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={[
                            { name: 'Active', value: activeModels.length },
                            { name: 'Candidate', value: modelHistory.filter(m => m.status === 'candidate').length },
                            { name: 'Archived', value: modelHistory.filter(m => m.status === 'archived').length }
                          ]}
                          cx="50%"
                          cy="50%"
                          labelLine={false}
                          outerRadius={80}
                          fill="#8884d8"
                          dataKey="value"
                          label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                        >
                          <Cell fill={statusColors.active} />
                          <Cell fill={statusColors.candidate} />
                          <Cell fill={statusColors.archived} />
                        </Pie>
                        <Tooltip />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                  <div className="flex justify-center space-x-4 mt-4">
                    <div className="flex items-center">
                      <div className="w-3 h-3 bg-green-500 rounded-full mr-2"></div>
                      <span className="text-sm">Active</span>
                    </div>
                    <div className="flex items-center">
                      <div className="w-3 h-3 bg-blue-500 rounded-full mr-2"></div>
                      <span className="text-sm">Candidate</span>
                    </div>
                    <div className="flex items-center">
                      <div className="w-3 h-3 bg-gray-500 rounded-full mr-2"></div>
                      <span className="text-sm">Archived</span>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* Performance Metrics */}
            <Card>
              <CardHeader>
                <CardTitle>Performance Metrics</CardTitle>
                <CardDescription>Detailed metrics for active models</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {activeModels.map((model, index) => (
                    <div key={index} className="border rounded-lg p-4">
                      <h3 className="font-medium text-lg mb-3">{model.model_name}</h3>
                      <div className="grid grid-cols-2 gap-4">
                        <div className="bg-blue-50 p-3 rounded-lg">
                          <div className="text-sm text-blue-700">Precision</div>
                          <div className="text-2xl font-bold text-blue-900">
                            {model.metrics.precision.toFixed(3)}
                          </div>
                          <div className="flex items-center text-xs mt-1">
                            {model.metrics.precision > 0.9 ? 
                              <TrendingUp className="h-3 w-3 text-green-500 mr-1" /> : 
                              <Minus className="h-3 w-3 text-gray-500 mr-1" />
                            }
                            <span>Good</span>
                          </div>
                        </div>
                        
                        <div className="bg-green-50 p-3 rounded-lg">
                          <div className="text-sm text-green-700">Recall</div>
                          <div className="text-2xl font-bold text-green-900">
                            {model.metrics.recall.toFixed(3)}
                          </div>
                          <div className="flex items-center text-xs mt-1">
                            {model.metrics.recall > 0.85 ? 
                              <TrendingUp className="h-3 w-3 text-green-500 mr-1" /> : 
                              <TrendingDown className="h-3 w-3 text-red-500 mr-1" />
                            }
                            <span>{model.metrics.recall > 0.85 ? 'Excellent' : 'Needs improvement'}</span>
                          </div>
                        </div>
                        
                        <div className="bg-purple-50 p-3 rounded-lg">
                          <div className="text-sm text-purple-700">F1-Score</div>
                          <div className="text-2xl font-bold text-purple-900">
                            {model.metrics.f1_score.toFixed(3)}
                          </div>
                          <div className="flex items-center text-xs mt-1">
                            <TrendingUp className="h-3 w-3 text-green-500 mr-1" />
                            <span>Improving</span>
                          </div>
                        </div>
                        
                        <div className="bg-yellow-50 p-3 rounded-lg">
                          <div className="text-sm text-yellow-700">ROC-AUC</div>
                          <div className="text-2xl font-bold text-yellow-900">
                            {model.metrics.roc_auc.toFixed(3)}
                          </div>
                          <div className="flex items-center text-xs mt-1">
                            {model.metrics.roc_auc > 0.9 ? 
                              <TrendingUp className="h-3 w-3 text-green-500 mr-1" /> : 
                              <AlertTriangle className="h-3 w-3 text-yellow-500 mr-1" />
                            }
                            <span>{model.metrics.roc_auc > 0.9 ? 'Excellent' : 'Good'}</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

export default ModelTrainingDashboard;