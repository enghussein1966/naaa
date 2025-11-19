import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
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
  FileText,
  Pill,
  Clock
} from 'lucide-react';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

const PatientDashboard = () => {
  const [healthData, setHealthData] = useState([]);
  const [upcomingTests, setUpcomingTests] = useState([]);
  const [healthGoals, setHealthGoals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedTab, setSelectedTab] = useState('overview');

  // Mock data for demonstration
  const mockHealthData = [
    { month: 'يناير', glucose: 110, cholesterol: 180, hemoglobin: 14.2 },
    { month: 'فبراير', glucose: 108, cholesterol: 175, hemoglobin: 14.5 },
    { month: 'مارس', glucose: 105, cholesterol: 170, hemoglobin: 14.8 },
    { month: 'أبريل', glucose: 102, cholesterol: 165, hemoglobin: 15.1 },
    { month: 'مايو', glucose: 100, cholesterol: 160, hemoglobin: 15.3 },
    { month: 'يونيو', glucose: 98, cholesterol: 155, hemoglobin: 15.5 },
  ];

  const mockUpcomingTests = [
    { id: 1, name: 'فحص السكر', date: '2025-07-10', priority: 'عالي', time: '09:00' },
    { id: 2, name: 'تحليل الكوليسترول', date: '2025-07-15', priority: 'متوسط', time: '14:30' },
    { id: 3, name: 'صورة دم كاملة', date: '2025-07-20', priority: 'منخفض', time: '10:15' },
  ];

  const mockHealthGoals = [
    { title: 'خفض السكر', current: 98, target: 90, unit: 'mg/dL', progress: 80 },
    { title: 'تحسين الكوليسترول', current: 155, target: 150, unit: 'mg/dL', progress: 90 },
    { title: 'زيادة الهيموجلوبين', current: 15.5, target: 16, unit: 'g/dL', progress: 97 },
  ];

  const mockMedications = [
    { id: 1, name: 'ميتفورمين', dosage: '500mg', frequency: 'مرتين يومياً', nextDose: '14:00' },
    { id: 2, name: 'أتورفاستاتين', dosage: '20mg', frequency: 'مرة يومياً', nextDose: '20:00' },
    { id: 3, name: 'أسبرين', dosage: '100mg', frequency: 'مرة يومياً', nextDose: '08:00' },
  ];

  const riskFactors = [
    { name: 'السكر', value: 25, color: '#8884d8' },
    { name: 'الضغط', value: 15, color: '#82ca9d' },
    { name: 'الوزن', value: 20, color: '#ffc658' },
    { name: 'التمارين', value: 10, color: '#ff8042' },
    { name: 'النوم', value: 30, color: '#0088fe' },
  ];

  useEffect(() => {
    // Simulate loading data
    setTimeout(() => {
      setHealthData(mockHealthData);
      setUpcomingTests(mockUpcomingTests);
      setHealthGoals(mockHealthGoals);
      setLoading(false);
    }, 1000);
  }, []);

  const getPriorityBadge = (priority) => {
    switch(priority) {
      case 'عالي': return <Badge variant="destructive">عالي</Badge>;
      case 'متوسط': return <Badge variant="secondary" className="bg-yellow-100 text-yellow-800">متوسط</Badge>;
      case 'منخفض': return <Badge variant="secondary" className="bg-green-100 text-green-800">منخفض</Badge>;
      default: return <Badge variant="secondary">{priority}</Badge>;
    }
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">لوحة التحكم الصحية</h1>
          <p className="text-gray-600">نظرة شاملة على صحتك وتقدمك</p>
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
                asChild
              >
                <Link to="/ai-chat">تحدث الآن</Link>
              </Button>
            </CardContent>
          </Card>
        </div>

        <Tabs value={selectedTab} onValueChange={setSelectedTab} className="space-y-6">
          <TabsList className="grid w-full grid-cols-5">
            <TabsTrigger value="overview">نظرة عامة</TabsTrigger>
            <TabsTrigger value="trends">الاتجاهات</TabsTrigger>
            <TabsTrigger value="goals">الأهداف</TabsTrigger>
            <TabsTrigger value="schedule">الجدول</TabsTrigger>
            <TabsTrigger value="medications">الأدوية</TabsTrigger>
          </TabsList>

          <TabsContent value="overview">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              {/* Health Trends */}
              <Card className="lg:col-span-2">
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <TrendingUp className="h-5 w-5 mr-2" />
                    اتجاهات النتائج الصحية
                  </CardTitle>
                  <CardDescription>تطور المؤشرات الصحية على مدار الأشهر</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <LineChart data={healthData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="month" />
                      <YAxis />
                      <Tooltip />
                      <Line type="monotone" dataKey="glucose" stroke="#8884d8" name="السكر" />
                      <Line type="monotone" dataKey="cholesterol" stroke="#82ca9d" name="الكوليسترول" />
                      <Line type="monotone" dataKey="hemoglobin" stroke="#ffc658" name="الهيموجلوبين" />
                    </LineChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Risk Factors */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Activity className="h-5 w-5 mr-2" />
                    عوامل المخاطرة
                  </CardTitle>
                  <CardDescription>تحليل عوامل المخاطرة الصحية</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <PieChart>
                      <Pie
                        data={riskFactors}
                        cx="50%"
                        cy="50%"
                        labelLine={false}
                        outerRadius={80}
                        fill="#8884d8"
                        dataKey="value"
                        label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                      >
                        {riskFactors.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.color} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="trends">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <TrendingUp className="h-5 w-5 mr-2" />
                  اتجاهات النتائج الصحية
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={400}>
                  <LineChart data={healthData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="month" />
                    <YAxis />
                    <Tooltip />
                    <Line type="monotone" dataKey="glucose" stroke="#8884d8" name="السكر" strokeWidth={2} />
                    <Line type="monotone" dataKey="cholesterol" stroke="#82ca9d" name="الكوليسترول" strokeWidth={2} />
                    <Line type="monotone" dataKey="hemoglobin" stroke="#ffc658" name="الهيموجلوبين" strokeWidth={2} />
                  </LineChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="goals">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {mockHealthGoals.map((goal, index) => (
                <Card key={index}>
                  <CardHeader>
                    <CardTitle className="flex items-center text-base">
                      <Target className="h-4 w-4 mr-2" />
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

          <TabsContent value="schedule">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <div className="flex items-center">
                    <Calendar className="h-5 w-5 mr-2" />
                    المواعيد والفحوصات القادمة
                  </div>
                  <Button size="sm">
                    <Plus className="h-4 w-4 ml-2" />
                    موعد جديد
                  </Button>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {mockUpcomingTests.map((test, index) => (
                    <div key={index} className="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50">
                      <div className="flex items-center space-x-4 space-x-reverse">
                        <div className="h-10 w-10 rounded-full bg-blue-100 flex items-center justify-center text-blue-600">
                          <Clock className="h-5 w-5" />
                        </div>
                        <div>
                          <h3 className="font-medium">{test.name}</h3>
                          <p className="text-sm text-gray-500">{test.date} - {test.time}</p>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2 space-x-reverse">
                        {getPriorityBadge(test.priority)}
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

          <TabsContent value="medications">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <div className="flex items-center">
                    <Pill className="h-5 w-5 mr-2" />
                    الأدوية والجرعات
                  </div>
                  <Button size="sm">
                    <Plus className="h-4 w-4 ml-2" />
                    دواء جديد
                  </Button>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {mockMedications.map((med, index) => (
                    <div key={index} className="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50">
                      <div className="flex items-center space-x-4 space-x-reverse">
                        <div className="h-10 w-10 rounded-full bg-green-100 flex items-center justify-center text-green-600">
                          <Pill className="h-5 w-5" />
                        </div>
                        <div>
                          <h3 className="font-medium">{med.name}</h3>
                          <p className="text-sm text-gray-500">{med.dosage} - {med.frequency}</p>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2 space-x-reverse">
                        <Badge variant="secondary" className="bg-blue-100 text-blue-800">
                          الجرعة التالية: {med.nextDose}
                        </Badge>
                        <Button variant="outline" size="sm">
                          <Edit className="h-4 w-4 ml-1" />
                          تعديل
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

export default PatientDashboard;