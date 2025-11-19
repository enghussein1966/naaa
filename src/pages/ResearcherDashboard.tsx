import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  Users, 
  Activity, 
  FileText, 
  Search,
  Filter,
  RefreshCw,
  Eye,
  Download,
  BarChart3,
  PieChart,
  TrendingUp,
  Database,
  FlaskConical,
  BookOpen,
  Share2
} from 'lucide-react';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart as RechartsPieChart, Pie, Cell } from 'recharts';

const ResearcherDashboard = () => {
  const [datasets, setDatasets] = useState([]);
  const [analyses, setAnalyses] = useState([]);
  const [publications, setPublications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedTab, setSelectedTab] = useState('overview');

  // Mock data for demonstration
  const mockDatasets = [
    { id: 1, name: 'بيانات مرضى السكري', size: '2.4 GB', patients: 1250, lastUpdate: '2025-06-15', privacy: 'مشفر' },
    { id: 2, name: 'نتائج فحوصات القلب', size: '1.8 GB', patients: 890, lastUpdate: '2025-06-18', privacy: 'مشفر' },
    { id: 3, name: 'بيانات الأشعة الطبية', size: '5.2 GB', patients: 2100, lastUpdate: '2025-06-10', privacy: 'مشفر' },
    { id: 4, name: 'سجلات العلاج الكيميائي', size: '3.1 GB', patients: 450, lastUpdate: '2025-06-20', privacy: 'مشفر' },
  ];

  const mockAnalyses = [
    { id: 1, title: 'تحليل أنماط السكري باستخدام الذكاء الاصطناعي', status: 'مكتمل', accuracy: 92.5, date: '2025-06-15' },
    { id: 2, title: 'التوقع المبكر لأمراض القلب', status: 'قيد التنفيذ', progress: 65, date: '2025-06-18' },
    { id: 3, title: 'تحديد الأورام باستخدام الشبكات العصبية', status: 'مجدول', date: '2025-06-25' },
  ];

  const mockPublications = [
    { id: 1, title: 'نموذج الذكاء الاصطناعي لتشخيص السكري', journal: 'مجلة الطب العربي', date: '2025-05-15', citations: 24 },
    { id: 2, title: 'تحليل البيانات الطبية الضخمة', journal: 'مجلة الذكاء الاصطناعي الطبي', date: '2025-04-22', citations: 18 },
    { id: 3, title: 'التنبؤ بأمراض القلب باستخدام التعلم الآلي', journal: 'مجلة الطب الحديث', date: '2025-03-10', citations: 31 },
  ];

  const researchStats = [
    { month: 'يناير', datasets: 4, analyses: 3, publications: 1 },
    { month: 'فبراير', datasets: 6, analyses: 5, publications: 2 },
    { month: 'مارس', datasets: 8, analyses: 7, publications: 1 },
    { month: 'أبريل', datasets: 12, analyses: 9, publications: 3 },
    { month: 'مايو', datasets: 15, analyses: 12, publications: 2 },
    { month: 'يونيو', datasets: 18, analyses: 15, publications: 4 },
  ];

  const modelPerformance = [
    { name: 'السكر', accuracy: 92.5, color: '#8884d8' },
    { name: 'القلب', accuracy: 88.3, color: '#82ca9d' },
    { name: 'السرطان', accuracy: 95.7, color: '#ffc658' },
    { name: 'الضغط', accuracy: 85.2, color: '#ff8042' },
    { name: 'الوزن', accuracy: 79.8, color: '#0088fe' },
  ];

  useEffect(() => {
    // Simulate loading data
    setTimeout(() => {
      setDatasets(mockDatasets);
      setAnalyses(mockAnalyses);
      setPublications(mockPublications);
      setLoading(false);
    }, 1000);
  }, []);

  const filteredDatasets = datasets.filter(dataset => 
    dataset.name.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const getStatusBadge = (status) => {
    switch(status) {
      case 'مكتمل': return <Badge variant="secondary" className="bg-green-100 text-green-800">مكتمل</Badge>;
      case 'قيد التنفيذ': return <Badge variant="secondary" className="bg-blue-100 text-blue-800">قيد التنفيذ</Badge>;
      case 'مجدول': return <Badge variant="secondary" className="bg-yellow-100 text-yellow-800">مجدول</Badge>;
      default: return <Badge variant="secondary">{status}</Badge>;
    }
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2 flex items-center">
            <FlaskConical className="h-8 w-8 mr-3 text-medical-blue" />
            لوحة تحكم الباحث
          </h1>
          <p className="text-gray-600">إدارة البيانات البحثية والتحليلات والمنشورات</p>
        </div>

        {/* Quick Stats */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">مجموعات البيانات</CardTitle>
              <Database className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">24</div>
              <p className="text-xs text-muted-foreground">+3 من الشهر الماضي</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">التحليلات المكتملة</CardTitle>
              <BarChart3 className="h-4 w-4 text-green-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">18</div>
              <p className="text-xs text-muted-foreground">+2 هذا الأسبوع</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">المنشورات</CardTitle>
              <BookOpen className="h-4 w-4 text-blue-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">12</div>
              <p className="text-xs text-muted-foreground">152 اقتباس</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">دقة النماذج</CardTitle>
              <TrendingUp className="h-4 w-4 text-purple-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">92.5%</div>
              <p className="text-xs text-muted-foreground">متوسط الدقة</p>
            </CardContent>
          </Card>
        </div>

        <Tabs value={selectedTab} onValueChange={setSelectedTab} className="space-y-6">
          <TabsList className="grid w-full grid-cols-5">
            <TabsTrigger value="overview">نظرة عامة</TabsTrigger>
            <TabsTrigger value="datasets">مجموعات البيانات</TabsTrigger>
            <TabsTrigger value="analyses">التحليلات</TabsTrigger>
            <TabsTrigger value="publications">المنشورات</TabsTrigger>
            <TabsTrigger value="collaboration">التعاون</TabsTrigger>
          </TabsList>

          <TabsContent value="overview">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Research Statistics Chart */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <TrendingUp className="h-5 w-5 mr-2" />
                    إحصائيات البحث
                  </CardTitle>
                  <CardDescription>عدد مجموعات البيانات والتحليلات والمنشورات على مدار الأشهر</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <LineChart data={researchStats}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="month" />
                      <YAxis />
                      <Tooltip />
                      <Line type="monotone" dataKey="datasets" stroke="#3b82f6" name="مجموعات البيانات" />
                      <Line type="monotone" dataKey="analyses" stroke="#10b981" name="التحليلات" />
                      <Line type="monotone" dataKey="publications" stroke="#8b5cf6" name="المنشورات" />
                    </LineChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Model Performance */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Activity className="h-5 w-5 mr-2" />
                    أداء النماذج
                  </CardTitle>
                  <CardDescription>دقة النماذج حسب نوع المرض</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <RechartsPieChart>
                      <Pie
                        data={modelPerformance}
                        cx="50%"
                        cy="50%"
                        labelLine={false}
                        outerRadius={80}
                        fill="#8884d8"
                        dataKey="accuracy"
                        label={({ name, accuracy }) => `${name} ${accuracy}%`}
                      >
                        {modelPerformance.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.color} />
                        ))}
                      </Pie>
                      <Tooltip formatter={(value) => [`${value}%`, 'الدقة']} />
                    </RechartsPieChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="datasets">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <div className="flex items-center">
                    <Database className="h-5 w-5 mr-2" />
                    مجموعات البيانات
                  </div>
                  <div className="flex items-center space-x-2 space-x-reverse">
                    <div className="relative">
                      <Search className="h-4 w-4 absolute right-3 top-3 text-gray-400" />
                      <Input
                        placeholder="البحث في مجموعات البيانات..."
                        value={searchTerm}
                        onChange={(e) => setSearchTerm(e.target.value)}
                        className="pr-10"
                      />
                    </div>
                    <Button variant="outline" size="sm">
                      <Filter className="h-4 w-4 ml-2" />
                      تصفية
                    </Button>
                    <Button variant="outline" size="sm">
                      <RefreshCw className="h-4 w-4 ml-2" />
                      تحديث
                    </Button>
                  </div>
                </CardTitle>
                <CardDescription>إدارة مجموعات البيانات البحثية</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {filteredDatasets.map((dataset) => (
                    <div key={dataset.id} className="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50">
                      <div>
                        <h3 className="font-medium">{dataset.name}</h3>
                        <p className="text-sm text-gray-500">
                          {dataset.patients} مريض • {dataset.size} • آخر تحديث: {dataset.lastUpdate}
                        </p>
                      </div>
                      <div className="flex items-center space-x-4 space-x-reverse">
                        <Badge variant="secondary" className="bg-green-100 text-green-800">
                          {dataset.privacy}
                        </Badge>
                        <div className="flex space-x-2 space-x-reverse">
                          <Button variant="outline" size="sm">
                            <Eye className="h-4 w-4 ml-1" />
                            عرض
                          </Button>
                          <Button variant="outline" size="sm">
                            <Download className="h-4 w-4 ml-1" />
                            تنزيل
                          </Button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="analyses">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <div className="flex items-center">
                    <BarChart3 className="h-5 w-5 mr-2" />
                    التحليلات البحثية
                  </div>
                  <Button>
                    <FlaskConical className="h-4 w-4 ml-2" />
                    تحليل جديد
                  </Button>
                </CardTitle>
                <CardDescription>إدارة التحليلات والتجارب البحثية</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {mockAnalyses.map((analysis) => (
                    <div key={analysis.id} className="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50">
                      <div>
                        <h3 className="font-medium">{analysis.title}</h3>
                        <p className="text-sm text-gray-500">تاريخ البدء: {analysis.date}</p>
                      </div>
                      <div className="flex items-center space-x-4 space-x-reverse">
                        <div className="text-right">
                          {getStatusBadge(analysis.status)}
                          {analysis.accuracy && (
                            <p className="text-sm mt-1">الدقة: {analysis.accuracy}%</p>
                          )}
                          {analysis.progress && (
                            <div className="flex items-center mt-1">
                              <div className="w-20 bg-gray-200 rounded-full h-1.5 ml-2">
                                <div 
                                  className="bg-blue-600 h-1.5 rounded-full" 
                                  style={{ width: `${analysis.progress}%` }}
                                ></div>
                              </div>
                              <span className="text-xs">{analysis.progress}%</span>
                            </div>
                          )}
                        </div>
                        <Button variant="outline" size="sm">
                          <Eye className="h-4 w-4 ml-1" />
                          عرض التفاصيل
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="publications">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <div className="flex items-center">
                    <BookOpen className="h-5 w-5 mr-2" />
                    المنشورات البحثية
                  </div>
                  <Button>
                    <Plus className="h-4 w-4 ml-2" />
                    منشور جديد
                  </Button>
                </CardTitle>
                <CardDescription>إدارة المنشورات والأوراق البحثية</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {mockPublications.map((publication) => (
                    <div key={publication.id} className="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50">
                      <div>
                        <h3 className="font-medium">{publication.title}</h3>
                        <p className="text-sm text-gray-500">
                          {publication.journal} • {publication.date} • {publication.citations} اقتباس
                        </p>
                      </div>
                      <div className="flex space-x-2 space-x-reverse">
                        <Button variant="outline" size="sm">
                          <Eye className="h-4 w-4 ml-1" />
                          عرض
                        </Button>
                        <Button variant="outline" size="sm">
                          <Share2 className="h-4 w-4 ml-1" />
                          مشاركة
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="collaboration">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Users className="h-5 w-5 mr-2" />
                    المشاريع المشتركة
                  </CardTitle>
                  <CardDescription>التعاون مع باحثين آخرين</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="p-4 border rounded-lg">
                      <h3 className="font-medium">مشروع السكري العربي</h3>
                      <p className="text-sm text-gray-500 mt-1">بالشراكة مع جامعة الملك عبدالعزيز</p>
                      <div className="flex items-center mt-2">
                        <div className="flex -space-x-2">
                          <div className="h-8 w-8 rounded-full bg-blue-100 flex items-center justify-center text-blue-600 text-xs">أ</div>
                          <div className="h-8 w-8 rounded-full bg-green-100 flex items-center justify-center text-green-600 text-xs">ب</div>
                          <div className="h-8 w-8 rounded-full bg-purple-100 flex items-center justify-center text-purple-600 text-xs">ت</div>
                        </div>
                        <span className="text-sm text-gray-500 mr-2">3 أعضاء</span>
                      </div>
                      <Button variant="outline" size="sm" className="mt-3">
                        عرض التفاصيل
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Share2 className="h-5 w-5 mr-2" />
                    مشاركة البيانات
                  </CardTitle>
                  <CardDescription>مشاركة البيانات مع المؤسسات البحثية</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="p-4 border rounded-lg">
                      <h3 className="font-medium">مشاركة مع مستشفى الملك فيصل</h3>
                      <p className="text-sm text-gray-500 mt-1">بيانات مرضى القلب - 1,200 مريض</p>
                      <Badge variant="secondary" className="mt-2">مفعل</Badge>
                      <Button variant="outline" size="sm" className="mt-3">
                        إدارة الوصول
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

export default ResearcherDashboard;