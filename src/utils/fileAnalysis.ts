// Utility functions for AI file analysis

export interface FileAnalysisResult {
  id: string;
  fileName: string;
  fileType: string;
  fileSize: number;
  analysisSummary: string;
  detailedFindings: string[];
  recommendations: string[];
  confidence: number;
  processingTime: number;
  timestamp: Date;
}

/**
 * Analyze a file and return detailed results
 */
export const analyzeFile = async (file: File): Promise<FileAnalysisResult> => {
  // Simulate file analysis with a delay
  return new Promise((resolve) => {
    setTimeout(() => {
      const analysisResult: FileAnalysisResult = {
        id: `analysis-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
        fileName: file.name,
        fileType: file.type,
        fileSize: file.size,
        analysisSummary: generateAnalysisSummary(file),
        detailedFindings: generateDetailedFindings(file),
        recommendations: generateRecommendations(file),
        confidence: Math.floor(Math.random() * 40) + 60, // Random confidence between 60-100%
        processingTime: Math.floor(Math.random() * 2000) + 1000, // Random time between 1-3 seconds
        timestamp: new Date()
      };
      
      resolve(analysisResult);
    }, 1500);
  });
};

/**
 * Generate analysis summary based on file type
 */
const generateAnalysisSummary = (file: File): string => {
  if (file.type.startsWith('image/')) {
    return 'تحليل الصورة الطبية أظهر نتائج طبيعية في الغالب مع بعض الملاحظات البسيطة.';
  } else if (file.type.startsWith('video/')) {
    return 'تحليل الفيديو الطبي يُظهر حركة طبيعية مع بعض التوصيات لتحسين الأداء.';
  } else if (file.type.startsWith('audio/')) {
    return 'تحليل التسجيل الصوتي يُظهر نبرة صوت طبيعية مع اقتراحات لتحسين التواصل.';
  } else if (file.name.toLowerCase().includes('blood') || file.name.toLowerCase().includes('sugar')) {
    return 'تحليل تقرير السكر في الدم يُظهر قراءة طبيعية ضمن النطاق المقبول.';
  } else if (file.name.toLowerCase().includes('cholesterol')) {
    return 'تحليل تقرير الكوليسترول يُظهر مستويات مقبولة مع توصيات غذائية.';
  } else {
    return 'تحليل الملف الطبي يُظهر نتائج إيجابية مع بعض الملاحظات المهمة.';
  }
};

/**
 * Generate detailed findings based on file type
 */
const generateDetailedFindings = (file: File): string[] => {
  if (file.type.startsWith('image/')) {
    return [
      'التصوير الشعاعي لا يُظهر أي كسور أو تشوهات في المنطقة المفحوصة',
      'كثافة العظام ضمن النطاق الطبيعي',
      'لا توجد إشارات على التهابات أو ورم خبيث',
      'الأنسجة المحيطة سليمة ولا تُظهر أي تغيرات غير طبيعية',
      'الزوايا والمحاذات في موقعها الطبيعي'
    ];
  } else if (file.type.startsWith('video/')) {
    return [
      'حركة المفاصل طبيعية خلال كامل فترة التسجيل',
      'لا توجد تقلبات مفاجئة في الحركة',
      'التنسيق بين العضلات والمفاصل يبدو جيداً',
      'السرعة والدقة في الأداء ضمن المعدل الطبيعي',
      'لا توجد علامات على الألم أو عدم الراحة'
    ];
  } else if (file.type.startsWith('audio/')) {
    return [
      'نبرة الصوت مستقرة وواضحة',
      'لا توجد اضطرابات في النطق أو الوضوح',
      'الإيقاع والتناغم في الكلام طبيعي',
      'الصوت لا يُظهر علامات التوتر أو القلق',
      'القدرة على التعبير عن المشاعر بشكل مناسب'
    ];
  } else if (file.name.toLowerCase().includes('blood') || file.name.toLowerCase().includes('sugar')) {
    return [
      'مستوى السكر في الدم: 95 mg/dL (طبيعي)',
      'مستوى الأنسولين: 12 μIU/mL (طبيعي)',
      'HbA1c: 5.2% (ممتاز)',
      'لا توجد علامات على مقاومة الأنسولين',
      'القراءة متوافقة مع نظام غذائي صحي'
    ];
  } else if (file.name.toLowerCase().includes('cholesterol')) {
    return [
      'الكوليسترول الإجمالي: 180 mg/dL (طبيعي)',
      'LDL (الكوليسترول السيء): 100 mg/dL (طبيعي)',
      'HDL (الكوليسترول الجيد): 60 mg/dL (ممتاز)',
      'Triglycerides: 120 mg/dL (طبيعي)',
      'نسبة الكوليسترول إلى HDL: 3.0 (مثالية)'
    ];
  } else {
    return [
      'المحتوى العام للملف لا يُظهر أي مؤشرات خطر',
      'جميع القيم المُسجلة ضمن النطاق الطبيعي',
      'لا توجد تناقضات في البيانات المقدمة',
      'التنسيق العام للملف مناسب وسهل القراءة',
      'البيانات مكتملة ولا توجد فراغات معلوماتية'
    ];
  }
};

/**
 * Generate recommendations based on file type
 */
const generateRecommendations = (file: File): string[] => {
  if (file.type.startsWith('image/')) {
    return [
      'استمر في إجراء الفحوصات الدورية كل 6 أشهر',
      'احرص على تناول كميات كافية من الكالسيوم وفيتامين D',
      'ممارسة تمارين تقوية العضلات 3 مرات في الأسبوع',
      'تجنب الأنشطة التي قد تؤدي إلى إصابات',
      'استشر طبيبك إذا ظهرت أي ألم جديد'
    ];
  } else if (file.type.startsWith('video/')) {
    return [
      'متابعة برنامج العلاج الطبيعي كما هو مخطط',
      'زيادة مدة التمارين الت渐进ية تدريجياً',
      'التركيز على تمارين التوازن والاستقرار',
      'تسجيل أي تغييرات في الأداء أو الشعور بالألم',
      'الجلوس بشكل صحيح لتجنب الضغط على المفاصل'
    ];
  } else if (file.type.startsWith('audio/')) {
    return [
      'ممارسة تمارين التنفس العميق يومياً',
      'التحدث ببطء ووضوح أكبر عند الحاجة',
      'استخدام تقنيات الاسترخاء لتقليل التوتر',
      'التفاعل مع الآخرين بشكل إيجابي',
      'طلب المساعدة إذا كانت هناك صعوبة في التواصل'
    ];
  } else if (file.name.toLowerCase().includes('blood') || file.name.toLowerCase().includes('sugar')) {
    return [
      'الاستمرار في النظام الغذائي المتوازن',
      'ممارسة الرياضة بانتظام (30 دقيقة يومياً)',
      'مراقبة مستوى السكر في الدم أسبوعياً',
      'تجنب تناول السكريات المضافة',
      'التأكد من تناول الألياف الغذائية بكميات كافية'
    ];
  } else if (file.name.toLowerCase().includes('cholesterol')) {
    return [
      'تقليل تناول الدهون المشبعة والكوليسترول',
      'زيادة تناول الأسماك الدهنية مثل السلمون',
      'ممارسة التمارين الهوائية 5 مرات في الأسبوع',
      'الحفاظ على وزن صحي',
      'تناول الأطعمة الغنية بالألياف مثل الشوفان'
    ];
  } else {
    return [
      'مراجعة البيانات مع الطبيب المعالج للحصول على تفسير شامل',
      'متابعة الفحوصات الدورية حسب توصيات الطبيب',
      'الالتزام بالنظام العلاجي المحدد',
      'الإبلاغ عن أي تغييرات في الحالة الصحية',
      'الاحتفاظ بنسخة من هذا التحليل للمراجعات المستقبلية'
    ];
  }
};

/**
 * Format file size for display
 */
export const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 Bytes';
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
};

/**
 * Get file type icon based on file type
 */
export const getFileTypeIcon = (fileType: string): string => {
  if (fileType.startsWith('image/')) {
    return '🖼️';
  } else if (fileType.startsWith('video/')) {
    return '🎬';
  } else if (fileType.startsWith('audio/')) {
    return '🎵';
  } else if (fileType.includes('pdf')) {
    return '📄';
  } else if (fileType.includes('text') || fileType.includes('txt')) {
    return '📝';
  } else {
    return '📁';
  }
};