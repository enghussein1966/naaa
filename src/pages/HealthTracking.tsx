
import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { 
  Activity, 
  Heart, 
  Droplets, 
  Weight, 
  Thermometer,
  Clock,
  Plus,
  TrendingUp,
  TrendingDown,
  AlertCircle,
  CheckCircle,
  Calendar,
  Smartphone,
  Watch
} from 'lucide-react';
import { Line, Bar } from 'recharts';
import { ResponsiveContainer, LineChart, XAxis, YAxis, CartesianGrid, Tooltip, BarChart } from 'recharts';

const HealthTracking = () => {
  const [selectedMetric, setSelectedMetric] = useState('glucose');

  const healthMetrics = [
    {
      id: 'glucose',
      name: 'سكر الدم',
      value: 98,
      unit: 'mg/dL',
      status: 'normal',
      target: '70-100',
      icon: Droplets,
      color: 'blue',
      change: -2,
      data: [
        { time: '08:00', value: 95 },
        { time: '12:00', value: 110 },
        { time: '18:00', value: 98 },
        { time: '22:00', value: 92 }
      ]
    },
    {
      id: 'pressure',
      name: 'ضغط الدم',
      value: '120/80',
      unit: 'mmHg',
      status: 'normal',
      target: '<140/90',
      icon: Heart,
      color: 'red',
      change: 0,
      data: [
        { time: '08:00', systolic: 118, diastolic: 78 },
        { time: '12:00', systolic: 122, diastolic: 82 },
        { time: '18:00', systolic: 120, diastolic: 80 },
        { time: '22:00', systolic: 115, diastolic: 75 }
      ]
    },
    {
      id: 'weight',
      name: 'الوزن',
      value: 75,
      unit: 'كيلو',
      status: 'improving',
      target: '70-72',
      icon: Weight,
      color: 'green',
      change: -0.5,
      data: [
        { date: '2025-06-01', value: 76.5 },
        { date: '2025-06-15', value: 75.8 },
        { date: '2025-07-01', value: 75.0 }
      ]
    },
    {
      id: 'temperature',
      name: 'درجة الحرارة',
      value: 36.7,
      unit: '°م',
      status: 'normal',
      target: '36.1-37.2',
      icon: Thermometer,
      color: 'orange',
      change: 0.1,
      data: [
        { time: '08:00', value: 36.5 },
        { time: '12:00', value: 36.8 },
        { time: '18:00', value: 36.7 },
        { time: '22:00', value: 36.6 }
      ]
    }
  ];

  const medications = [
    {
      id: 1,
      name: 'ميتفورمين',
      dosage: '500 مجم',
      frequency: 'مرتين يومياً',
      nextDose: '14:00',
      taken: true,
      color: 'blue'
    },
    {
      id: 2,
      name: 'أسبرين',
      dosage: '75 مجم',
      frequency: 'مرة يومياً',
      nextDose: '20:00',
      taken: false,
      color: 'red'
    },
    {
      id: 3,
      name: 'فيتامين د',
      dosage: '1000 وحدة',
      frequency: 'مرة يومياً',
      nextDose: '09:00',
      taken: true,
      color: 'yellow'
    }
  ];

  const connectedDevices = [
    {
      id: 1,
      name: 'جهاز قياس السكر',
      type: 'glucose_monitor',
      status: 'connected',
      lastSync: '2025-07-03 10:30',
      battery: 85
    },
    {
      id: 2,
      name: 'ساعة ذكية',
      type: 'smartwatch',
      status: 'connected',
      lastSync: '2025-07-03 12:15',
      battery: 92
    },
    {
      id: 3,
      name: 'جهاز قياس الضغط',
      type: 'bp_monitor',
      status: 'disconnected',
      lastSync: '2025-07-02 18:45',
      battery: 0
    }
  ];

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'normal': return 'bg-green-100 text-green-800';
      case 'improving': return 'bg-blue-100 text-blue-800';
      case 'warning': return 'bg-yellow-100 text-yellow-800';
      case 'critical': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'normal': return CheckCircle;
      case 'improving': return TrendingUp;
      case 'warning': return AlertCircle;
      case 'critical': return AlertCircle;
      default: return Activity;
    }
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">تتبع الصحة</h1>
          <p className="text-gray-600">راقب مؤشراتك الصحية وتناول الأدوية</p>
        </div>

        <Tabs defaultValue="metrics" className="space-y-6">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="metrics">المؤشرات الصحية</TabsTrigger>
            <TabsTrigger value="medications">الأدوية</TabsTrigger>
            <TabsTrigger value="devices">الأجهزة المتصلة</TabsTrigger>
            <TabsTrigger value="reports">التقارير</TabsTrigger>
          </TabsList>

          <TabsContent value="metrics">
            <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
              {/* Metrics Cards */}
              <div className="lg:col-span-1 space-y-4">
                {healthMetrics.map((metric) => {
                  const IconComponent = metric.icon;
                  const StatusIcon = getStatusIcon(metric.status);
                  
                  return (
                    <Card 
                      key={metric.id}
                      className={`cursor-pointer transition-all ${
                        selectedMetric === metric.id ? 'ring-2 ring-medical-blue' : 'hover:shadow-md'
                      }`}
                      onClick={() => setSelectedMetric(metric.id)}
                    >
                      <CardContent className="p-4">
                        <div className="flex items-center justify-between mb-2">
                          <div className={`p-2 rounded-full bg-${metric.color}-100`}>
                            <IconComponent className={`h-4 w-4 text-${metric.color}-600`} />
                          </div>
                          <StatusIcon 
                            className={`h-4 w-4 ${
                              metric.status === 'normal' ? 'text-green-600' : 
                              metric.status === 'improving' ? 'text-blue-600' : 
                              'text-yellow-600'
                            }`} 
                          />
                        </div>
                        <h3 className="font-medium text-sm">{metric.name}</h3>
                        <div className="flex items-baseline">
                          <span className="text-2xl font-bold">{metric.value}</span>
                          <span className="text-sm text-gray-500 mr-1">{metric.unit}</span>
                        </div>
                        <div className="flex items-center justify-between mt-2">
                          <span className="text-xs text-gray-500">المعدل: {metric.target}</span>
                          <div className={`flex items-center text-xs ${
                            metric.change > 0 ? 'text-red-600' : 
                            metric.change < 0 ? 'text-green-600' : 'text-gray-600'
                          }`}>
                            {metric.change > 0 ? <TrendingUp className="h-3 w-3 mr-1" /> : 
                             metric.change < 0 ? <TrendingDown className="h-3 w-3 mr-1" /> : null}
                            {Math.abs(metric.change)}
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  );
                })}
              </div>

              {/* Chart */}
              <div className="lg:col-span-3">
                <Card>
                  <CardHeader>
                    <CardTitle>
                      {healthMetrics.find(m => m.id === selectedMetric)?.name} - اتجاه القراءات
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ResponsiveContainer width="100%" height={400}>
                      {selectedMetric === 'pressure' ? (
                        <BarChart data={healthMetrics.find(m => m.id === 'pressure')?.data}>
                          <CartesianGrid strokeDasharray="3 3" />
                          <XAxis dataKey="time" />
                          <YAxis />
                          <Tooltip />
                          <Bar dataKey="systolic" fill="#ef4444" name="الانقباضي" />
                          <Bar dataKey="diastolic" fill="#3b82f6" name="الانبساطي" />
                        </BarChart>
                      ) : (
                        <LineChart data={healthMetrics.find(m => m.id === selectedMetric)?.data}>
                          <CartesianGrid strokeDasharray="3 3" />
                          <XAxis dataKey={selectedMetric === 'weight' ? 'date' : 'time'} />
                          <YAxis />
                          <Tooltip />
                          <Line type="monotone" dataKey="value" stroke="#3b82f6" strokeWidth={2} name={healthMetrics.find(m => m.id === selectedMetric)?.name} />
                        </LineChart>
                      )}
                    </ResponsiveContainer>
                  </CardContent>
                </Card>
              </div>
            </div>

            {/* Quick Add */}
            <Card className="mt-6">
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Plus className="h-5 w-5 mr-2" />
                  إضافة قراءة جديدة
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  <div>
                    <label className="block text-sm font-medium mb-2">نوع القياس</label>
                    <select className="w-full p-2 border rounded-md">
                      <option>سكر الدم</option>
                      <option>ضغط الدم</option>
                      <option>الوزن</option>
                      <option>درجة الحرارة</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium mb-2">القيمة</label>
                    <Input placeholder="أدخل القيمة" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium mb-2">الوقت</label>
                    <Input type="time" />
                  </div>
                  <div className="flex items-end">
                    <Button className="w-full">حفظ القراءة</Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="medications">
            <div className="space-y-6">
              {/* Medication List */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center justify-between">
                    <span>أدويتي</span>
                    <Button size="sm">
                      <Plus className="h-4 w-4 mr-2" />
                      إضافة دواء
                    </Button>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {medications.map((med) => (
                      <div key={med.id} className="flex items-center justify-between p-4 border rounded-lg">
                        <div className="flex items-center space-x-4 space-x-reverse">
                          <div className={`w-4 h-4 rounded-full bg-${med.color}-500`}></div>
                          <div>
                            <h3 className="font-medium">{med.name}</h3>
                            <p className="text-sm text-gray-600">{med.dosage} - {med.frequency}</p>
                            <div className="flex items-center text-sm text-gray-500 mt-1">
                              <Clock className="h-4 w-4 mr-1" />
                              الجرعة التالية: {med.nextDose}
                            </div>
                          </div>
                        </div>
                        <div className="flex items-center space-x-2 space-x-reverse">
                          <Badge 
                            variant={med.taken ? "default" : "secondary"}
                            className={med.taken ? "bg-green-500" : "bg-gray-300"}
                          >
                            {med.taken ? "تم التناول" : "لم يتم"}
                          </Badge>
                          <Button size="sm" variant="outline">
                            {med.taken ? "إلغاء" : "تأكيد التناول"}
                          </Button>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>

              {/* Medication Schedule */}
              <Card>
                <CardHeader>
                  <CardTitle>جدول الأدوية اليوم</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {[
                      { time: '08:00', medication: 'فيتامين د', taken: true },
                      { time: '12:00', medication: 'ميتفورمين', taken: true },
                      { time: '14:00', medication: 'ميتفورمين', taken: false },
                      { time: '20:00', medication: 'أسبرين', taken: false },
                    ].map((schedule, index) => (
                      <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                        <div className="flex items-center space-x-3 space-x-reverse">
                          <div className={`w-3 h-3 rounded-full ${schedule.taken ? 'bg-green-500' : 'bg-gray-300'}`}></div>
                          <span className="font-medium">{schedule.time}</span>
                          <span className="text-gray-600">{schedule.medication}</span>
                        </div>
                        {!schedule.taken && (
                          <Button size="sm" variant="outline">
                            تأكيد
                          </Button>
                        )}
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="devices">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {connectedDevices.map((device) => (
                <Card key={device.id}>
                  <CardHeader>
                    <CardTitle className="flex items-center justify-between">
                      <div className="flex items-center">
                        {device.type === 'smartwatch' ? <Watch className="h-5 w-5 mr-2" /> :
                         device.type === 'glucose_monitor' ? <Droplets className="h-5 w-5 mr-2" /> :
                         <Heart className="h-5 w-5 mr-2" />}
                        <span className="text-base">{device.name}</span>
                      </div>
                      <Badge 
                        variant={device.status === 'connected' ? 'default' : 'secondary'}
                        className={device.status === 'connected' ? 'bg-green-500' : 'bg-red-500'}
                      >
                        {device.status === 'connected' ? 'متصل' : 'غير متصل'}
                      </Badge>
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      <div className="flex items-center justify-between text-sm">
                        <span className="text-gray-600">آخر مزامنة:</span>
                        <span>{device.lastSync}</span>
                      </div>
                      {device.battery > 0 && (
                        <div className="space-y-2">
                          <div className="flex items-center justify-between text-sm">
                            <span className="text-gray-600">البطارية:</span>
                            <span>{device.battery}%</span>
                          </div>
                          <Progress value={device.battery} className="h-2" />
                        </div>
                      )}
                      <div className="flex space-x-2 space-x-reverse pt-2">
                        <Button size="sm" className="flex-1">
                          {device.status === 'connected' ? 'مزامنة' : 'إعادة اتصال'}
                        </Button>
                        <Button size="sm" variant="outline" className="flex-1">
                          إعدادات
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}

              {/* Add Device Card */}
              <Card className="border-dashed border-2 border-gray-300 hover:border-medical-blue transition-colors cursor-pointer">
                <CardContent className="flex flex-col items-center justify-center h-full p-6">
                  <div className="p-4 bg-gray-100 rounded-full mb-4">
                    <Plus className="h-8 w-8 text-gray-600" />
                  </div>
                  <h3 className="font-medium text-gray-900 mb-2">إضافة جهاز جديد</h3>
                  <p className="text-sm text-gray-600 text-center">
                    اربط أجهزتك الصحية الذكية لتتبع تلقائي
                  </p>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="reports">
            <div className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle>تقرير صحي شهري</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                    <div className="text-center p-4 bg-blue-50 rounded-lg">
                      <h3 className="text-2xl font-bold text-blue-600">89%</h3>
                      <p className="text-blue-800">معدل الالتزام بالأدوية</p>
                    </div>
                    <div className="text-center p-4 bg-green-50 rounded-lg">
                      <h3 className="text-2xl font-bold text-green-600">92%</h3>
                      <p className="text-green-800">القراءات في المعدل الطبيعي</p>
                    </div>
                    <div className="text-center p-4 bg-purple-50 rounded-lg">
                      <h3 className="text-2xl font-bold text-purple-600">156</h3>
                      <p className="text-purple-800">إجمالي القراءات</p>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>التوصيات الطبية</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="p-4 bg-yellow-50 border-r-4 border-yellow-400">
                      <h4 className="font-medium text-yellow-800">تحسين نمط الحياة</h4>
                      <p className="text-yellow-700 text-sm mt-1">
                        ننصح بزيادة النشاط البدني لمدة 30 دقيقة يومياً لتحسين مستوى السكر
                      </p>
                    </div>
                    <div className="p-4 bg-blue-50 border-r-4 border-blue-400">
                      <h4 className="font-medium text-blue-800">مراجعة الأدوية</h4>
                      <p className="text-blue-700 text-sm mt-1">
                        يُنصح بمراجعة الطبيب لمناقشة إمكانية تعديل جرعة الميتفورمين
                      </p>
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

export default HealthTracking;
