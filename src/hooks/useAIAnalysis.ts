
import { useState, useEffect } from 'react';
import { toast } from 'sonner';
import { useNotificationContext } from '@/components/Notifications/NotificationProvider';

interface AIInsight {
  id: string;
  type: 'diagnosis' | 'trend' | 'risk' | 'recommendation';
  severity: 'low' | 'medium' | 'high' | 'critical';
  title: string;
  description: string;
  confidence: number;
  details: string[];
  actionRequired: boolean;
}

interface Recommendation {
  id: string;
  category: 'lifestyle' | 'diet' | 'exercise' | 'medication' | 'followup';
  priority: 'low' | 'medium' | 'high' | 'urgent';
  title: string;
  description: string;
  timeline: string;
  completed: boolean;
  dueDate?: string;
}

interface HealthMetric {
  id: string;
  name: string;
  currentValue: number;
  targetValue: number;
  unit: string;
  trend: 'up' | 'down' | 'stable';
  changePercent: number;
  history: { date: string; value: number }[];
  category: 'vital' | 'lab' | 'lifestyle';
}

export const useAIAnalysis = () => {
  const [insights, setInsights] = useState<AIInsight[]>([]);
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
  const [healthMetrics, setHealthMetrics] = useState<HealthMetric[]>([]);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const { showInfo, showWarning, showSuccess } = useNotificationContext();

  // Mock data generation for demonstration
  const generateMockInsights = (): AIInsight[] => [
    {
      id: '1',
      type: 'diagnosis',
      severity: 'medium',
      title: 'احتمالية فقر الدم',
      description: 'تشير النتائج إلى انخفاض في مستوى الهيموغلوبين مما قد يدل على فقر الدم الناتج عن نقص الحديد',
      confidence: 87,
      details: [
        'مستوى الهيموغلوبين أقل من المعدل الطبيعي (10.5 g/dL)',
        'انخفاض في حجم كريات الدم الحمراء',
        'أعراض الإرهاق والضعف العام متوافقة مع التشخيص'
      ],
      actionRequired: true
    },
    {
      id: '2',
      type: 'risk',
      severity: 'high',
      title: 'خطر الإصابة بمرض السكري',
      description: 'مستوى السكر في الدم مرتفع ويتطلب متابعة دقيقة لتجنب تطور مرض السكري من النوع الثاني',
      confidence: 92,
      details: [
        'مستوى الجلوكوز الصائم 160 mg/dL (الطبيعي < 100)',
        'مؤشر كتلة الجسم في النطاق العالي',
        'تاريخ عائلي للإصابة بمرض السكري'
      ],
      actionRequired: true
    },
    {
      id: '3',
      type: 'trend',
      severity: 'low',
      title: 'تحسن في مستوى الكوليسترول',
      description: 'يظهر تحسن تدريجي في مستوى الكوليسترول مقارنة بالفحوصات السابقة',
      confidence: 76,
      details: [
        'انخفاض الكوليسترول الضار بنسبة 12%',
        'زيادة طفيفة في الكوليسترول المفيد',
        'استجابة إيجابية للنظام الغذائي المتبع'
      ],
      actionRequired: false
    }
  ];

  const generateMockRecommendations = (): Recommendation[] => [
    {
      id: '1',
      category: 'diet',
      priority: 'high',
      title: 'زيادة تناول الأطعمة الغنية بالحديد',
      description: 'ينصح بتناول اللحوم الحمراء، السبانخ، والعدس لتحسين مستوى الحديد في الدم',
      timeline: '2-4 أسابيع',
      completed: false,
      dueDate: '2025-07-15'
    },
    {
      id: '2',
      category: 'followup',
      priority: 'urgent',
      title: 'مراجعة أخصائي السكري',
      description: 'ضرورة مراجعة طبيب متخصص في السكري لوضع خطة علاجية مناسبة',
      timeline: 'خلال أسبوع',
      completed: false,
      dueDate: '2025-07-05'
    },
    {
      id: '3',
      category: 'exercise',
      priority: 'medium',
      title: 'ممارسة الرياضة بانتظام',
      description: 'المشي لمدة 30 دقيقة يومياً أو ممارسة أي نشاط بدني معتدل',
      timeline: 'يومياً',
      completed: false
    },
    {
      id: '4',
      category: 'medication',
      priority: 'medium',
      title: 'مكملات الحديد',
      description: 'قد تحتاج لتناول مكملات الحديد حسب توصية الطبيب',
      timeline: '1-3 أشهر',
      completed: true
    }
  ];

  const generateMockHealthMetrics = (): HealthMetric[] => [
    {
      id: '1',
      name: 'الهيموغلوبين',
      currentValue: 10.5,
      targetValue: 15,
      unit: 'g/dL',
      trend: 'down',
      changePercent: -8,
      category: 'lab',
      history: [
        { date: '2025-01-01', value: 12.1 },
        { date: '2025-02-01', value: 11.8 },
        { date: '2025-03-01', value: 11.2 },
        { date: '2025-04-01', value: 10.9 },
        { date: '2025-05-01', value: 10.5 }
      ]
    },
    {
      id: '2',
      name: 'الجلوكوز',
      currentValue: 160,
      targetValue: 100,
      unit: 'mg/dL',
      trend: 'up',
      changePercent: 15,
      category: 'lab',
      history: [
        { date: '2025-01-01', value: 105 },
        { date: '2025-02-01', value: 120 },
        { date: '2025-03-01', value: 135 },
        { date: '2025-04-01', value: 150 },
        { date: '2025-05-01', value: 160 }
      ]
    },
    {
      id: '3',
      name: 'ضغط الدم الانقباضي',
      currentValue: 128,
      targetValue: 120,
      unit: 'mmHg',
      trend: 'stable',
      changePercent: 2,
      category: 'vital',
      history: [
        { date: '2025-01-01', value: 125 },
        { date: '2025-02-01', value: 127 },
        { date: '2025-03-01', value: 129 },
        { date: '2025-04-01', value: 126 },
        { date: '2025-05-01', value: 128 }
      ]
    }
  ];

  const runAIAnalysis = async () => {
    setIsAnalyzing(true);
    showInfo('جاري التحليل', 'يتم الآن تحليل النتائج باستخدام الذكاء الاصطناعي المتقدم...');
    
    // Simulate AI analysis time
    setTimeout(() => {
      const newInsights = generateMockInsights();
      const newRecommendations = generateMockRecommendations();
      const newHealthMetrics = generateMockHealthMetrics();
      
      setInsights(newInsights);
      setRecommendations(newRecommendations);
      setHealthMetrics(newHealthMetrics);
      setIsAnalyzing(false);
      
      // Check for urgent recommendations
      const urgentRecs = newRecommendations.filter(r => r.priority === 'urgent');
      if (urgentRecs.length > 0) {
        showWarning('تنبيه طبي', `لديك ${urgentRecs.length} توصية عاجلة تحتاج انتباه فوري`);
      }
      
      showSuccess('اكتمل التحليل', 'تم تحليل النتائج بنجاح وإنشاء التوصيات الطبية');
    }, 3000);
  };

  const markRecommendationCompleted = (id: string) => {
    setRecommendations(prev => 
      prev.map(rec => 
        rec.id === id ? { ...rec, completed: true } : rec
      )
    );
    showSuccess('تم التحديث', 'تم تحديد التوصية كمنجزة');
  };

  useEffect(() => {
    // Auto-run analysis on component mount
    runAIAnalysis();
  }, []);

  return {
    insights,
    recommendations,
    healthMetrics,
    isAnalyzing,
    runAIAnalysis,
    markRecommendationCompleted
  };
};
