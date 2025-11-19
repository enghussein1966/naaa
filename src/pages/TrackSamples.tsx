
import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { 
  Package, 
  Search, 
  MapPin, 
  Clock,
  CheckCircle,
  Truck,
  AlertCircle,
  RefreshCw
} from 'lucide-react';

const TrackSamples = () => {
  const [trackingId, setTrackingId] = useState('');

  const sampleStatuses = [
    {
      id: 'TS-2024-001',
      patientName: 'أحمد محمد',
      testType: 'تحليل دم شامل',
      status: 'في المعمل',
      currentLocation: 'مختبر الديوانية المركزي',
      estimatedCompletion: '2024-07-04 14:00',
      progress: 75,
      timeline: [
        { step: 'تم الاستلام', time: '09:00', completed: true },
        { step: 'في الفحص', time: '10:30', completed: true },
        { step: 'قيد التحليل', time: '12:00', completed: true },
        { step: 'النتائج جاهزة', time: '14:00', completed: false },
      ]
    },
    {
      id: 'TS-2024-002',
      patientName: 'فاطمة علي',
      testType: 'فحص السكر',
      status: 'مكتمل',
      currentLocation: 'مختبر الديوانية الحديث',
      estimatedCompletion: '2024-07-03 16:00',
      progress: 100,
      timeline: [
        { step: 'تم الاستلام', time: '14:00', completed: true },
        { step: 'في الفحص', time: '14:30', completed: true },
        { step: 'قيد التحليل', time: '15:00', completed: true },
        { step: 'النتائج جاهزة', time: '16:00', completed: true },
      ]
    },
    {
      id: 'TS-2024-003',
      patientName: 'محمد سالم',
      testType: 'تحليل الكوليسترول',
      status: 'في الطريق',
      currentLocation: 'مركز التوزيع - الديوانية',
      estimatedCompletion: '2024-07-05 10:00',
      progress: 25,
      timeline: [
        { step: 'تم الاستلام', time: '08:00', completed: true },
        { step: 'في الفحص', time: '--:--', completed: false },
        { step: 'قيد التحليل', time: '--:--', completed: false },
        { step: 'النتائج جاهزة', time: '--:--', completed: false },
      ]
    }
  ];

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'مكتمل': return 'bg-green-100 text-green-800';
      case 'في المعمل': return 'bg-blue-100 text-blue-800';
      case 'في الطريق': return 'bg-yellow-100 text-yellow-800';
      case 'تأخير': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'مكتمل': return CheckCircle;
      case 'في المعمل': return Package;
      case 'في الطريق': return Truck;
      case 'تأخير': return AlertCircle;
      default: return Clock;
    }
  };

  const filteredSamples = trackingId 
    ? sampleStatuses.filter(sample => 
        sample.id.toLowerCase().includes(trackingId.toLowerCase()) ||
        sample.patientName.toLowerCase().includes(trackingId.toLowerCase())
      )
    : sampleStatuses;

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-6xl mx-auto">
        <div className="mb-8">
          <div className="flex items-center mb-4">
            <Package className="h-8 w-8 text-medical-blue mr-3" />
            <h1 className="text-3xl font-bold text-gray-900">تتبع العينات</h1>
          </div>
          <p className="text-gray-600">تابع حالة عيناتك ونتائج تحاليلك في الوقت الفعلي</p>
        </div>

        <div className="mb-6">
          <div className="flex gap-4">
            <div className="flex-1">
              <div className="relative">
                <Search className="absolute left-3 top-3 h-4 w-4 text-gray-400" />
                <Input
                  placeholder="ابحث برقم التتبع أو اسم المريض..."
                  value={trackingId}
                  onChange={(e) => setTrackingId(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>
            <Button variant="outline">
              <RefreshCw className="h-4 w-4 mr-2" />
              تحديث
            </Button>
          </div>
        </div>

        <div className="space-y-6">
          {filteredSamples.map((sample) => {
            const StatusIcon = getStatusIcon(sample.status);
            
            return (
              <Card key={sample.id} className="overflow-hidden">
                <CardHeader className="pb-3">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center">
                      <StatusIcon className="h-6 w-6 text-medical-blue mr-3" />
                      <div>
                        <CardTitle className="text-lg">{sample.id}</CardTitle>
                        <p className="text-sm text-gray-600 mt-1">
                          {sample.patientName} - {sample.testType}
                        </p>
                      </div>
                    </div>
                    <Badge className={getStatusColor(sample.status)}>
                      {sample.status}
                    </Badge>
                  </div>
                </CardHeader>
                
                <CardContent>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="space-y-4">
                      <div className="flex items-center">
                        <MapPin className="h-4 w-4 text-gray-500 mr-2" />
                        <span className="text-sm">
                          <span className="font-medium">الموقع الحالي:</span> {sample.currentLocation}
                        </span>
                      </div>
                      
                      <div className="flex items-center">
                        <Clock className="h-4 w-4 text-gray-500 mr-2" />
                        <span className="text-sm">
                          <span className="font-medium">الوقت المتوقع:</span> {sample.estimatedCompletion}
                        </span>
                      </div>

                      <div className="space-y-2">
                        <div className="flex justify-between text-sm">
                          <span>التقدم</span>
                          <span>{sample.progress}%</span>
                        </div>
                        <div className="w-full bg-gray-200 rounded-full h-2">
                          <div 
                            className="bg-medical-blue h-2 rounded-full transition-all duration-300"
                            style={{ width: `${sample.progress}%` }}
                          ></div>
                        </div>
                      </div>
                    </div>

                    <div className="space-y-3">
                      <h4 className="font-medium text-sm text-gray-700">مراحل التحليل:</h4>
                      <div className="space-y-3">
                        {sample.timeline.map((step, index) => (
                          <div key={index} className="flex items-center">
                            <div className={`w-3 h-3 rounded-full mr-3 ${
                              step.completed ? 'bg-green-500' : 'bg-gray-300'
                            }`}></div>
                            <div className="flex-1">
                              <div className="flex justify-between items-center">
                                <span className={`text-sm ${
                                  step.completed ? 'text-gray-900' : 'text-gray-500'
                                }`}>
                                  {step.step}
                                </span>
                                <span className="text-xs text-gray-500">
                                  {step.time}
                                </span>
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>

                  <div className="flex justify-end mt-6 pt-4 border-t">
                    <div className="flex gap-2">
                      <Button variant="outline" size="sm">
                        تفاصيل أكثر
                      </Button>
                      {sample.status === 'مكتمل' && (
                        <Button size="sm">
                          عرض النتائج
                        </Button>
                      )}
                    </div>
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>

        {filteredSamples.length === 0 && (
          <Card>
            <CardContent className="text-center py-12">
              <Package className="h-12 w-12 text-gray-300 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-500 mb-2">لا توجد عينات للتتبع</h3>
              <p className="text-gray-400">لا توجد عينات تطابق البحث المطلوب</p>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
};

export default TrackSamples;
