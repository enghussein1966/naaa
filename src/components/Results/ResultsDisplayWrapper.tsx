
import React from 'react';
import ResultsDisplay from './ResultsDisplay';
import { History, Sparkles, TrendingUp, Activity, AlertCircle } from 'lucide-react';
import { Card, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';

interface ResultsDisplayWrapperProps {
  showAIInsights: boolean;
  comparisonMode: boolean;
}

const ResultsDisplayWrapper: React.FC<ResultsDisplayWrapperProps> = ({ 
  showAIInsights, 
  comparisonMode 
}) => {
  return (
    <div className="space-y-6">
      {/* Status Indicators */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {showAIInsights && (
          <Card className="border-l-4 border-l-purple-500 bg-gradient-to-r from-purple-50 to-purple-100">
            <CardContent className="p-4">
              <div className="flex items-center space-x-2 space-x-reverse">
                <Sparkles className="h-5 w-5 text-purple-600" />
                <div>
                  <h3 className="font-semibold text-purple-800">تحليل الذكاء الاصطناعي</h3>
                  <p className="text-sm text-purple-700">مُفعل ونشط</p>
                </div>
                <Badge className="bg-purple-600 text-white">AI</Badge>
              </div>
            </CardContent>
          </Card>
        )}
        
        {comparisonMode && (
          <Card className="border-l-4 border-l-blue-500 bg-gradient-to-r from-blue-50 to-blue-100">
            <CardContent className="p-4">
              <div className="flex items-center space-x-2 space-x-reverse">
                <History className="h-5 w-5 text-blue-600" />
                <div>
                  <h3 className="font-semibold text-blue-800">وضع المقارنة</h3>
                  <p className="text-sm text-blue-700">مقارنة مع النتائج السابقة</p>
                </div>
                <Badge variant="outline" className="border-blue-600 text-blue-600">مقارنة</Badge>
              </div>
            </CardContent>
          </Card>
        )}
        
        <Card className="border-l-4 border-l-green-500 bg-gradient-to-r from-green-50 to-green-100">
          <CardContent className="p-4">
            <div className="flex items-center space-x-2 space-x-reverse">
              <Activity className="h-5 w-5 text-green-600" />
              <div>
                <h3 className="font-semibold text-green-800">حالة التحليل</h3>
                <p className="text-sm text-green-700">مكتمل ومعتمد</p>
              </div>
              <Badge className="bg-green-600 text-white">✓</Badge>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Enhanced Display with Additional Info */}
      <div className="results-display-wrapper rounded-lg overflow-hidden">
        {showAIInsights && (
          <Card className="mb-4 border-purple-200 bg-gradient-to-r from-purple-50 via-white to-purple-50">
            <CardContent className="p-6">
              <div className="flex items-start space-x-3 space-x-reverse">
                <div className="p-2 bg-purple-100 rounded-lg">
                  <Sparkles className="h-6 w-6 text-purple-600" />
                </div>
                <div className="flex-1">
                  <h3 className="font-bold text-purple-800 mb-2 flex items-center">
                    تحليل الذكاء الاصطناعي المتقدم
                    <Badge className="mr-2 bg-purple-600 text-white">AI Pro</Badge>
                  </h3>
                  <p className="text-sm text-purple-700 mb-3">
                    تم تحليل النتائج باستخدام خوارزميات الذكاء الاصطناعي المتقدمة والتعلم الآلي. 
                    النتائج مُرفقة بتوصيات طبية ذكية ورؤى تحليلية معمقة.
                  </p>
                  <div className="flex items-center space-x-4 space-x-reverse text-xs text-purple-600">
                    <div className="flex items-center space-x-1 space-x-reverse">
                      <TrendingUp className="h-3 w-3" />
                      <span>تحليل الاتجاهات</span>
                    </div>
                    <div className="flex items-center space-x-1 space-x-reverse">
                      <AlertCircle className="h-3 w-3" />
                      <span>تنبيهات ذكية</span>
                    </div>
                    <div className="flex items-center space-x-1 space-x-reverse">
                      <Activity className="h-3 w-3" />
                      <span>مراقبة صحية</span>
                    </div>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        )}
        
        {comparisonMode && (
          <Card className="mb-4 border-blue-200 bg-gradient-to-r from-blue-50 via-white to-blue-50">
            <CardContent className="p-6">
              <div className="flex items-start space-x-3 space-x-reverse">
                <div className="p-2 bg-blue-100 rounded-lg">
                  <History className="h-6 w-6 text-blue-600" />
                </div>
                <div className="flex-1">
                  <h3 className="font-bold text-blue-800 mb-2 flex items-center">
                    تحليل مقارن متقدم
                    <Badge variant="outline" className="mr-2 border-blue-600 text-blue-600">تحليل مقارن</Badge>
                  </h3>
                  <p className="text-sm text-blue-700 mb-3">
                    يتم الآن عرض نتائج المقارنة التفصيلية بين التحاليل المختلفة. 
                    يمكنك رؤية التغييرات والتحسينات عبر الزمن مع تحليل الاتجاهات.
                  </p>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-xs">
                    <div className="text-center p-2 bg-blue-100 rounded">
                      <div className="font-semibold text-blue-800">التحليل الحالي</div>
                      <div className="text-blue-600">19 يوليو 2024</div>
                    </div>
                    <div className="text-center p-2 bg-gray-100 rounded">
                      <div className="font-semibold text-gray-800">التحليل السابق</div>
                      <div className="text-gray-600">18 يوليو 2024</div>
                    </div>
                    <div className="text-center p-2 bg-green-100 rounded">
                      <div className="font-semibold text-green-800">التحسن</div>
                      <div className="text-green-600">+15%</div>
                    </div>
                    <div className="text-center p-2 bg-orange-100 rounded">
                      <div className="font-semibold text-orange-800">يحتاج متابعة</div>
                      <div className="text-orange-600">2 مؤشر</div>
                    </div>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        )}
        
        <ResultsDisplay />
      </div>
    </div>
  );
};

export default ResultsDisplayWrapper;
