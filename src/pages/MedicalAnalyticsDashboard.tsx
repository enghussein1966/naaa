import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { 
  BarChart, 
  Bar, 
  LineChart, 
  Line, 
  PieChart, 
  Pie, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Legend, 
  ResponsiveContainer,
  Cell
} from 'recharts';
import { 
  Activity, 
  TrendingUp, 
  Users, 
  FileText, 
  Calendar,
  AlertTriangle,
  CheckCircle,
  Clock,
  BarChart3,
  PieChart as PieChartIcon,
  LineChart as LineChartIcon
} from 'lucide-react';

const MedicalAnalyticsDashboard = () => {
  const [selectedTab, setSelectedTab] = useState('overview');
  const [timeRange, setTimeRange] = useState('week');

  // Mock data for demonstration
  const dailyCasesData = [
    { date: '2025-06-01', cases: 45, analyses: 120 },
    { date: '2025-06-02', cases: 52, analyses: 145 },
    { date: '2025-06-03', cases: 48, analyses: 138 },
    { date: '2025-06-04', cases: 61, analyses: 165 },
    { date: '2025-06-05', cases: 55, analyses: 152 },
    { date: '2025-06-06', cases: 67, analyses: 178 },
    { date: '2025-06-07', cases: 58, analyses: 162 },
  ];

  const testRequestsData = [
    { name: 'تحليل الدم', value: 35 },
    { name: 'صورة الأشعة', value: 25 },
    { name: 'فحص القلب', value: 20 },
    { name: 'فحص السكر', value: 15 },
    { name: 'أخرى', value: 5 },
  ];

  const modelAccuracyData = [
    { name: 'السكر', accuracy: 92.5, color: '#8884d8' },
    { name: 'القلب', accuracy: 88.3, color: '#82ca9d' },
    { name: 'السرطان', accuracy: 95.7, color: '#ffc658' },
    { name: 'الضغط', accuracy: 85.2, color: '#ff8042' },
    { name: 'الوزن', accuracy: 79.8, color: '#0088fe' },
  ];

  const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8'];

  const getAccuracyBadge = (accuracy: number) => {
    if (accuracy >= 90) {
      return <Badge variant="secondary" className="bg-green-100 text-green-800">ممتاز</Badge>;
    } else if (accuracy >= 80) {
      return <Badge variant="secondary" className="bg-blue-100 text-blue-800">جيد جداً</Badge>;
    } else if (accuracy >= 70) {
      return <Badge variant="secondary" className="bg-yellow-100 text-yellow-800">جيد</Badge>;
    } else {
      return <Badge variant="secondary" className="bg-red-100 text-red-800">مقبول</Badge>;
    }
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2 flex items-center">
            <BarChart3 className="h-8 w-8 mr-3 text-medical-blue" />
            لوحة التحليلات الطبية
          </h1>
          <p className="text-gray-600">تحليل شامل للبيانات الطبية والأداء</p>
        </div>

        {/* Quick Stats */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">الحالات اليومية</CardTitle>
              <Users className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">58</div>
              <p className="text-xs text-muted-foreground">+12% من الأمس</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">التحاليل المكتملة</CardTitle>
              <FileText className="h-4 w-4 text-green-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">162</div>
              <p className="text-xs text-muted-foreground">+8% هذا الأسبوع</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">متوسط الدقة</CardTitle>
              <TrendingUp className="h-4 w-4 text-blue-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">88.3%</div>
              <p className="text-xs text-muted-foreground">ممتاز</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">التنبيهات المفتوحة</CardTitle>
              <AlertTriangle className="h-4 w-4 text-red-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">3</div>
              <p className="text-xs text-muted-foreground">يتطلب انتباه فوري</p>
            </CardContent>
          </Card>
        </div>

        <Tabs value={selectedTab} onValueChange={setSelectedTab} className="space-y-6">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="overview">نظرة عامة</TabsTrigger>
            <TabsTrigger value="trends">الاتجاهات</TabsTrigger>
            <TabsTrigger value="models">نماذج الذكاء الاصطناعي</TabsTrigger>
            <TabsTrigger value="alerts">التنبيهات</TabsTrigger>
          </TabsList>

          <TabsContent value="overview">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Daily Cases Chart */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <BarChartIcon className="h-5 w-5 mr-2" />
                    الحالات اليومية والتحاليل
                  </CardTitle>
                  <CardDescription>عدد الحالات والتحاليل على مدار الأيام</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={dailyCasesData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="date" />
                      <YAxis />
                      <Tooltip />
                      <Legend />
                      <Bar dataKey="cases" name="الحالات" fill="#3b82f6" />
                      <Bar dataKey="analyses" name="التحاليل" fill="#10b981" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Test Requests Distribution */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <PieChartIcon className="h-5 w-5 mr-2" />
                    توزيع طلبات الفحوصات
                  </CardTitle>
                  <CardDescription>نسبة أنواع الفحوصات المطلوبة</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <PieChart>
                      <Pie
                        data={testRequestsData}
                        cx="50%"
                        cy="50%"
                        labelLine={false}
                        outerRadius={80}
                        fill="#8884d8"
                        dataKey="value"
                        label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                      >
                        {testRequestsData.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip />
                      <Legend />
                    </PieChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="trends">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <div className="flex items-center">
                    <LineChartIcon className="h-5 w-5 mr-2" />
                    الاتجاهات الزمنية
                  </div>
                  <div className="flex space-x-2 space-x-reverse">
                    <Button 
                      variant={timeRange === 'week' ? 'default' : 'outline'} 
                      size="sm"
                      onClick={() => setTimeRange('week')}
                    >
                      أسبوع
                    </Button>
                    <Button 
                      variant={timeRange === 'month' ? 'default' : 'outline'} 
                      size="sm"
                      onClick={() => setTimeRange('month')}
                    >
                      شهر
                    </Button>
                    <Button 
                      variant={timeRange === 'year' ? 'default' : 'outline'} 
                      size="sm"
                      onClick={() => setTimeRange('year')}
                    >
                      سنة
                    </Button>
                  </div>
                </CardTitle>
                <CardDescription>التطور الزمني للمؤشرات الطبية</CardDescription>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={400}>
                  <LineChart data={dailyCasesData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="date" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Line 
                      type="monotone" 
                      dataKey="cases" 
                      name="الحالات" 
                      stroke="#3b82f6" 
                      strokeWidth={2} 
                      activeDot={{ r: 8 }} 
                    />
                    <Line 
                      type="monotone" 
                      dataKey="analyses" 
                      name="التحاليل" 
                      stroke="#10b981" 
                      strokeWidth={2} 
                    />
                  </LineChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="models">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Model Performance */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Activity className="h-5 w-5 mr-2" />
                    أداء نماذج الذكاء الاصطناعي
                  </CardTitle>
                  <CardDescription>دقة النماذج حسب نوع المرض</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <PieChart>
                      <Pie
                        data={modelAccuracyData}
                        cx="50%"
                        cy="50%"
                        labelLine={false}
                        outerRadius={80}
                        fill="#8884d8"
                        dataKey="accuracy"
                        label={({ name, accuracy }) => `${name} ${accuracy}%`}
                      >
                        {modelAccuracyData.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.color} />
                        ))}
                      </Pie>
                      <Tooltip formatter={(value) => [`${value}%`, 'الدقة']} />
                      <Legend />
                    </PieChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Model Details */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <CheckCircle className="h-5 w-5 mr-2" />
                    تفاصيل النماذج
                  </CardTitle>
                  <CardDescription>معلومات مفصلة عن كل نموذج</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {modelAccuracyData.map((model, index) => (
                      <div key={index} className="flex items-center justify-between p-3 border rounded-lg">
                        <div>
                          <h3 className="font-medium">{model.name}</h3>
                          <p className="text-sm text-gray-500">نموذج تحليل طبي</p>
                        </div>
                        <div className="flex items-center space-x-2 space-x-reverse">
                          <span className="text-lg font-bold">{model.accuracy}%</span>
                          {getAccuracyBadge(model.accuracy)}
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="alerts">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <AlertTriangle className="h-5 w-5 mr-2 text-red-600" />
                  التنبيهات والتحذيرات
                </CardTitle>
                <CardDescription>تنبيهات النظام التي تتطلب انتباهًا فوريًا</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex items-center justify-between p-4 border rounded-lg bg-red-50">
                    <div className="flex items-center space-x-4 space-x-reverse">
                      <div className="h-10 w-10 rounded-full bg-red-100 flex items-center justify-center text-red-600">
                        <AlertTriangle className="h-5 w-5" />
                      </div>
                      <div>
                        <h3 className="font-medium">انخفاض مفاجئ في مؤشرات المريض</h3>
                        <p className="text-sm text-gray-500">المريض #1245 - أحمد محمد</p>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2 space-x-reverse">
                      <Badge variant="destructive">عاجل</Badge>
                      <Button variant="outline" size="sm">
                        <Clock className="h-4 w-4 ml-1" />
                        منذ 5 دقائق
                      </Button>
                    </div>
                  </div>
                  
                  <div className="flex items-center justify-between p-4 border rounded-lg bg-yellow-50">
                    <div className="flex items-center space-x-4 space-x-reverse">
                      <div className="h-10 w-10 rounded-full bg-yellow-100 flex items-center justify-center text-yellow-600">
                        <AlertTriangle className="h-5 w-5" />
                      </div>
                      <div>
                        <h3 className="font-medium">نتائج غير طبيعية في تحليل الدم</h3>
                        <p className="text-sm text-gray-500">المريض #3678 - فاطمة علي</p>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2 space-x-reverse">
                      <Badge variant="secondary" className="bg-yellow-100 text-yellow-800">مهم</Badge>
                      <Button variant="outline" size="sm">
                        <Clock className="h-4 w-4 ml-1" />
                        منذ 2 ساعة
                      </Button>
                    </div>
                  </div>
                  
                  <div className="flex items-center justify-between p-4 border rounded-lg bg-blue-50">
                    <div className="flex items-center space-x-4 space-x-reverse">
                      <div className="h-10 w-10 rounded-full bg-blue-100 flex items-center justify-center text-blue-600">
                        <AlertTriangle className="h-5 w-5" />
                      </div>
                      <div>
                        <h3 className="font-medium">تحديث مطلوب لنظام الذكاء الاصطناعي</h3>
                        <p className="text-sm text-gray-500">نموذج السكري - الإصدار 2.1 متوفر</p>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2 space-x-reverse">
                      <Badge variant="secondary" className="bg-blue-100 text-blue-800">تحديث</Badge>
                      <Button variant="outline" size="sm">
                        <Clock className="h-4 w-4 ml-1" />
                        منذ يوم
                      </Button>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

export default MedicalAnalyticsDashboard;