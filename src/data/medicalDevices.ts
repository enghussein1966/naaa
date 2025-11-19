// Medical devices data for integration with AI Chat

export interface MedicalDevice {
  id: string;
  name: string;
  type: 'microscope' | 'imaging' | 'lab_equipment' | 'sensor' | 'respiratory' | 'other';
  description: string;
  icon: string;
  status: 'available' | 'connected' | 'busy' | 'offline';
  capabilities: string[];
  connectionType: 'usb' | 'bluetooth' | 'wifi' | 'serial' | 'network';
  lastConnected?: Date;
}

export const medicalDevices: MedicalDevice[] = [
  {
    id: 'micro-001',
    name: 'المجهر الرقمي عالي الدقة',
    type: 'microscope',
    description: 'مجهر رقمي بدقة 4K لفحص العينات المخبرية',
    icon: '🔬',
    status: 'available',
    capabilities: ['التصوير عالي الدقة', 'التكبير المتعدد', 'تحليل الأنسجة'],
    connectionType: 'usb'
  },
  {
    id: 'img-001',
    name: 'جهاز الأشعة السينية الرقمية',
    type: 'imaging',
    description: 'جهاز تصوير الأشعة السينية بدقة عالية للتشخيص الطبي',
    icon: '-rays',
    status: 'available',
    capabilities: ['التصوير السيني', 'معالجة الصور', 'قياس الكثافة'],
    connectionType: 'network'
  },
  {
    id: 'lab-001',
    name: 'جهاز تحليل الدم الآلي',
    type: 'lab_equipment',
    description: 'جهاز تحليل الدم الشامل مع قراءة النتائج تلقائياً',
    icon: '💉',
    status: 'available',
    capabilities: ['تحليل CBC', 'قياس الخلايا', 'تتبع المؤشرات الحيوية'],
    connectionType: 'usb'
  },
  {
    id: 'sen-001',
    name: 'حساس قياس الضغط الحيوي',
    type: 'sensor',
    description: 'جهاز استشعار لقياس الضغط والنبضات الحيوية',
    icon: '❤️',
    status: 'available',
    capabilities: ['قياس ضغط الدم', 'مراقبة النبض', 'تحليل التباين'],
    connectionType: 'bluetooth'
  },
  {
    id: 'img-002',
    name: 'جهاز الألتراساوند الطبي',
    type: 'imaging',
    description: 'جهاز تصوير بالموجات فوق الصوتية للتشخيص الداخلي',
    icon: '🔊',
    status: 'available',
    capabilities: ['التصوير بالموجات فوق الصوتية', 'قياس التدفق', 'مراقبة الأعضاء'],
    connectionType: 'wifi'
  },
  {
    id: 'lab-002',
    name: 'محلل الكيمياء الحيوية',
    type: 'lab_equipment',
    description: 'جهاز تحليل الكيمياء الحيوية للسوائل البيولوجية',
    icon: '🧪',
    status: 'available',
    capabilities: ['تحليل الإنزيمات', 'قياس المواد الكيميائية', 'مراقبة التوازن الإلكتروليتي'],
    connectionType: 'usb'
  },
  {
    id: 'mic-002',
    name: 'مجهر إلكتروني ماسح',
    type: 'microscope',
    description: 'مجهر إلكتروني ماسح عالي الدقة للعينات النانوية',
    icon: '🔍',
    status: 'available',
    capabilities: ['التصوير الإلكتروني', 'تحليل التركيب', 'قياس الأبعاد النانوية'],
    connectionType: 'network'
  },
  {
    id: 'sen-002',
    name: 'جهاز مراقبة السكر المستمر',
    type: 'sensor',
    description: 'جهاز استشعار لمراقبة مستوى السكر في الدم بشكل مستمر',
    icon: '📊',
    status: 'available',
    capabilities: ['مراقبة السكر', 'تنبيهات فورية', 'تحليل الاتجاهات'],
    connectionType: 'bluetooth'
  },
  // Additional laboratory devices as requested
  {
    id: 'lab-003',
    name: 'جهاز تحليل البول الآلي',
    type: 'lab_equipment',
    description: 'جهاز تحليل البول الشامل مع قراءة النتائج تلقائياً',
    icon: '🧫',
    status: 'available',
    capabilities: ['تحليل الخواص الفيزيائية', 'قياس العناصر الكيميائية', 'كشف الخلايا'],
    connectionType: 'usb'
  },
  {
    id: 'lab-004',
    name: 'جهاز زراعة الميكروبات',
    type: 'lab_equipment',
    description: 'جهاز زراعة الميكروبات مع مراقبة تلقائية للنمو',
    icon: '🦠',
    status: 'available',
    capabilities: ['مراقبة درجة الحرارة', 'مراقبة النمو', 'تحليل المقاومة'],
    connectionType: 'network'
  },
  {
    id: 'micro-003',
    name: 'مجهر الفلورية',
    type: 'microscope',
    description: 'مجهر متخصص لفحص العينات باستخدام الضوء الفلوري',
    icon: '✨',
    status: 'available',
    capabilities: ['التصوير الفلوري', 'تحديد الخلايا', 'تحليل البروتينات'],
    connectionType: 'usb'
  },
  {
    id: 'img-003',
    name: 'جهاز الرنين المغناطيسي',
    type: 'imaging',
    description: 'جهاز تصوير الرنين المغناطيسي عالي الدقة',
    icon: '🧲',
    status: 'available',
    capabilities: ['التصوير ثلاثي الأبعاد', 'تحليل الأنسجة الرخوة', 'قياس التدفق الدموي'],
    connectionType: 'network'
  },
  {
    id: 'img-004',
    name: 'جهاز مقطعية محوسبة',
    type: 'imaging',
    description: 'جهاز تصوير مقطعي محوسب عالي الدقة',
    icon: '🌀',
    status: 'available',
    capabilities: ['التصوير المقطعي', 'تحليل الأنسجة الصلبة', 'قياس الكثافة'],
    connectionType: 'network'
  },
  {
    id: 'lab-005',
    name: 'جهاز تحليل الخزعة',
    type: 'lab_equipment',
    description: 'جهاز تحليل الخزعة النسيجية',
    icon: '🧬',
    status: 'available',
    capabilities: ['تحليل التركيب الخلوي', 'قياس الانقسامات', 'تحديد الأورام'],
    connectionType: 'usb'
  },
  // Respiratory devices
  {
    id: 'resp-001',
    name: 'جهاز قياس وظائف الرئة',
    type: 'respiratory',
    description: 'جهاز متقدم لقياس وظائف الرئة وسعة الرئة',
    icon: '🫁',
    status: 'available',
    capabilities: ['قياس FEV1', 'قياس FVC', 'تحليل نسبة FEV1/FVC', 'قياس DLCO'],
    connectionType: 'usb'
  },
  {
    id: 'resp-002',
    name: 'جهاز مراقبة الأوكسجين',
    type: 'respiratory',
    description: 'جهاز لمراقبة تشبع الأوكسجين في الدم بشكل مستمر',
    icon: '📊',
    status: 'available',
    capabilities: ['مراقبة SpO2', 'مراقبة نبض القلب', 'تنبيهات انخفاض الأوكسجين', 'تسجيل البيانات'],
    connectionType: 'bluetooth'
  },
  {
    id: 'resp-003',
    name: 'جهاز تحليل الغازات في الدم',
    type: 'respiratory',
    description: 'جهاز لتحليل الغازات في الدم الشرياني',
    icon: '🩸',
    status: 'available',
    capabilities: ['قياس pH', 'قياس PaCO2', 'قياس PaO2', 'تحليل HCO3'],
    connectionType: 'usb'
  },
  {
    id: 'resp-004',
    name: 'جهاز التنفس الصناعي',
    type: 'respiratory',
    description: 'جهاز تنفس صناعي للمرضى الذين يحتاجون لدعم تنفسي',
    icon: '💨',
    status: 'available',
    capabilities: ['مراقبة الضغط', 'ضبط تدفق الأوكسجين', 'مراقبة حجم التهوية', 'تنبيهات الطوارئ'],
    connectionType: 'network'
  }
];

export const deviceCategories = [
  { id: 'all', name: 'جميع الأجهزة', icon: '📋' },
  { id: 'microscope', name: 'الأجهزة البصرية', icon: '🔬' },
  { id: 'imaging', name: 'أجهزة التصوير', icon: '📷' },
  { id: 'lab_equipment', name: 'معدات المختبر', icon: '🧫' },
  { id: 'sensor', name: 'أجهزة الاستشعار', icon: '📡' },
  { id: 'respiratory', name: 'أجهزة الجهاز التنفسي', icon: '🫁' },
  { id: 'other', name: 'أخرى', icon: '⚙️' }
];