import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Button } from '@/components/ui/button';
import { Sparkles, Brain, TrendingUp, AlertTriangle, CheckCircle, Info, MessageCircle, Filter, X, ChevronDown, ChevronUp, RefreshCw, Trash2, EyeOff, Share2, BarChart2, CalendarDays } from 'lucide-react';

// الترجمة
interface Translation {
  title: string;
  description: string;
  severityLow: string;
  severityMedium: string;
  severityHigh: string;
  severityCritical: string;
  typeDiagnosis: string;
  typeTrend: string;
  typeRisk: string;
  typeRecommendation: string;
  confidenceLabel: string;
  actionRequired: string;
  noInsights: string;
  filters: string;
  all: string;
  refresh: string;
  hide: string;
  delete: string;
  share: string;
  insightsByType: string;
  insightsBySeverity: string;
}

const translations: Record<'ar' | 'en', Translation> = {
  ar: {
    title: 'العنوان',
    description: 'الوصف',
    severityLow: 'منخفض',
    severityMedium: 'متوسط',
    severityHigh: 'عالي',
    severityCritical: 'حرج',
    typeDiagnosis: 'تشخيص',
    typeTrend: 'اتجاهات',
    typeRisk: 'مخاطر',
    typeRecommendation: 'توصيات',
    confidenceLabel: 'ثقة',
    actionRequired: 'إجراء مطلوب',
    noInsights: 'لا توجد رؤى متاحة حالياً',
    filters: 'الفلاتر',
    all: 'كلها',
    refresh: 'تحديث',
    hide: 'إخفاء',
    delete: 'حذف',
    share: 'مشاركة',
    insightsByType: 'رؤى حسب النوع',
    insightsBySeverity: 'رؤى حسب الشدة'
  },
  en: {
    title: 'Title',
    description: 'Description',
    severityLow: 'Low',
    severityMedium: 'Medium',
    severityHigh: 'High',
    severityCritical: 'Critical',
    typeDiagnosis: 'Diagnosis',
    typeTrend: 'Trends',
    typeRisk: 'Risks',
    typeRecommendation: 'Recommendations',
    confidenceLabel: 'Confidence',
    actionRequired: 'Action Required',
    noInsights: 'No insights available at the moment',
    filters: 'Filters',
    all: 'All',
    refresh: 'Refresh',
    hide: 'Hide',
    delete: 'Delete',
    share: 'Share',
    insightsByType: 'Insights by Type',
    insightsBySeverity: 'Insights by Severity'
  }
};

// نوع الرؤية
interface AIInsight {
  id: string;
  type: 'diagnosis' | 'trend' | 'risk' | 'recommendation';
  severity: 'low' | 'medium' | 'high' | 'critical';
  title: string;
  description: string;
  confidence: number;
  details: string[];
  actionRequired: boolean;
  timestamp?: string; // تاريخ الإنشاء
}

// نوع الخصائص
interface Props {
  insights: AIInsight[];
  isLoading?: boolean;
  onRefresh?: () => void;
  onDelete?: (id: string) => void;
  onShare?: (insight: AIInsight) => void;
  language?: 'ar' | 'en'; // لغة المستخدم
}

const AIInsightPanel: React.FC<Props> = ({ 
  insights, 
  isLoading = false, 
  onRefresh, 
  onDelete, 
  onShare, 
  language = 'ar' 
}) => {
  const t = translations[language];
  const [filterType, setFilterType] = useState<'all' | 'diagnosis' | 'trend' | 'risk' | 'recommendation'>('all');
  const [filterSeverity, setFilterSeverity] = useState<'all' | 'low' | 'medium' | 'high' | 'critical'>('all');
  const [showFilters, setShowFilters] = useState(false);
  const [hiddenInsights, setHiddenInsights] = useState<Set<string>>(new Set());
  const [selectedInsight, setSelectedInsight] = useState<AIInsight | null>(null);

  // تحويل النسبة إلى لون ونص
  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 90) return 'text-green-600 bg-green-50';
    if (confidence >= 75) return 'text-blue-600 bg-blue-50';
    if (confidence >= 60) return 'text-amber-600 bg-amber-50';
    return 'text-red-600 bg-red-50';
  };

  // أيقونة حسب النوع
  const getInsightIcon = (type: string) => {
    switch (type) {
      case 'diagnosis':
        return <Brain className="h-5 w-5 text-purple-600" />;
      case 'trend':
        return <TrendingUp className="h-5 w-5 text-blue-600" />;
      case 'risk':
        return <AlertTriangle className="h-5 w-5 text-amber-600" />;
      case 'recommendation':
        return <CheckCircle className="h-5 w-5 text-green-600" />;
      default:
        return <Info className="h-5 w-5 text-gray-600" />;
    }
  };

  // شارة الشدة
  const getSeverityBadge = (severity: string) => {
    const colors = {
      low: 'bg-green-100 text-green-800 border-green-200',
      medium: 'bg-amber-100 text-amber-800 border-amber-200',
      high: 'bg-orange-100 text-orange-800 border-orange-200',
      critical: 'bg-red-100 text-red-800 border-red-200'
    };
    
    const labels = {
      low: t.severityLow,
      medium: t.severityMedium,
      high: t.severityHigh,
      critical: t.severityCritical
    };

    return (
      <Badge className={`${colors[severity as keyof typeof colors]} border`}>
        {labels[severity as keyof typeof labels]}
      </Badge>
    );
  };

  // فلترة وترتيب الرؤى
  const filteredInsights = insights.filter(insight => {
    const matchesType = filterType === 'all' || insight.type === filterType;
    const matchesSeverity = filterSeverity === 'all' || insight.severity === filterSeverity;
    const isVisible = !hiddenInsights.has(insight.id);
    return matchesType && matchesSeverity && isVisible;
  });

  const sortedInsights = [...filteredInsights].sort((a, b) => {
    const severityOrder = { critical: 4, high: 3, medium: 2, low: 1 };
    return severityOrder[b.severity] - severityOrder[a.severity];
  });

  // عدادات
  const insightCounts = {
    diagnosis: insights.filter(i => i.type === 'diagnosis').length,
    trend: insights.filter(i => i.type === 'trend').length,
    risk: insights.filter(i => i.type === 'risk').length,
    recommendation: insights.filter(i => i.type === 'recommendation').length
  };

  const severityCounts = {
    low: insights.filter(i => i.severity === 'low').length,
    medium: insights.filter(i => i.severity === 'medium').length,
    high: insights.filter(i => i.severity === 'high').length,
    critical: insights.filter(i => i.severity === 'critical').length
  };

  // استخراج الوقت
  const formatDate = (timestamp: string | undefined) => {
    if (!timestamp) return '';
    const date = new Date(timestamp);
    return date.toLocaleString(language === 'ar' ? 'ar-SA' : 'en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  // عرض الرسوم البيانية (مثلاً باستخدام Chart.js أو Recharts)
  // هنا نستخدم محاكاة بسيطة
  const renderCharts = () => (
    <div className="mt-6 grid grid-cols-1 md:grid-cols-2 gap-6">
      {/* مخطط حسب النوع */}
      <div className="bg-white rounded-lg shadow p-4">
        <h4 className="font-medium mb-3">{t.insightsByType}</h4>
        <div className="space-y-2">
          <div className="flex justify-between items-center">
            <span className="text-sm text-gray-600">{t.typeDiagnosis}</span>
            <Badge variant="outline" className="text-xs px-2 py-1">{insightCounts.diagnosis}</Badge>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-sm text-gray-600">{t.typeTrend}</span>
            <Badge variant="outline" className="text-xs px-2 py-1">{insightCounts.trend}</Badge>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-sm text-gray-600">{t.typeRisk}</span>
            <Badge variant="outline" className="text-xs px-2 py-1">{insightCounts.risk}</Badge>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-sm text-gray-600">{t.typeRecommendation}</span>
            <Badge variant="outline" className="text-xs px-2 py-1">{insightCounts.recommendation}</Badge>
          </div>
        </div>
      </div>

      {/* مخطط حسب الشدة */}
      <div className="bg-white rounded-lg shadow p-4">
        <h4 className="font-medium mb-3">{t.insightsBySeverity}</h4>
        <div className="space-y-2">
          <div className="flex justify-between items-center">
            <span className="text-sm text-gray-600">{t.severityLow}</span>
            <Badge variant="outline" className="text-xs px-2 py-1">{severityCounts.low}</Badge>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-sm text-gray-600">{t.severityMedium}</span>
            <Badge variant="outline" className="text-xs px-2 py-1">{severityCounts.medium}</Badge>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-sm text-gray-600">{t.severityHigh}</span>
            <Badge variant="outline" className="text-xs px-2 py-1">{severityCounts.high}</Badge>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-sm text-gray-600">{t.severityCritical}</span>
            <Badge variant="outline" className="text-xs px-2 py-1">{severityCounts.critical}</Badge>
          </div>
        </div>
      </div>
    </div>
  );

  if (isLoading) {
    return (
      <Card className="border-purple-200">
        <CardHeader>
          <CardTitle className="flex items-center text-purple-800">
            <Sparkles className="h-5 w-5 mr-2 animate-pulse" />
            تحليل الذكاء الاصطناعي
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {[1, 2, 3].map((i) => (
              <div key={i} className="animate-pulse">
                <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
                <div className="h-3 bg-gray-200 rounded w-1/2"></div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  if (insights.length === 0) {
    return (
      <Card className="border-purple-200 shadow-lg">
        <CardHeader className="bg-gradient-to-r from-purple-50 to-blue-50">
          <CardTitle className="flex items-center justify-between text-purple-800">
            <div className="flex items-center">
              <Sparkles className="h-5 w-5 mr-2" />
              رؤى الذكاء الاصطناعي المتقدمة
            </div>
            <Badge className="bg-purple-100 text-purple-800">
              0 رؤية
            </Badge>
          </CardTitle>
        </CardHeader>
        <CardContent className="p-6 text-center">
          <div className="flex flex-col items-center py-8">
            <Info className="h-12 w-12 text-gray-400 mb-4" />
            <h3 className="text-lg font-medium text-gray-700 mb-2">{t.noInsights}</h3>
            <p className="text-gray-500 mb-6">
              لم يتم تحليل بياناتك بعد، أو لا توجد نتائج تستحق الاهتمام من قبل الذكاء الاصطناعي.
            </p>
            <Button variant="outline" onClick={onRefresh}>
              <RefreshCw className="h-4 w-4 mr-2" />
              {t.refresh}
            </Button>
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="border-purple-200 shadow-lg">
      <CardHeader className="bg-gradient-to-r from-purple-50 to-blue-50">
        <CardTitle className="flex items-center justify-between text-purple-800">
          <div className="flex items-center">
            <Sparkles className="h-5 w-5 mr-2" />
            رؤى الذكاء الاصطناعي المتقدمة
          </div>
          <Badge className="bg-purple-100 text-purple-800">
            {sortedInsights.length} من {insights.length} رؤية
          </Badge>
        </CardTitle>

        {/* زر الفلتر */}
        <div className="mt-3 flex items-center space-x-2 space-x-reverse">
          <Button 
            variant="ghost" 
            size="sm" 
            onClick={() => setShowFilters(!showFilters)}
            className="text-purple-700 hover:text-purple-900"
          >
            <Filter className="h-4 w-4 mr-1" />
            {showFilters ? t.hide : t.filters}
          </Button>

          {onRefresh && (
            <Button 
              variant="ghost" 
              size="sm" 
              onClick={onRefresh}
              className="text-blue-700 hover:text-blue-900"
            >
              <RefreshCw className="h-4 w-4 mr-1" />
              {t.refresh}
            </Button>
          )}
        </div>

        {/* الفلاتر */}
        {showFilters && (
          <div className="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">نوع الرؤية:</label>
              <div className="flex flex-wrap gap-2">
                <Button 
                  variant={filterType === 'all' ? 'default' : 'outline'} 
                  size="sm" 
                  onClick={() => setFilterType('all')}
                  className="text-xs"
                >
                  {t.all}
                </Button>
                <Button 
                  variant={filterType === 'diagnosis' ? 'default' : 'outline'} 
                  size="sm" 
                  onClick={() => setFilterType('diagnosis')}
                  className="text-xs"
                >
                  {t.typeDiagnosis}
                </Button>
                <Button 
                  variant={filterType === 'trend' ? 'default' : 'outline'} 
                  size="sm" 
                  onClick={() => setFilterType('trend')}
                  className="text-xs"
                >
                  {t.typeTrend}
                </Button>
                <Button 
                  variant={filterType === 'risk' ? 'default' : 'outline'} 
                  size="sm" 
                  onClick={() => setFilterType('risk')}
                  className="text-xs"
                >
                  {t.typeRisk}
                </Button>
                <Button 
                  variant={filterType === 'recommendation' ? 'default' : 'outline'} 
                  size="sm" 
                  onClick={() => setFilterType('recommendation')}
                  className="text-xs"
                >
                  {t.typeRecommendation}
                </Button>
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">الشدة:</label>
              <div className="flex flex-wrap gap-2">
                <Button 
                  variant={filterSeverity === 'all' ? 'default' : 'outline'} 
                  size="sm" 
                  onClick={() => setFilterSeverity('all')}
                  className="text-xs"
                >
                  {t.all}
                </Button>
                <Button 
                  variant={filterSeverity === 'low' ? 'default' : 'outline'} 
                  size="sm" 
                  onClick={() => setFilterSeverity('low')}
                  className="text-xs"
                >
                  {t.severityLow}
                </Button>
                <Button 
                  variant={filterSeverity === 'medium' ? 'default' : 'outline'} 
                  size="sm" 
                  onClick={() => setFilterSeverity('medium')}
                  className="text-xs"
                >
                  {t.severityMedium}
                </Button>
                <Button 
                  variant={filterSeverity === 'high' ? 'default' : 'outline'} 
                  size="sm" 
                  onClick={() => setFilterSeverity('high')}
                  className="text-xs"
                >
                  {t.severityHigh}
                </Button>
                <Button 
                  variant={filterSeverity === 'critical' ? 'default' : 'outline'} 
                  size="sm" 
                  onClick={() => setFilterSeverity('critical')}
                  className="text-xs"
                >
                  {t.severityCritical}
                </Button>
              </div>
            </div>
          </div>
        )}

        {/* مؤشرات الأداء (KPIs) */}
        <div className="mt-4 grid grid-cols-2 sm:grid-cols-4 gap-3 text-sm">
          <div className="bg-green-50 p-2 rounded border border-green-200">
            <div className="font-medium text-green-800">{t.typeDiagnosis}</div>
            <div className="text-green-600">{insightCounts.diagnosis}</div>
          </div>
          <div className="bg-blue-50 p-2 rounded border border-blue-200">
            <div className="font-medium text-blue-800">{t.typeTrend}</div>
            <div className="text-blue-600">{insightCounts.trend}</div>
          </div>
          <div className="bg-amber-50 p-2 rounded border border-amber-200">
            <div className="font-medium text-amber-800">{t.typeRisk}</div>
            <div className="text-amber-600">{insightCounts.risk}</div>
          </div>
          <div className="bg-green-50 p-2 rounded border border-green-200">
            <div className="font-medium text-green-800">{t.typeRecommendation}</div>
            <div className="text-green-600">{insightCounts.recommendation}</div>
          </div>
        </div>
      </CardHeader>

      <CardContent className="p-6">
        <div className="space-y-4">
          {sortedInsights.map((insight) => (
            <div
              key={insight.id}
              className={`border rounded-lg p-4 transition-all hover:shadow-md ${
                insight.actionRequired ? 'border-r-4 border-r-red-500 bg-red-50/30' : ''
              }`}
            >
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-center">
                  {getInsightIcon(insight.type)}
                  <h3 className="font-bold text-lg mr-2">{insight.title}</h3>
                </div>
                <div className="flex items-center space-x-2 space-x-reverse">
                  {getSeverityBadge(insight.severity)}
                  <div className={`px-2 py-1 rounded-full text-xs font-medium ${getConfidenceColor(insight.confidence)}`}>
                    {t.confidenceLabel} {insight.confidence}%
                  </div>
                </div>
              </div>
              
              <p className="text-gray-700 mb-3">{insight.description}</p>
              
              {insight.details.length > 0 && (
                <div className="bg-gray-50 rounded-md p-3 mb-3">
                  <h4 className="font-medium text-sm text-gray-800 mb-2">تفاصيل التحليل:</h4>
                  <ul className="space-y-1">
                    {insight.details.map((detail, index) => (
                      <li key={index} className="text-sm text-gray-600 flex items-start">
                        <div className="h-1.5 w-1.5 bg-purple-500 rounded-full mt-2 mr-2 flex-shrink-0"></div>
                        {detail}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              
              {insight.timestamp && (
                <div className="text-xs text-gray-500 mb-2 flex items-center">
                  <CalendarDays className="h-3 w-3 mr-1" />
                  {formatDate(insight.timestamp)}
                </div>
              )}
              
              {insight.actionRequired && (
                <Alert className="bg-amber-50 border-amber-200">
                  <AlertTriangle className="h-4 w-4 text-amber-600" />
                  <AlertDescription className="text-amber-800">
                    <strong>{t.actionRequired}:</strong> يُنصح بمراجعة الطبيب المختص لمتابعة هذه النتيجة.
                  </AlertDescription>
                </Alert>
              )}

              {/* أزرار التفاعل */}
              <div className="mt-3 flex items-center justify-end space-x-2 space-x-reverse">
                {onShare && (
                  <Button 
                    variant="ghost" 
                    size="icon" 
                    onClick={() => onShare(insight)}
                    title={t.share}
                  >
                    <Share2 className="h-4 w-4" />
                  </Button>
                )}
                <Button 
                  variant="ghost" 
                  size="icon" 
                  onClick={() => setHiddenInsights(prev => {
                    const newSet = new Set(prev);
                    if (newSet.has(insight.id)) {
                      newSet.delete(insight.id);
                    } else {
                      newSet.add(insight.id);
                    }
                    return newSet;
                  })}
                  title={hiddenInsights.has(insight.id) ? t.hide : 'إظهار'}
                >
                  {hiddenInsights.has(insight.id) ? <EyeOff className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
                </Button>
                {onDelete && (
                  <Button 
                    variant="ghost" 
                    size="icon" 
                    onClick={() => onDelete(insight.id)}
                    title={t.delete}
                  >
                    <Trash2 className="h-4 w-4 text-red-500" />
                  </Button>
                )}
              </div>
            </div>
          ))}
        </div>

        {/* الرسوم البيانية */}
        {renderCharts()}

        <div className="mt-6 p-4 bg-blue-50 rounded-lg border border-blue-200">
          <div className="flex items-center justify-between">
            <div>
              <h4 className="font-medium text-blue-900">تحليل مدعوم بالذكاء الاصطناعي</h4>
              <p className="text-sm text-blue-700">
                تم تحليل هذه النتائج باستخدام نماذج الذكاء الاصطناعي المتقدمة المدربة على ملايين الحالات الطبية
              </p>
            </div>
            <Button variant="outline" size="sm" className="text-blue-700 border-blue-300" asChild>
              <Link to="/ai-chat">
                <MessageCircle className="h-4 w-4 ml-1" />
                {t.share}
              </Link>
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

export default AIInsightPanel;