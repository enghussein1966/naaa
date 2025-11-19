import React from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { 
  Brain, 
  Zap, 
  TrendingUp, 
  Database, 
  Clock, 
  CheckCircle,
  AlertTriangle,
  BarChart3
} from 'lucide-react';
import ModelPredictionForm from '@/components/AI/ModelPredictionForm';

const ModelPredictionPage = () => {
  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-gray-900">AI Model Prediction</h1>
          <p className="text-gray-600">Use trained models to analyze medical data and get instant predictions</p>
        </div>

        {/* Stats Overview */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Active Models</CardTitle>
              <Brain className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">12</div>
              <p className="text-xs text-muted-foreground">Ready for predictions</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Avg. Response Time</CardTitle>
              <Zap className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">0.42s</div>
              <p className="text-xs text-muted-foreground">Model inference time</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Accuracy Rate</CardTitle>
              <CheckCircle className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">94.2%</div>
              <p className="text-xs text-muted-foreground">Average model accuracy</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Predictions Today</CardTitle>
              <TrendingUp className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">1,247</div>
              <p className="text-xs text-muted-foreground">+12% from yesterday</p>
            </CardContent>
          </Card>
        </div>

        {/* Main Content */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Prediction Form */}
          <div className="lg:col-span-2">
            <ModelPredictionForm />
          </div>

          {/* Information Panel */}
          <div className="space-y-6">
            {/* Model Information */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Database className="h-5 w-5 mr-2" />
                  Available Models
                </CardTitle>
                <CardDescription>
                  Select from our trained medical AI models
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="p-4 border rounded-lg">
                    <div className="flex justify-between">
                      <h3 className="font-medium">X-Ray Classifier</h3>
                      <Badge variant="default">92% Accurate</Badge>
                    </div>
                    <p className="text-sm text-gray-500 mt-1">
                      Analyzes chest X-rays for common conditions
                    </p>
                    <div className="flex items-center mt-2 text-xs text-gray-500">
                      <CheckCircle className="h-3 w-3 mr-1 text-green-500" />
                      <span>Active</span>
                    </div>
                  </div>

                  <div className="p-4 border rounded-lg">
                    <div className="flex justify-between">
                      <h3 className="font-medium">Blood Test Analyzer</h3>
                      <Badge variant="default">89% Accurate</Badge>
                    </div>
                    <p className="text-sm text-gray-500 mt-1">
                      Interprets blood test results and flags anomalies
                    </p>
                    <div className="flex items-center mt-2 text-xs text-gray-500">
                      <CheckCircle className="h-3 w-3 mr-1 text-green-500" />
                      <span>Active</span>
                    </div>
                  </div>

                  <div className="p-4 border rounded-lg">
                    <div className="flex justify-between">
                      <h3 className="font-medium">MRI Segmentation</h3>
                      <Badge variant="secondary">Training</Badge>
                    </div>
                    <p className="text-sm text-gray-500 mt-1">
                      Segments brain MRI scans for tumor detection
                    </p>
                    <div className="flex items-center mt-2 text-xs text-gray-500">
                      <Clock className="h-3 w-3 mr-1 text-yellow-500" />
                      <span>Coming soon</span>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Performance Metrics */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <BarChart3 className="h-5 w-5 mr-2" />
                  System Performance
                </CardTitle>
                <CardDescription>
                  Real-time system metrics
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex justify-between items-center">
                    <span className="text-sm">Model Cache Hit Rate</span>
                    <Badge variant="default">98.7%</Badge>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-sm">Average Latency</span>
                    <Badge variant="default">420ms</Badge>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-sm">System Uptime</span>
                    <Badge variant="default">99.9%</Badge>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-sm">Models Loaded</span>
                    <Badge variant="default">8/12</Badge>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Usage Guidelines */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <AlertTriangle className="h-5 w-5 mr-2" />
                  Usage Guidelines
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ul className="space-y-2 text-sm text-gray-600">
                  <li className="flex items-start">
                    <div className="h-5 w-5 rounded-full bg-blue-100 flex items-center justify-center mr-2 mt-0.5 flex-shrink-0">
                      <span className="text-blue-800 text-xs">1</span>
                    </div>
                    <span>Ensure input data is properly formatted and anonymized</span>
                  </li>
                  <li className="flex items-start">
                    <div className="h-5 w-5 rounded-full bg-blue-100 flex items-center justify-center mr-2 mt-0.5 flex-shrink-0">
                      <span className="text-blue-800 text-xs">2</span>
                    </div>
                    <span>Results are for reference only and require clinical validation</span>
                  </li>
                  <li className="flex items-start">
                    <div className="h-5 w-5 rounded-full bg-blue-100 flex items-center justify-center mr-2 mt-0.5 flex-shrink-0">
                      <span className="text-blue-800 text-xs">3</span>
                    </div>
                    <span>Report any unusual results to system administrators</span>
                  </li>
                </ul>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ModelPredictionPage;