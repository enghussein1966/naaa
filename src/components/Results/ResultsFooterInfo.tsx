
import React from 'react';
import { Button } from '@/components/ui/button';
import { Clock } from 'lucide-react';

const ResultsFooterInfo = () => (
  <div className="mt-8 bg-blue-50 border border-blue-200 p-6 rounded-lg flex items-center justify-between">
    <div className="flex items-center">
      <Clock className="h-5 w-5 text-medical-blue ml-2" />
      <span className="text-sm text-gray-600">تم تحديث النتائج: قبل 2 ساعة</span>
    </div>
    <Button className="bg-medical-blue hover:bg-blue-600">
      طلب استشارة طبيب
    </Button>
  </div>
);

export default ResultsFooterInfo;
