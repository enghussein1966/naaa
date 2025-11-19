import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { 
  Activity, 
  TrendingUp, 
  Calendar, 
  Bell,
  Heart,
  Target,
  Award,
  Users,
  MessageCircle,
  AlertTriangle,
  CheckCircle,
  Clock,
  BarChart2,
  LineChartIcon,
  BookOpen,
  ShieldCheck,
  Star,
  Plus,
} from 'lucide-react';
import { Line, Bar } from 'recharts';
import { ResponsiveContainer, LineChart, XAxis, YAxis, CartesianGrid, Tooltip, BarChart, AreaChart, Area } from 'recharts';
import LanguageTest from '@/components/Language/LanguageTest';

// Mock data for expanded dashboard
const healthData = [
  { month: 'يناير', glucose: 110, cholesterol: 180, hemoglobin: 14.2 },
  { month: 'فبراير', glucose: 108, cholesterol: 175, hemoglobin: 14.5 },
  { month: 'مارس', glucose: 105, cholesterol: 170, hemoglobin: 14.8 },
  { month: 'أبريل', glucose: 102, cholesterol: 165, hemoglobin: 15.1 },
  { month: 'مايو', glucose: 100, cholesterol: 160, hemoglobin: 15.3 },
  { month: 'يونيو', glucose: 98, cholesterol: 155, hemoglobin: 15.5 },
];

const dailyStats = [
  { date: '2025-07-01', glucose: 98, steps: 5000, water: 1.5, sleep: 7.5 },
  { date: '2025-07-02', glucose: 102, steps: 6500, water: 2.0, sleep: 8.0 },
  { date: '2025-07-03', glucose: 99, steps: 7200, water: 1.8, sleep: 7.8 },
  { date: '2025-07-04', glucose: 101, steps: 8000, water: 2.2, sleep: 8.2 },
  { date: '2025-07-05', glucose: 97, steps: 7500, water: 2.0, sleep: 7.6 },
];

const upcomingTests = [
  { name: 'فحص السكر', date: '2025-07-10', priority: 'عالي', type: 'دم' },
  { name: 'تحليل الكوليسترول', date: '2025-07-15', priority: 'متوسط', type: 'دم' },
  { name: 'صورة دم كاملة', date: '2025-07-20', priority: 'منخفض', type: 'دم' },
  { name: 'الضغط الدموي', date: '2025-07-25', priority: 'عالي', type: 'مباشر' },
];

const healthGoals = [
  { title: 'خفض السكر', current: 98, target: 90, unit: 'mg/dL', progress: 80, icon: <Target className="h-4 w-4" /> },
  { title: 'تحسين الكوليسترول', current: 155, target: 150, unit: 'mg/dL', progress: 90, icon: <Heart className="h-4 w-4" /> },
  { title: 'زيادة الهيموجلوبين', current: 15.5, target: 16, unit: 'g/dL', progress: 97, icon: <ShieldCheck className="h-4 w-4" /> },
];

const recentActivities = [
  { id: 1, type: 'فحص', name: 'فحص السكر', result: '98 mg/dL', date: '2025-07-05', status: 'ممتاز' },
  { id: 2, type: 'نشاط', name: 'المشي', duration: '30 دقيقة', calories: '120', date: '2025-07-04', status: 'مكتمل' },
  { id: 3, type: 'تذكير', name: 'تناول الدواء', time: '10:00 صباحاً', date: '2025-07-04', status: 'مكتمل' },
  { id: 4, type: 'تقرير', name: 'تقرير صحي شهري', date: '2025-07-03', status: 'متاح للتنزيل' },
];

const aiInsights = [
  { id: 1, title: 'تحسن في مستوى السكر', description: 'لاحظت انخفاضًا مستمرًا في قيم السكر خلال الأشهر الماضية، ما يدل على تحسن كبير في السيطرة على السكري.', severity: 'ممتاز' },
  { id: 2, title: 'مستوى الكوليسترول جيد', description: 'قيم الكوليسترول ضمن النطاق الطبيعي، لكن نوصي بمواصلة الحمية الصحية.', severity: 'جيد' },
  { id: 3, title: 'الهيموجلوبين مرتفع قليلاً', description: 'قد يكون نتيجة لانخراطك في التمارين، ولكن ننصح بمتابعة مع الطبيب إذا استمر الارتفاع.', severity: 'تحذير' },
];

const rewards = [
  { name: 'مثابر في الفحوصات', points: 50, earned: true, icon: <Star className="h-4 w-4 text-yellow-500" /> },
  { name: 'تمارين أسبوعية', points: 30, earned: false, icon: <Activity className="h-4 w-4 text-blue-500" /> },
  { name: 'استهلاك كافٍ للماء', points: 20, earned: true, icon: <Heart className="h-4 w-4 text-red-500" /> },
  { name: 'نوم منتظم', points: 25, earned: false, icon: <Clock className="h-4 w-4 text-purple-500" /> },
];

const Dashboard = () => {
  const [activeTab, setActiveTab] = useState('trends');
  const [notifications, setNotifications] = useState([
    { id: 1, title: 'تذكير فحص السكر', message: 'يجب إجراء فحص السكر غدًا الساعة 9:00 صباحًا.', timestamp: '2025-07-09T08:30:00', read: false },
    { id: 2, title: 'تحديث تطبيق', message: 'تحديث جديد متاح لتحسين الأداء.', timestamp: '2025-07-08T14:20:00', read: true },
    { id: 3, title: 'نصيحة صحية', message: 'ننصحك بشرب 8 أكواب ماء يوميًا لتحسين التوازن الهيدروليكي.', timestamp: '2025-07-07T09:15:00', read: false },
  ]);

  // State for calendar
  const [selectedDate, setSelectedDate] = useState(new Date());

  // Mock function to simulate AI chat response
  const handleAiChat = () => {
    alert("تم بدء محادثة مع الذكاء الاصطناعي... يمكنك طرح أسئلة حول صحتك أو تحليل بياناتك.");
  };

  // Update notifications with new unread count
  useEffect(() => {
    const unreadCount = notifications.filter(n => !n.read).length;
    if (unreadCount > 0) {
      console.log(`You have ${unreadCount} unread notifications`);
    }
  }, [notifications]);

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-7xl mx-auto space-y-8">
        {/* Header */}
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-8">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 mb-2">لوحة التحكم الصحية</h1>
            <p className="text-gray-600">نظرة شاملة على صحتك وتقدمك</p>
          </div>
          <Button variant="outline" size="sm" className="mt-4 md:mt-0">
            <Clock className="mr-2 h-4 w-4" />
            تحديث البيانات
          </Button>
        </div>

        {/* Quick Stats */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6 mb-8">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">إجمالي التحاليل</CardTitle>
              <Activity className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">24</div>
              <p className="text-xs text-muted-foreground">+3 من الشهر الماضي</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">النتائج الطبيعية</CardTitle>
              <TrendingUp className="h-4 w-4 text-green-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-green-600">89%</div>
              <p className="text-xs text-muted-foreground">تحسن +5% هذا الشهر</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">المواعيد القادمة</CardTitle>
              <Calendar className="h-4 w-4 text-blue-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">3</div>
              <p className="text-xs text-muted-foreground">خلال الأسبوعين القادمين</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">نقاط الصحة</CardTitle>
              <Award className="h-4 w-4 text-purple-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">1,250</div>
              <p className="text-xs text-muted-foreground">المستوى: ذهبي</p>
            </CardContent>
          </Card>

          <Card className="bg-gradient-to-br from-blue-500 to-purple-600 text-white">
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">الذكاء الاصطناعي</CardTitle>
              <MessageCircle className="h-4 w-4 text-white" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">24/7</div>
              <Button 
                variant="secondary" 
                size="sm" 
                className="mt-2 w-full text-blue-600"
                onClick={handleAiChat}
              >
                تحدث الآن
              </Button>
            </CardContent>
          </Card>
        </div>

        {/* Notifications Banner */}
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-8">
          <div className="flex items-center space-x-3 space-x-reverse">
            <Bell className="h-5 w-5 text-blue-600" />
            <div>
              <h3 className="font-medium text-blue-900">تنبيهات جديدة</h3>
              <p className="text-blue-700 text-sm">لديك 2 تنبيه غير مقروء</p>
            </div>
          </div>
        </div>

        {/* Language Test Component */}
        <div className="mb-8">
          <LanguageTest />
        </div>

        {/* Main Tabs */}
        <Tabs defaultValue="trends" className="space-y-6" onValueChange={setActiveTab}>
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="trends">الاتجاهات</TabsTrigger>
            <TabsTrigger value="goals">الأهداف</TabsTrigger>
            <TabsTrigger value="schedule">الجدول</TabsTrigger>
            <TabsTrigger value="community">المجتمع</TabsTrigger>
          </TabsList>

          {/* Trends Tab */}
          <TabsContent value="trends">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <TrendingUp className="h-5 w-5 mr-2" />
                  اتجاهات النتائج الصحية
                </CardTitle>
                <CardDescription>بيانات شهرية للسكر، الكوليسترول، والهيموجلوبين</CardDescription>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={400}>
                  <LineChart data={healthData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="month" />
                    <YAxis />
                    <Tooltip />
                    <Line type="monotone" dataKey="glucose" stroke="#8884d8" name="السكر" strokeWidth={2} dot={{ r: 4 }} />
                    <Line type="monotone" dataKey="cholesterol" stroke="#82ca9d" name="الكوليسترول" strokeWidth={2} dot={{ r: 4 }} />
                    <Line type="monotone" dataKey="hemoglobin" stroke="#ffc658" name="الهيموجلوبين" strokeWidth={2} dot={{ r: 4 }} />
                  </LineChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>

            {/* Daily Stats Chart */}
            <Card className="mt-6">
              <CardHeader>
                <CardTitle className="flex items-center">
                  <BarChart2 className="h-5 w-5 mr-2" />
                  الإحصائيات اليومية
                </CardTitle>
                <CardDescription>مؤشرات صحية يومية (السابع أيام)</CardDescription>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={300}>
                  <AreaChart data={dailyStats}>
                    <defs>
                      <linearGradient id="colorGlucose" x1="0" y1="0" x2="0" y2="1">
                        <stop stopColor="#8884d8" stopOpacity={0.8} />
                        <stop stopColor="#8884d8" stopOpacity={0.2} />
                      </linearGradient>
                      <linearGradient id="colorSteps" x1="0" y1="0" x2="0" y2="1">
                        <stop stopColor="#82ca9d" stopOpacity={0.8} />
                        <stop stopColor="#82ca9d" stopOpacity={0.2} />
                      </linearGradient>
                      <linearGradient id="colorWater" x1="0" y1="0" x2="0" y2="1">
                        <stop stopColor="#ffc658" stopOpacity={0.8} />
                        <stop stopColor="#ffc658" stopOpacity={0.2} />
                      </linearGradient>
                    </defs>
                    <XAxis dataKey="date" tickFormatter={(date) => new Date(date).getDate()} />
                    <YAxis />
                    <CartesianGrid strokeDasharray="3 3" />
                    <Tooltip />
                    <Area type="monotone" dataKey="glucose" stroke="#8884d8" fillOpacity={1} fill="url(#colorGlucose)" name="السكر" />
                    <Area type="monotone" dataKey="steps" stroke="#82ca9d" fillOpacity={1} fill="url(#colorSteps)" name="الخطوات" />
                    <Area type="monotone" dataKey="water" stroke="#ffc658" fillOpacity={1} fill="url(#colorWater)" name="الماء" />
                  </AreaChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>

            {/* AI Insights Section */}
            <Card className="mt-6">
              <CardHeader>
                <CardTitle className="flex items-center">
                  <BookOpen className="h-5 w-5 mr-2" />
                  تحليلات الذكاء الاصطناعي
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {aiInsights.map((insight) => (
                    <div key={insight.id} className={`p-4 rounded-lg border ${
                      insight.severity === 'ممتاز' ? 'bg-green-50 border-green-200' :
                      insight.severity === 'جيد' ? 'bg-yellow-50 border-yellow-200' :
                      'bg-red-50 border-red-200'
                    }`}>
                      <div className="flex items-center justify-between mb-2">
                        <h4 className="font-medium">{insight.title}</h4>
                        <Badge variant={
                          insight.severity === 'ممتاز' ? 'success' :
                          insight.severity === 'جيد' ? 'warning' : 'destructive'
                        }>
                          {insight.severity}
                        </Badge>
                      </div>
                      <p className="text-sm text-gray-600">{insight.description}</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Goals Tab */}
          <TabsContent value="goals">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {healthGoals.map((goal, index) => (
                <Card key={index}>
                  <CardHeader>
                    <CardTitle className="flex items-center text-base">
                      {goal.icon}
                      {goal.title}
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      <div className="flex justify-between text-sm">
                        <span>الحالي: {goal.current} {goal.unit}</span>
                        <span>الهدف: {goal.target} {goal.unit}</span>
                      </div>
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div 
                          className="bg-medical-blue h-2 rounded-full transition-all duration-300"
                          style={{ width: `${goal.progress}%` }}
                        ></div>
                      </div>
                      <div className="text-center text-sm text-gray-600">
                        {goal.progress}% مكتمل
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          {/* Schedule Tab */}
          <TabsContent value="schedule">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Calendar className="h-5 w-5 mr-2" />
                  المواعيد والفحوصات القادمة
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {upcomingTests.map((test, index) => (
                    <div key={index} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center space-x-4 space-x-reverse">
                        <Bell className="h-5 w-5 text-blue-600" />
                        <div>
                          <h3 className="font-medium">{test.name}</h3>
                          <p className="text-sm text-gray-500">{test.date} - {test.type}</p>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2 space-x-reverse">
                        <Badge 
                          variant={
                            test.priority === 'عالي' ? 'destructive' : 
                            test.priority === 'متوسط' ? 'default' : 'secondary'
                          }
                        >
                          {test.priority}
                        </Badge>
                        <Button size="sm" variant="outline">تذكيرني</Button>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Recent Activities */}
            <Card className="mt-6">
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Activity className="h-5 w-5 mr-2" />
                  الأنشطة الأخيرة
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {recentActivities.map((activity) => (
                    <div key={activity.id} className="flex items-center justify-between p-3 border rounded-lg hover:bg-gray-50 transition-colors">
                      <div className="flex items-center space-x-3 space-x-reverse">
                        <div className={`w-2 h-2 rounded-full ${
                          activity.status === 'ممتاز' ? 'bg-green-500' :
                          activity.status === 'مكتمل' ? 'bg-blue-500' : 'bg-gray-400'
                        }`} />
                        <div>
                          <p className="font-medium">{activity.name}</p>
                          <p className="text-sm text-gray-500">{activity.type} • {activity.date}</p>
                        </div>
                      </div>
                      <Badge variant={
                        activity.status === 'ممتاز' ? 'success' :
                        activity.status === 'مكتمل' ? 'default' : 'secondary'
                      }>
                        {activity.status}
                      </Badge>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Calendar Component */}
            <Card className="mt-6">
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Calendar className="h-5 w-5 mr-2" />
                  التقويم الشهري
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-7 gap-1 p-2 bg-gray-100 rounded-lg">
                  {['الأحد', 'الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'].map((day) => (
                    <div key={day} className="text-center text-sm font-medium text-gray-600">{day}</div>
                  ))}
                  {[...Array(31)].map((_, i) => {
                    const date = new Date(2025, 6, i + 1); // يوليو 2025
                    const isToday = date.toDateString() === new Date().toDateString();
                    return (
                      <div
                        key={i}
                        className={`text-center py-1 px-1 rounded cursor-pointer transition-colors ${
                          isToday ? 'bg-blue-500 text-white' : 'hover:bg-gray-200'
                        }`}
                      >
                        {i + 1}
                      </div>
                    );
                  })}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Community Tab */}
          <TabsContent value="community">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Users className="h-5 w-5 mr-2" />
                  مجتمع الصحة
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-6">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="p-4 bg-blue-50 rounded-lg">
                      <h3 className="font-medium text-blue-900 mb-2">تحدي الشهر</h3>
                      <p className="text-blue-700 text-sm mb-3">تحسين مستوى السكر في الدم</p>
                      <div className="flex items-center justify-between">
                        <span className="text-sm">45 مشارك</span>
                        <Button size="sm" variant="outline">انضم الآن</Button>
                      </div>
                    </div>
                    
                    <div className="p-4 bg-green-50 rounded-lg">
                      <h3 className="font-medium text-green-900 mb-2">مجموعة الدعم</h3>
                      <p className="text-green-700 text-sm mb-3">مرضى السكري - دعم متبادل</p>
                      <div className="flex items-center justify-between">
                        <span className="text-sm">128 عضو</span>
                        <Button size="sm" variant="outline">شارك</Button>
                      </div>
                    </div>
                  </div>

                  <div className="border rounded-lg p-4">
                    <h3 className="font-medium mb-3">نصائح اليوم</h3>
                    <div className="space-y-3">
                      <div className="flex items-start space-x-3 space-x-reverse">
                        <Heart className="h-5 w-5 text-red-500 mt-0.5" />
                        <div>
                          <p className="text-sm font-medium">نصيحة تغذية</p>
                          <p className="text-sm text-gray-600">تناول الخضروات الورقية يساعد في تحسين مستوى الحديد</p>
                        </div>
                      </div>

                      <div className="flex items-start space-x-3 space-x-reverse">
                        <Activity className="h-5 w-5 text-blue-500 mt-0.5" />
                        <div>
                          <p className="text-sm font-medium">نصيحة رياضية</p>
                          <p className="text-sm text-gray-600">المشي 30 دقيقة يومياً يحسن من صحة القلب</p>
                        </div>
                      </div>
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

export default Dashboard;