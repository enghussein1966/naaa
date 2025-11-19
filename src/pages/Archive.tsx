import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { 
  Archive as ArchiveIcon, 
  Search, 
  Calendar, 
  Download,
  Filter,
  FileText,
  Eye,
  Star,
  X,
  ChevronDown,
  ChevronUp
} from 'lucide-react';

// تعريف الألوان الطبية
const medicalBlue = '#007BFF'; // يمكنك تغييره حسب التصميم

const Archive = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedYear, setSelectedYear] = useState('all'); // 'all' أو سنة محددة
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc'); // تصاعدي أو تنازلي حسب التاريخ
  const [expandedTestId, setExpandedTestId] = useState<string | null>(null); // لفتح التفاصيل

  // بيانات التحاليل (يمكن تحميلها من API لاحقًا)
  const archivedTests = [
    {
      id: '1',
      testName: 'تحليل دم شامل',
      date: '2024-06-15',
      type: 'blood',
      status: 'مكتمل',
      priority: 'عادي',
      doctor: 'د. أحمد محمد',
      starred: true,
      details: {
        results: ['HbA1c: 5.8%', 'WBC: 7.2 × 10³/μL', 'RBC: 4.8 × 10⁶/μL'],
        notes: 'نتائج طبيعية، لا حاجة للعلاج.',
        lab: 'عيادة الدكتور أحمد - القاهرة'
      }
    },
    {
      id: '2',
      testName: 'فحص السكر',
      date: '2024-05-20',
      type: 'glucose',
      status: 'مكتمل',
      priority: 'عالي',
      doctor: 'د. فاطمة علي',
      starred: false,
      details: {
        results: ['Fasting Glucose: 110 mg/dL', 'Postprandial: 140 mg/dL'],
        notes: 'يُوصى بمراقبة مستويات السكر بشكل دوري.',
        lab: 'مستشفى النصر - الجيزة'
      }
    },
    {
      id: '3',
      testName: 'تحليل الكوليسترول',
      date: '2024-04-10',
      type: 'cholesterol',
      status: 'مكتمل',
      priority: 'متوسط',
      doctor: 'د. محمد سالم',
      starred: true,
      details: {
        results: ['Total Cholesterol: 200 mg/dL', 'LDL: 120 mg/dL', 'HDL: 50 mg/dL'],
        notes: 'مستوى LDL مرتفع قليلاً، يُوصى بالغذاء الصحي.',
        lab: 'مركز صحة المجتمع - الإسكندرية'
      }
    },
    {
      id: '4',
      testName: 'فحص وظائف الكلى',
      date: '2024-03-25',
      type: 'kidney',
      status: 'معلق',
      priority: 'عالي',
      doctor: 'د. سارة أحمد',
      starred: false,
      details: {
        results: ['Creatinine: 1.1 mg/dL', 'eGFR: 85 mL/min'],
        notes: 'نتيجة جيدة، لكن يحتاج متابعة.',
        lab: 'مستشفى الشفاء - الدقهلية'
      }
    },
    {
      id: '5',
      testName: 'تحليل الغدة الدرقية',
      date: '2024-02-18',
      type: 'thyroid',
      status: 'مكتمل',
      priority: 'عادي',
      doctor: 'د. خالد يوسف',
      starred: true,
      details: {
        results: ['TSH: 2.5 mIU/L', 'T4: 1.0 μg/dL'],
        notes: 'نتائج ضمن الحدود الطبيعية.',
        lab: 'عيادة الغدد الصماء - المنصورة'
      }
    },
    {
      id: '6',
      testName: 'تحليل البول',
      date: '2023-11-05',
      type: 'urine',
      status: 'ملغي',
      priority: 'عادي',
      doctor: 'د. نادية عبد الرحمن',
      starred: false,
      details: {
        results: ['Protein: Negative', 'Glucose: Negative'],
        notes: 'التحاليل ألغيت بناءً على طلب الطبيب.',
        lab: 'عيادة النور - الإسماعيلية'
      }
    }
  ];

  const years = ['all', '2024', '2023', '2022', '2021'];

  // دالة لتحديد لون الحالة
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'مكتمل': return 'bg-green-100 text-green-800';
      case 'معلق': return 'bg-yellow-100 text-yellow-800';
      case 'ملغي': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  // دالة لتحديد لون الأولوية
  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'عالي': return 'bg-red-100 text-red-800';
      case 'متوسط': return 'bg-yellow-100 text-yellow-800';
      case 'عادي': return 'bg-blue-100 text-blue-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  // دالة لتصفية التحاليل حسب الكلمة المفتاحية والسنة
  const filteredTests = archivedTests.filter(test => {
    const matchesSearch = test.testName.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         test.doctor.toLowerCase().includes(searchTerm.toLowerCase());
    
    const matchesYear = selectedYear === 'all' || test.date.startsWith(selectedYear);
    
    return matchesSearch && matchesYear;
  });

  // ترتيب حسب التاريخ (تصاعدي أو تنازلي)
  const sortedTests = [...filteredTests].sort((a, b) => {
    const dateA = new Date(a.date).getTime();
    const dateB = new Date(b.date).getTime();
    return sortOrder === 'asc' ? dateA - dateB : dateB - dateA;
  });

  // تحويل تاريخ إلى شكل قابل للقراءة
  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return `${date.getDate()} ${getMonthName(date.getMonth())} ${date.getFullYear()}`;
  };

  // الحصول على اسم الشهر باللغة العربية
  const getMonthName = (monthIndex: number) => {
    const months = [
      'يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
      'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'
    ];
    return months[monthIndex];
  };

  // تحديث حالة النجمة (مفضلة / غير مفضلة)
  const toggleStar = (id: string) => {
    const updatedTests = archivedTests.map(test =>
      test.id === id ? { ...test, starred: !test.starred } : test
    );
    // هنا يمكن تحديث البيانات في状态 أو API
    console.log('تحديث النجمة:', updatedTests.find(t => t.id === id)?.starred);
  };

  // فتح/إغلاق التفاصيل
  const toggleDetails = (id: string) => {
    setExpandedTestId(expandedTestId === id ? null : id);
  };

  // تحديد عدد التحاليل لكل سنة (لعرضها في الخيارات)
  const getYearCount = (year: string) => {
    if (year === 'all') return archivedTests.length;
    return archivedTests.filter(test => test.date.startsWith(year)).length;
  };

  // تحديد عدد التحاليل المفضلة بعد التصفية
  const starredTests = filteredTests.filter(test => test.starred);

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-6xl mx-auto">
        {/* العنوان الرئيسي */}
        <div className="mb-8">
          <div className="flex items-center mb-4">
            <ArchiveIcon className="h-8 w-8 text-gray-600 mr-3" />
            <h1 className="text-3xl font-bold text-gray-900">أرشيف التحاليل</h1>
          </div>
          <p className="text-gray-600">جميع تحاليلك السابقة في مكان واحد</p>
        </div>

        {/* أداة البحث والتصفية */}
        <div className="flex flex-col md:flex-row gap-4 mb-6">
          <div className="flex-1">
            <div className="relative">
              <Search className="absolute left-3 top-3 h-4 w-4 text-gray-400" />
              <Input
                placeholder="ابحث عن التحاليل أو الأطباء..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="pl-10"
              />
            </div>
          </div>
          
          <div className="flex gap-2 flex-wrap">
            <select 
              value={selectedYear}
              onChange={(e) => setSelectedYear(e.target.value)}
              className="px-3 py-2 border border-gray-300 rounded-md"
            >
              {years.map(year => (
                <option key={year} value={year}>
                  {year === 'all' ? 'كل السنوات' : year} ({getYearCount(year)})
                </option>
              ))}
            </select>
            
            <Button 
              variant="outline" 
              size="sm" 
              onClick={() => setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')}
            >
              <Calendar className="h-4 w-4 mr-2" />
              {sortOrder === 'asc' ? 'الأقدم أولاً' : 'الأحدث أولاً'}
            </Button>
            
            <Button variant="outline" size="sm">
              <Filter className="h-4 w-4 mr-2" />
              تصفية متقدمة
            </Button>
            
            <Button variant="outline" size="sm">
              <Download className="h-4 w-4 mr-2" />
              تصدير الجميع
            </Button>
          </div>
        </div>

        {/* علامات التبويب */}
        <Tabs defaultValue="all" className="space-y-6">
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="all">جميع التحاليل ({sortedTests.length})</TabsTrigger>
            <TabsTrigger value="starred">المفضلة ({starredTests.length})</TabsTrigger>
          </TabsList>

          {/* عرض جميع التحاليل */}
          <TabsContent value="all">
            <div className="space-y-4">
              {sortedTests.length === 0 ? (
                <Card>
                  <CardContent className="text-center py-12">
                    <Search className="h-12 w-12 text-gray-300 mx-auto mb-4" />
                    <h3 className="text-lg font-medium text-gray-500 mb-2">لا توجد نتائج</h3>
                    <p className="text-gray-400">جرب تغيير معايير البحث أو السنة</p>
                  </CardContent>
                </Card>
              ) : (
                sortedTests.map((test) => (
                  <Card key={test.id} className="hover:shadow-md transition-shadow">
                    <CardContent className="p-6">
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center mb-2">
                            <FileText className="h-5 w-5 text-medical-blue mr-2" />
                            <h3 className="text-lg font-medium">{test.testName}</h3>
                            <button 
                              onClick={() => toggleStar(test.id)} 
                              className="ml-2"
                              aria-label="إضافة إلى المفضلة"
                            >
                              <Star 
                                className={`h-4 w-4 ${test.starred ? 'text-yellow-500 fill-current' : 'text-gray-300'} transition-colors`}
                              />
                            </button>
                          </div>
                          
                          <div className="flex items-center gap-4 text-sm text-gray-600 mb-3">
                            <div className="flex items-center">
                              <Calendar className="h-4 w-4 mr-1" />
                              {formatDate(test.date)}
                            </div>
                            <span>بواسطة: {test.doctor}</span>
                          </div>

                          <div className="flex items-center gap-2 mb-3">
                            <Badge className={getStatusColor(test.status)}>
                              {test.status}
                            </Badge>
                            <Badge className={getPriorityColor(test.priority)}>
                              الأولوية: {test.priority}
                            </Badge>
                          </div>

                          {/* زر العرض */}
                          <Button 
                            variant="outline" 
                            size="sm" 
                            onClick={() => toggleDetails(test.id)}
                            className="w-full mt-2"
                          >
                            <Eye className="h-4 w-4 mr-2" />
                            {expandedTestId === test.id ? 'إخفاء التفاصيل' : 'عرض التفاصيل'}
                          </Button>

                          {/* التفاصيل الممتدة */}
                          {expandedTestId === test.id && (
                            <div className="mt-4 pt-4 border-t border-gray-200">
                              <h4 className="font-medium text-gray-800 mb-2">تفاصيل التحليل</h4>
                              <div className="space-y-2 text-sm text-gray-600">
                                <p><strong>المختبر:</strong> {test.details.lab}</p>
                                <p><strong>النتائج:</strong></p>
                                <ul className="list-disc list-inside ml-2">
                                  {test.details.results.map((result, index) => (
                                    <li key={index}>{result}</li>
                                  ))}
                                </ul>
                                <p><strong>ملاحظات الطبيب:</strong> {test.details.notes}</p>
                              </div>
                            </div>
                          )}
                        </div>

                        <div className="flex items-center gap-2">
                          <Button variant="outline" size="sm">
                            <Download className="h-4 w-4 mr-2" />
                            تحميل
                          </Button>
                          <Button variant="outline" size="sm">
                            <Eye className="h-4 w-4 mr-2" />
                            عرض
                          </Button>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))
              )}
            </div>
          </TabsContent>

          {/* عرض التحاليل المفضلة */}
          <TabsContent value="starred">
            <div className="space-y-4">
              {starredTests.length === 0 ? (
                <Card>
                  <CardContent className="text-center py-12">
                    <Star className="h-12 w-12 text-gray-300 mx-auto mb-4" />
                    <h3 className="text-lg font-medium text-gray-500 mb-2">لا توجد تحاليل مفضلة</h3>
                    <p className="text-gray-400">اضغط على النجمة لإضافة التحاليل المهمة إلى المفضلة</p>
                  </CardContent>
                </Card>
              ) : (
                starredTests.map((test) => (
                  <Card key={test.id} className="hover:shadow-md transition-shadow">
                    <CardContent className="p-6">
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center mb-2">
                            <FileText className="h-5 w-5 text-medical-blue mr-2" />
                            <h3 className="text-lg font-medium">{test.testName}</h3>
                            <Star className="h-4 w-4 text-yellow-500 mr-2 fill-current" />
                          </div>
                          
                          <div className="flex items-center gap-4 text-sm text-gray-600 mb-3">
                            <div className="flex items-center">
                              <Calendar className="h-4 w-4 mr-1" />
                              {formatDate(test.date)}
                            </div>
                            <span>بواسطة: {test.doctor}</span>
                          </div>

                          <div className="flex items-center gap-2 mb-3">
                            <Badge className={getStatusColor(test.status)}>
                              {test.status}
                            </Badge>
                            <Badge className={getPriorityColor(test.priority)}>
                              الأولوية: {test.priority}
                            </Badge>
                          </div>

                          {/* زر العرض */}
                          <Button 
                            variant="outline" 
                            size="sm" 
                            onClick={() => toggleDetails(test.id)}
                            className="w-full mt-2"
                          >
                            <Eye className="h-4 w-4 mr-2" />
                            {expandedTestId === test.id ? 'إخفاء التفاصيل' : 'عرض التفاصيل'}
                          </Button>

                          {/* التفاصيل الممتدة */}
                          {expandedTestId === test.id && (
                            <div className="mt-4 pt-4 border-t border-gray-200">
                              <h4 className="font-medium text-gray-800 mb-2">تفاصيل التحليل</h4>
                              <div className="space-y-2 text-sm text-gray-600">
                                <p><strong>المختبر:</strong> {test.details.lab}</p>
                                <p><strong>النتائج:</strong></p>
                                <ul className="list-disc list-inside ml-2">
                                  {test.details.results.map((result, index) => (
                                    <li key={index}>{result}</li>
                                  ))}
                                </ul>
                                <p><strong>ملاحظات الطبيب:</strong> {test.details.notes}</p>
                              </div>
                            </div>
                          )}
                        </div>

                        <div className="flex items-center gap-2">
                          <Button variant="outline" size="sm">
                            <Download className="h-4 w-4 mr-2" />
                            تحميل
                          </Button>
                          <Button variant="outline" size="sm">
                            <Eye className="h-4 w-4 mr-2" />
                            عرض
                          </Button>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))
              )}
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

export default Archive;