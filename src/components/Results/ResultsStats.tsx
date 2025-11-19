
import React from 'react';
import { Card } from '@/components/ui/card';
import { Clock, FileText, Activity, Database } from 'lucide-react';

const ResultsStats = () => (
  <div className="flex flex-wrap gap-4 justify-center md:justify-start">
    <Card className="p-4 flex items-center w-40 border-medical-blue">
      <div className="h-10 w-10 bg-blue-100 rounded-full flex items-center justify-center mr-3">
        <Clock className="h-5 w-5 text-medical-blue" />
      </div>
      <div>
        <p className="text-xs text-gray-500">آخر تحديث</p>
        <p className="font-medium">قبل 2 ساعة</p>
      </div>
    </Card>
    <Card className="p-4 flex items-center w-40">
      <div className="h-10 w-10 bg-purple-100 rounded-full flex items-center justify-center mr-3">
        <Activity className="h-5 w-5 text-purple-600" />
      </div>
      <div>
        <p className="text-xs text-gray-500">حالة المريض</p>
        <p className="font-medium">تحتاج انتباه</p>
      </div>
    </Card>
    <Card className="p-4 flex items-center w-40">
      <div className="h-10 w-10 bg-green-100 rounded-full flex items-center justify-center mr-3">
        <FileText className="h-5 w-5 text-green-600" />
      </div>
      <div>
        <p className="text-xs text-gray-500">نوع التحليل</p>
        <p className="font-medium">دم شامل</p>
      </div>
    </Card>
    <Card className="p-4 flex items-center w-40">
      <div className="h-10 w-10 bg-amber-100 rounded-full flex items-center justify-center mr-3">
        <Database className="h-5 w-5 text-amber-600" />
      </div>
      <div>
        <p className="text-xs text-gray-500">عدد المؤشرات</p>
        <p className="font-medium">32 مؤشر</p>
      </div>
    </Card>
  </div>
);

export default ResultsStats;
