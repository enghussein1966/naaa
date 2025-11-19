
import React from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertTitle, AlertDescription } from '@/components/ui/alert';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { InfoIcon, AlertTriangle, AlertCircle } from 'lucide-react';
import HealthMetricCard from './HealthMetricCard';

interface TestResult {
  id: string;
  patientName: string;
  testType: string;
  timestamp: string;
  status: string;
  diagnosisLevel: 'normal' | 'attention' | 'critical';
  metrics: {
    name: string;
    value: number;
    unit: string;
    normalRange: { min: number; max: number };
    description: string;
    severity: 'normal' | 'warning' | 'critical';
  }[];
  diagnosis: {
    condition: string;
    probability: number;
    details: string;
    recommendations: string[];
  }[];
}

const mockResult: TestResult = {
  id: "TST123456",
  patientName: "أحمد محمد",
  testType: "تحليل دم شامل",
  timestamp: "2025-04-18T10:30:00",
  status: "مكتمل",
  diagnosisLevel: "attention",
  metrics: [
    {
      name: "هيموغلوبين",
      value: 10.5,
      unit: "g/dL",
      normalRange: { min: 14, max: 18 },
      description: "بروتين في خلايا الدم الحمراء يحمل الأكسجين",
      severity: "warning"
    },
    {
      name: "كريات الدم البيضاء",
      value: 11000,
      unit: "/µL",
      normalRange: { min: 4500, max: 11000 },
      description: "خلايا تساعد الجسم في مكافحة العدوى",
      severity: "normal"
    },
    {
      name: "الصفائح الدموية",
      value: 140000,
      unit: "/µL",
      normalRange: { min: 150000, max: 450000 },
      description: "خلايا تساعد في تجلط الدم",
      severity: "warning"
    },
    {
      name: "الجلوكوز",
      value: 160,
      unit: "mg/dL",
      normalRange: { min: 70, max: 100 },
      description: "مستوى السكر في الدم",
      severity: "critical"
    }
  ],
  diagnosis: [
    {
      condition: "فقر الدم (Anemia)",
      probability: 85,
      details: "انخفاض مستوى الهيموغلوبين يشير إلى فقر الدم، ممكن أن يكون بسبب نقص الحديد",
      recommendations: [
        "زيادة تناول الأطعمة الغنية بالحديد مثل اللحوم الحمراء والسبانخ",
        "قد يكون هناك حاجة لمكملات الحديد، يرجى استشارة الطبيب",
        "إجراء فحص إضافي لتحديد سبب فقر الدم"
      ]
    },
    {
      condition: "سكري من النوع الثاني (Type 2 Diabetes)",
      probability: 75,
      details: "ارتفاع مستوى السكر في الدم يشير إلى احتمالية الإصابة بمرض السكري",
      recommendations: [
        "تقليل تناول السكريات والكربوهيدرات المكررة",
        "زيادة النشاط البدني",
        "مراجعة أخصائي السكري لوضع خطة علاجية مناسبة"
      ]
    }
  ]
};

const ResultsDisplay: React.FC = () => {
  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return new Intl.DateTimeFormat('ar-IQ', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    }).format(date);
  };
  
  const getDiagnosisIcon = (level: string) => {
    switch (level) {
      case 'critical':
        return <AlertCircle className="h-5 w-5 text-medical-red" />;
      case 'attention':
        return <AlertTriangle className="h-5 w-5 text-medical-amber" />;
      default:
        return <InfoIcon className="h-5 w-5 text-medical-green" />;
    }
  };
  
  const getDiagnosisBadge = (level: string) => {
    switch (level) {
      case 'critical':
        return <Badge variant="destructive">حالة حرجة</Badge>;
      case 'attention':
        return <Badge className="bg-medical-amber">تحتاج انتباه</Badge>;
      default:
        return <Badge className="bg-medical-green">طبيعي</Badge>;
    }
  };

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader className="pb-3">
          <div className="flex justify-between items-start">
            <div>
              <CardTitle className="text-2xl">نتيجة التحليل</CardTitle>
              <CardDescription>
                رقم التحليل: {mockResult.id} | تم التحليل في {formatDate(mockResult.timestamp)}
              </CardDescription>
            </div>
            {getDiagnosisBadge(mockResult.diagnosisLevel)}
          </div>
        </CardHeader>
        
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
            <div className="space-y-1">
              <p className="text-sm text-gray-500">اسم المريض</p>
              <p className="font-medium">{mockResult.patientName}</p>
            </div>
            <div className="space-y-1">
              <p className="text-sm text-gray-500">نوع التحليل</p>
              <p className="font-medium">{mockResult.testType}</p>
            </div>
          </div>
          
          <Tabs defaultValue="metrics">
            <TabsList className="grid grid-cols-3 mb-6">
              <TabsTrigger value="metrics">المؤشرات الصحية</TabsTrigger>
              <TabsTrigger value="diagnosis">التشخيص</TabsTrigger>
              <TabsTrigger value="recommendations">التوصيات</TabsTrigger>
            </TabsList>
            
            <TabsContent value="metrics">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {mockResult.metrics.map((metric, index) => (
                  <HealthMetricCard
                    key={index}
                    name={metric.name}
                    value={metric.value}
                    unit={metric.unit}
                    normalRange={metric.normalRange}
                    description={metric.description}
                    severity={metric.severity}
                  />
                ))}
              </div>
            </TabsContent>
            
            <TabsContent value="diagnosis">
              <div className="space-y-4">
                {mockResult.diagnosis.map((item, index) => (
                  <Card key={index}>
                    <CardContent className="pt-6">
                      <div className="flex justify-between items-center mb-4">
                        <h3 className="font-bold text-lg">{item.condition}</h3>
                        <Badge variant="outline" className="bg-gray-100">
                          احتمالية {item.probability}%
                        </Badge>
                      </div>
                      
                      <p className="text-gray-700 mb-4">{item.details}</p>
                      
                      <div className="bg-blue-50 p-4 rounded-md">
                        <div className="flex items-center mb-2">
                          <InfoIcon className="h-4 w-4 text-medical-blue ml-2" />
                          <h4 className="font-medium text-medical-blue">ملاحظات تشخيصية</h4>
                        </div>
                        <p className="text-sm text-gray-700">
                          تم تحديد هذا التشخيص بناءً على تحليل القيم المقاسة ومقارنتها بالنطاقات الطبيعية. 
                          يرجى مراجعة الطبيب المختص لتأكيد التشخيص ووضع الخطة العلاجية المناسبة.
                        </p>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </TabsContent>
            
            <TabsContent value="recommendations">
              <div className="space-y-4">
                {mockResult.diagnosis.map((item, index) => (
                  <Card key={index}>
                    <CardContent className="pt-6">
                      <h3 className="font-bold text-lg mb-4">توصيات لـ {item.condition}</h3>
                      
                      <ul className="space-y-2">
                        {item.recommendations.map((rec, recIndex) => (
                          <li key={recIndex} className="flex items-start">
                            <div className="h-5 w-5 bg-medical-blue rounded-full flex-shrink-0 flex items-center justify-center text-white text-xs mr-3 mt-0.5">
                              {recIndex + 1}
                            </div>
                            <span>{rec}</span>
                          </li>
                        ))}
                      </ul>
                    </CardContent>
                  </Card>
                ))}
                
                <Alert className="bg-amber-50 border-medical-amber">
                  <AlertTriangle className="h-4 w-4 text-medical-amber" />
                  <AlertTitle className="text-medical-amber">تنبيه هام</AlertTitle>
                  <AlertDescription>
                    هذه التوصيات إرشادية فقط وليست بديلاً عن استشارة الطبيب. يرجى مراجعة مقدم الرعاية الصحية الخاص بك للحصول على المشورة الطبية المخصصة.
                  </AlertDescription>
                </Alert>
              </div>
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>
    </div>
  );
};

export default ResultsDisplay;
