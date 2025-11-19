
import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { 
  FileText, 
  BarChart3, 
  TrendingUp, 
  Brain,
  Activity,
  AlertCircle,
  Download,
  Share2,
  Heart
} from 'lucide-react';
import AIInsightPanel from '@/components/AI/AIInsightPanel';
import MedicalRecommendations from '@/components/AI/MedicalRecommendations';
import HealthProgressTracker from '@/components/AI/HealthProgressTracker';
import { useAIAnalysis } from '@/hooks/useAIAnalysis';

interface Props {
  showAIInsights: boolean;
  setShowAIInsights: (show: boolean) => void;
  comparisonMode: boolean;
}

const ResultsTabs: React.FC<Props> = ({ 
  showAIInsights, 
  setShowAIInsights, 
  comparisonMode 
}) => {
  const [activeTab, setActiveTab] = useState("overview");
  
  // استخدام hook التحليل بالذكاء الاصطناعي
  const { 
    insights, 
    recommendations, 
    healthMetrics, 
    isAnalyzing, 
    runAIAnalysis,
    markRecommendationCompleted 
  } = useAIAnalysis();

  // بيانات وهمية للنتائج
  const mockResults = {
    bloodSugar: { value: 110, unit: 'mg/dL', normal: '70-100', status: 'high' },
    cholesterol: { value: 185, unit: 'mg/dL', normal: '<200', status: 'normal' },
    hemoglobin: { value: 14.2, unit: 'g/dL', normal: '12-16', status: 'normal' },
    whiteBloodCells: { value: 7500, unit: '/μL', normal: '4000-11000', status: 'normal' }
  };

  return (
    <div className="space-y-6">
      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList className="grid w-full grid-cols-5">
          <TabsTrigger value="overview" className="flex items-center">
            <FileText className="h-4 w-4 mr-2" />
            نظرة عامة
          </TabsTrigger>
          <TabsTrigger value="detailed" className="flex items-center">
            <BarChart3 className="h-4 w-4 mr-2" />
            تفصيلي
          </TabsTrigger>
          <TabsTrigger value="trends" className="flex items-center">
            <TrendingUp className="h-4 w-4 mr-2" />
            الاتجاهات
          </TabsTrigger>
          <TabsTrigger value="ai-insights" className="flex items-center">
            <Brain className="h-4 w-4 mr-2" />
            رؤى الذكاء الاصطناعي
          </TabsTrigger>
          <TabsTrigger value="health-tracking" className="flex items-center">
            <Heart className="h-4 w-4 mr-2" />
            تتبع الصحة
          </TabsTrigger>
        </TabsList>

        <TabsContent value="overview" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center text-medical-blue">
                <Activity className="h-5 w-5 mr-2" />
                ملخص النتائج
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {Object.entries(mockResults).map(([key, result]) => (
                  <div key={key} className="border rounded-lg p-4">
                    <div className="flex items-center justify-between mb-2">
                      <h3 className="font-medium">{key === 'bloodSugar' ? 'سكر الدم' : 
                        key === 'cholesterol' ? 'الكوليسترول' : 
                        key === 'hemoglobin' ? 'الهيموجلوبين' : 'كريات الدم البيضاء'}</h3>
                      <Badge variant={result.status === 'normal' ? 'default' : 'destructive'}>
                        {result.status === 'normal' ? 'طبيعي' : 'مرتفع'}
                      </Badge>
                    </div>
                    <div className="text-2xl font-bold text-medical-blue mb-1">
                      {result.value} <span className="text-sm font-normal text-gray-500">{result.unit}</span>
                    </div>
                    <div className="text-sm text-gray-500">
                      المعدل الطبيعي: {result.normal}
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="detailed" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>التحليل التفصيلي</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="p-4 bg-blue-50 rounded-lg">
                  <h3 className="font-medium text-blue-900 mb-2">تحليل شامل للدم</h3>
                  <p className="text-blue-700 text-sm">
                    تم إجراء تحليل شامل يشمل جميع المؤشرات الحيوية والعناصر الغذائية المهمة.
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="trends" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <TrendingUp className="h-5 w-5 mr-2" />
                اتجاهات النتائج
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-center py-8">
                <TrendingUp className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-500">سيتم عرض اتجاهات النتائج عند توفر نتائج سابقة</p>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="ai-insights" className="space-y-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-bold">رؤى الذكاء الاصطناعي</h2>
            <Button 
              onClick={runAIAnalysis}
              disabled={isAnalyzing}
              className="bg-purple-600 hover:bg-purple-700"
            >
              {isAnalyzing ? 'جاري التحليل...' : 'تحليل جديد'}
            </Button>
          </div>
          
          <AIInsightPanel 
            insights={insights} 
            isLoading={isAnalyzing}
          />
          
          <MedicalRecommendations 
            recommendations={recommendations}
            onMarkCompleted={markRecommendationCompleted}
          />
        </TabsContent>

        <TabsContent value="health-tracking" className="space-y-6">
          <HealthProgressTracker 
            metrics={healthMetrics}
            timeRange="30d"
          />
        </TabsContent>
      </Tabs>

      <div className="flex items-center justify-between bg-gray-50 p-4 rounded-lg">
        <div className="flex items-center space-x-4 space-x-reverse">
          <Button variant="outline" size="sm">
            <Download className="h-4 w-4 mr-2" />
            تحميل PDF
          </Button>
          <Button variant="outline" size="sm">
            <Share2 className="h-4 w-4 mr-2" />
            مشاركة
          </Button>
        </div>
        <div className="flex items-center text-sm text-gray-500">
          <AlertCircle className="h-4 w-4 mr-1" />
          هذه النتائج لأغراض المعاينة فقط
        </div>
      </div>
    </div>
  );
};

export default ResultsTabs;
