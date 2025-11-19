
import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { 
  Calendar, 
  Clock, 
  MapPin, 
  Bell,
  Plus,
  Edit,
  Trash2,
  AlertCircle,
  CheckCircle
} from 'lucide-react';

const ScheduledTests = () => {
  const [selectedTab, setSelectedTab] = useState('upcoming');

  const scheduledTests = [
    {
      id: '1',
      testName: 'فحص دوري شامل',
      date: '2024-07-10',
      time: '09:00',
      location: 'مختبر الديوانية المركزي',
      status: 'مؤكد',
      priority: 'عالي',
      reminders: ['يوم واحد قبل', 'ساعة واحدة قبل'],
      notes: 'صيام 12 ساعة مطلوب'
    },
    {
      id: '2',
      testName: 'فحص السكر التراكمي',
      date: '2024-07-15',
      time: '10:30',
      location: 'مختبر الديوانية الحديث',
      status: 'في انتظار التأكيد',
      priority: 'متوسط',
      reminders: ['يوم واحد قبل'],
      notes: ''
    },
    {
      id: '3',
      testName: 'تحليل وظائف الكبد',
      date: '2024-07-20',
      time: '11:00',
      location: 'مختبر الديوانية المركزي',
      status: 'مؤكد',
      priority: 'عادي',
      reminders: ['يومين قبل', 'يوم واحد قبل'],
      notes: 'تجنب الأدوية 24 ساعة قبل الفحص'
    }
  ];

  const pastTests = [
    {
      id: '4',
      testName: 'فحص الكوليسترول',
      date: '2024-06-25',
      time: '08:30',
      location: 'مختبر الديوانية المركزي',
      status: 'مكتمل',
      priority: 'متوسط',
      completed: true
    },
    {
      id: '5',
      testName: 'تحليل الغدة الدرقية',
      date: '2024-06-20',
      time: '09:15',
      location: 'مختبر الديوانية الحديث',
      status: 'مكتمل',
      priority: 'عالي',
      completed: true
    }
  ];

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'مؤكد': return 'bg-green-100 text-green-800';
      case 'في انتظار التأكيد': return 'bg-yellow-100 text-yellow-800';
      case 'ملغي': return 'bg-red-100 text-red-800';
      case 'مكتمل': return 'bg-blue-100 text-blue-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'عالي': return 'bg-red-100 text-red-800';
      case 'متوسط': return 'bg-yellow-100 text-yellow-800';
      case 'عادي': return 'bg-blue-100 text-blue-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const upcomingTests = scheduledTests.filter(test => new Date(test.date) >= new Date());
  const todayTests = scheduledTests.filter(test => test.date === new Date().toISOString().split('T')[0]);

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-6xl mx-auto">
        <div className="mb-8">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center">
              <Calendar className="h-8 w-8 text-medical-blue mr-3" />
              <h1 className="text-3xl font-bold text-gray-900">التحاليل المجدولة</h1>
            </div>
            <Button>
              <Plus className="h-4 w-4 mr-2" />
              جدولة تحليل جديد
            </Button>
          </div>
          <p className="text-gray-600">إدارة مواعيد تحاليلك والتذكيرات</p>
        </div>

        <Tabs value={selectedTab} onValueChange={setSelectedTab} className="space-y-6">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="today">اليوم ({todayTests.length})</TabsTrigger>
            <TabsTrigger value="upcoming">القادمة ({upcomingTests.length})</TabsTrigger>
            <TabsTrigger value="past">السابقة ({pastTests.length})</TabsTrigger>
            <TabsTrigger value="all">الكل ({scheduledTests.length + pastTests.length})</TabsTrigger>
          </TabsList>

          <TabsContent value="today">
            <div className="space-y-4">
              {todayTests.length === 0 ? (
                <Card>
                  <CardContent className="text-center py-12">
                    <Calendar className="h-12 w-12 text-gray-300 mx-auto mb-4" />
                    <h3 className="text-lg font-medium text-gray-500 mb-2">لا توجد تحاليل اليوم</h3>
                    <p className="text-gray-400">لا توجد تحاليل مجدولة لهذا اليوم</p>
                  </CardContent>
                </Card>
              ) : (
                todayTests.map((test) => (
                  <TestCard key={test.id} test={test} showActions={true} />
                ))
              )}
            </div>
          </TabsContent>

          <TabsContent value="upcoming">
            <div className="space-y-4">
              {upcomingTests.map((test) => (
                <TestCard key={test.id} test={test} showActions={true} />
              ))}
            </div>
          </TabsContent>

          <TabsContent value="past">
            <div className="space-y-4">
              {pastTests.map((test) => (
                <TestCard key={test.id} test={test} showActions={false} />
              ))}
            </div>
          </TabsContent>

          <TabsContent value="all">
            <div className="space-y-4">
              <div className="space-y-2">
                <h3 className="text-lg font-medium text-gray-700 mb-4">التحاليل القادمة</h3>
                {upcomingTests.map((test) => (
                  <TestCard key={test.id} test={test} showActions={true} />
                ))}
              </div>
              
              <div className="space-y-2 mt-8">
                <h3 className="text-lg font-medium text-gray-700 mb-4">التحاليل السابقة</h3>
                {pastTests.map((test) => (
                  <TestCard key={test.id} test={test} showActions={false} />
                ))}
              </div>
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

const TestCard = ({ test, showActions }: { test: any; showActions: boolean }) => {
  return (
    <Card className="hover:shadow-md transition-shadow">
      <CardContent className="p-6">
        <div className="flex items-center justify-between">
          <div className="flex-1">
            <div className="flex items-center mb-3">
              <div className="flex items-center space-x-2 space-x-reverse">
                <h3 className="text-lg font-medium">{test.testName}</h3>
                {test.status === 'مؤكد' && <CheckCircle className="h-4 w-4 text-green-500" />}
                {test.status === 'في انتظار التأكيد' && <AlertCircle className="h-4 w-4 text-yellow-500" />}
              </div>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
              <div className="space-y-2">
                <div className="flex items-center text-sm text-gray-600">
                  <Calendar className="h-4 w-4 mr-2" />
                  <span>{test.date}</span>
                </div>
                <div className="flex items-center text-sm text-gray-600">
                  <Clock className="h-4 w-4 mr-2" />
                  <span>{test.time}</span>
                </div>
                <div className="flex items-center text-sm text-gray-600">
                  <MapPin className="h-4 w-4 mr-2" />
                  <span>{test.location}</span>
                </div>
              </div>

              <div className="space-y-2">
                <div className="flex items-center gap-2">
                  <Badge className={`${test.status ? getStatusColor(test.status) : ''}`}>
                    {test.status}
                  </Badge>
                  <Badge className={`${test.priority ? getPriorityColor(test.priority) : ''}`}>
                    {test.priority}
                  </Badge>
                </div>
                
                {test.reminders && test.reminders.length > 0 && (
                  <div className="flex items-center text-sm text-gray-600">
                    <Bell className="h-4 w-4 mr-2" />
                    <span>{test.reminders.join('، ')}</span>
                  </div>
                )}
              </div>
            </div>

            {test.notes && (
              <div className="text-sm text-gray-600 bg-gray-50 p-3 rounded-md mb-4">
                <span className="font-medium">ملاحظات: </span>
                {test.notes}
              </div>
            )}
          </div>

          {showActions && (
            <div className="flex items-center gap-2 ml-4">
              <Button variant="outline" size="sm">
                <Edit className="h-4 w-4 mr-2" />
                تعديل
              </Button>
              <Button variant="outline" size="sm">
                <Trash2 className="h-4 w-4 mr-2" />
                إلغاء
              </Button>
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
};

// Helper functions (moved outside component to avoid recreation)
const getStatusColor = (status: string) => {
  switch (status) {
    case 'مؤكد': return 'bg-green-100 text-green-800';
    case 'في انتظار التأكيد': return 'bg-yellow-100 text-yellow-800';
    case 'ملغي': return 'bg-red-100 text-red-800';
    case 'مكتمل': return 'bg-blue-100 text-blue-800';
    default: return 'bg-gray-100 text-gray-800';
  }
};

const getPriorityColor = (priority: string) => {
  switch (priority) {
    case 'عالي': return 'bg-red-100 text-red-800';
    case 'متوسط': return 'bg-yellow-100 text-yellow-800';
    case 'عادي': return 'bg-blue-100 text-blue-800';
    default: return 'bg-gray-100 text-gray-800';
  }
};

export default ScheduledTests;
