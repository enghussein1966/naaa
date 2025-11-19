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
  Bell, 
  Search,
  Filter,
  RefreshCw,
  Eye,
  Edit,
  Plus,
  Stethoscope,
  Heart,
  Calendar,
  TrendingUp
} from 'lucide-react';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const DoctorDashboard = () => {
  const [patients, setPatients] = useState([]);
  const [analyses, setAnalyses] = useState([]);
  const [appointments, setAppointments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedTab, setSelectedTab] = useState('overview');

  // Mock data for demonstration
  const mockPatients = [
    { id: 1, name: 'أحمد محمد', age: 45, lastVisit: '2025-06-15', status: 'stable', risk: 'medium' },
    { id: 2, name: 'فاطمة علي', age: 32, lastVisit: '2025-06-18', status: 'improving', risk: 'low' },
    { id: 3, name: 'خالد عبدالله', age: 58, lastVisit: '2025-06-10', status: 'critical', risk: 'high' },
    { id: 4, name: 'سارة حسن', age: 28, lastVisit: '2025-06-20', status: 'stable', risk: 'low' },
  ];

  const mockAnalyses = [
    { id: 1, patient: 'أحمد محمد', type: 'تحليل الدم', date: '2025-06-15', status: 'completed', aiRisk: 0.75 },
    { id: 2, patient: 'فاطمة علي', type: 'صورة الأشعة', date: '2025-06-18', status: 'pending', aiRisk: 0.2 },
    { id: 3, patient: 'خالد عبدالله', type: 'تحليل القلب', date: '2025-06-10', status: 'completed', aiRisk: 0.92 },
  ];

  const mockAppointments = [
    { id: 1, patient: 'أحمد محمد', time: '09:00', type: 'متابعة عادية' },
    { id: 2, patient: 'فاطمة علي', time: '10:30', type: 'استشارة أولية' },
    { id: 3, patient: 'خالد عبدالله', time: '14:00', type: 'مراجعة طارئة' },
  ];

  const patientStats = [
    { month: 'يناير', patients: 45, analyses: 120 },
    { month: 'فبراير', patients: 52, analyses: 145 },
    { month: 'مارس', patients: 48, analyses: 138 },
    { month: 'أبريل', patients: 61, analyses: 165 },
    { month: 'مايو', patients: 55, analyses: 152 },
    { month: 'يونيو', patients: 67, analyses: 178 },
  ];

  const riskDistribution = [
    { name: 'منخفض', value: 65 },
    { name: 'متوسط', value: 25 },
    { name: 'مرتفع', value: 10 },
  ];

  useEffect(() => {
    // Simulate loading data
    setTimeout(() => {
      setPatients(mockPatients);
      setAnalyses(mockAnalyses);
      setAppointments(mockAppointments);
      setLoading(false);
    }, 1000);
  }, []);

  const filteredPatients = patients.filter(patient => 
    patient.name.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const getRiskBadge = (risk) => {
    switch(risk) {
      case 'low': return <Badge variant="secondary" className="bg-green-100 text-green-800">منخفض</Badge>;
      case 'medium': return <Badge variant="secondary" className="bg-yellow-100 text-yellow-800">متوسط</Badge>;
      case 'high': return <Badge variant="secondary" className="bg-red-100 text-red-800">مرتفع</Badge>;
      default: return <Badge variant="secondary">{risk}</Badge>;
    }
  };

  const getStatusBadge = (status) => {
    switch(status) {
      case 'stable': return <Badge variant="secondary" className="bg-blue-100 text-blue-800">مستقر</Badge>;
      case 'improving': return <Badge variant="secondary" className="bg-green-100 text-green-800">متحسن</Badge>;
      case 'critical': return <Badge variant="secondary" className="bg-red-100 text-red-800">حرج</Badge>;
      default: return <Badge variant="secondary">{status}</Badge>;
    }
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2 flex items-center">
            <Stethoscope className="h-8 w-8 mr-3 text-medical-blue" />
            لوحة تحكم الطبيب
          </h1>
          <p className="text-gray-600">إدارة المرضى والفحوصات الطبية</p>
        </div>

        {/* Quick Stats */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">إجمالي المرضى</CardTitle>
              <Users className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">1,247</div>
              <p className="text-xs text-muted-foreground">+12% من الشهر الماضي</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">التحاليل المكتملة</CardTitle>
              <FileText className="h-4 w-4 text-green-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">3,892</div>
              <p className="text-xs text-muted-foreground">+8% هذا الأسبوع</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">المواعيد اليوم</CardTitle>
              <Calendar className="h-4 w-4 text-blue-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">12</div>
              <p className="text-xs text-muted-foreground">3 متبقي</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">المرضى بمخاطر عالية</CardTitle>
              <Heart className="h-4 w-4 text-red-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">24</div>
              <p className="text-xs text-muted-foreground">تحت المتابعة</p>
            </CardContent>
          </Card>
        </div>

        <Tabs value={selectedTab} onValueChange={setSelectedTab} className="space-y-6">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="overview">نظرة عامة</TabsTrigger>
            <TabsTrigger value="patients">المرضى</TabsTrigger>
            <TabsTrigger value="analyses">التحاليل</TabsTrigger>
            <TabsTrigger value="schedule">الجدول</TabsTrigger>
          </TabsList>

          <TabsContent value="overview">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Patient Statistics Chart */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <TrendingUp className="h-5 w-5 mr-2" />
                    إحصائيات المرضى
                  </CardTitle>
                  <CardDescription>عدد المرضى والتحاليل على مدار الأشهر</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <LineChart data={patientStats}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="month" />
                      <YAxis />
                      <Tooltip />
                      <Line type="monotone" dataKey="patients" stroke="#3b82f6" name="المرضى" />
                      <Line type="monotone" dataKey="analyses" stroke="#10b981" name="التحاليل" />
                    </LineChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              {/* Risk Distribution */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Activity className="h-5 w-5 mr-2" />
                    توزيع مستوى المخاطر
                  </CardTitle>
                  <CardDescription>نسبة المرضى حسب مستوى المخاطر</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={riskDistribution}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="name" />
                      <YAxis />
                      <Tooltip />
                      <Bar dataKey="value" fill="#8884d8" name="النسبة %" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="patients">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <div className="flex items-center">
                    <Users className="h-5 w-5 mr-2" />
                    قائمة المرضى
                  </div>
                  <div className="flex items-center space-x-2 space-x-reverse">
                    <div className="relative">
                      <Search className="h-4 w-4 absolute right-3 top-3 text-gray-400" />
                      <Input
                        placeholder="البحث عن مريض..."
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
                <CardDescription>إدارة ملفات المرضى والمتابعة الطبية</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {filteredPatients.map((patient) => (
                    <div key={patient.id} className="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50">
                      <div className="flex items-center space-x-4 space-x-reverse">
                        <div className="h-10 w-10 rounded-full bg-medical-blue flex items-center justify-center text-white">
                          {patient.name.charAt(0)}
                        </div>
                        <div>
                          <h3 className="font-medium">{patient.name}</h3>
                          <p className="text-sm text-gray-500">العمر: {patient.age} سنة</p>
                        </div>
                      </div>
                      <div className="flex items-center space-x-4 space-x-reverse">
                        <div className="text-right">
                          <p className="text-sm">آخر زيارة: {patient.lastVisit}</p>
                          <div className="flex items-center space-x-2 space-x-reverse mt-1">
                            {getStatusBadge(patient.status)}
                            {getRiskBadge(patient.risk)}
                          </div>
                        </div>
                        <div className="flex space-x-2 space-x-reverse">
                          <Button variant="outline" size="sm">
                            <Eye className="h-4 w-4 ml-1" />
                            عرض
                          </Button>
                          <Button variant="outline" size="sm">
                            <Edit className="h-4 w-4 ml-1" />
                            تعديل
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
                    <FileText className="h-5 w-5 mr-2" />
                    التحاليل الطبية
                  </div>
                  <Button>
                    <Plus className="h-4 w-4 ml-2" />
                    تحليل جديد
                  </Button>
                </CardTitle>
                <CardDescription>إدارة التحاليل الطبية والنتائج</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {analyses.map((analysis) => (
                    <div key={analysis.id} className="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50">
                      <div>
                        <h3 className="font-medium">{analysis.patient}</h3>
                        <p className="text-sm text-gray-500">{analysis.type} - {analysis.date}</p>
                      </div>
                      <div className="flex items-center space-x-4 space-x-reverse">
                        <div className="text-right">
                          <Badge variant={analysis.status === 'completed' ? 'secondary' : 'outline'}>
                            {analysis.status === 'completed' ? 'مكتمل' : 'قيد الانتظار'}
                          </Badge>
                          <p className="text-sm mt-1">مخاطرة الذكاء الاصطناعي: {(analysis.aiRisk * 100).toFixed(0)}%</p>
                        </div>
                        <Button variant="outline" size="sm">
                          <Eye className="h-4 w-4 ml-1" />
                          عرض النتائج
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="schedule">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <div className="flex items-center">
                    <Calendar className="h-5 w-5 mr-2" />
                    جدول المواعيد
                  </div>
                  <Button>
                    <Plus className="h-4 w-4 ml-2" />
                    موعد جديد
                  </Button>
                </CardTitle>
                <CardDescription>إدارة مواعيد المرضى والزيارات</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {appointments.map((appointment) => (
                    <div key={appointment.id} className="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50">
                      <div className="flex items-center space-x-4 space-x-reverse">
                        <div className="h-10 w-10 rounded-full bg-green-100 flex items-center justify-center text-green-600">
                          {appointment.time}
                        </div>
                        <div>
                          <h3 className="font-medium">{appointment.patient}</h3>
                          <p className="text-sm text-gray-500">{appointment.type}</p>
                        </div>
                      </div>
                      <div className="flex space-x-2 space-x-reverse">
                        <Button variant="outline" size="sm">
                          <Eye className="h-4 w-4 ml-1" />
                          عرض الملف
                        </Button>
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

export default DoctorDashboard;