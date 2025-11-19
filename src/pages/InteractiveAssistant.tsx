import React from 'react';
import InteractiveAssistantPanel from '@/components/AI/InteractiveAssistantPanel';

const InteractiveAssistant = () => {
  return (
    <div className="container mx-auto p-4 md:p-8">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">المساعد الطبي الذكي</h1>
        <p className="text-gray-600">تحدث مع المساعد الذكي لتحليل الحالات الطبية وطلب التوصيات</p>
      </div>
      
      <InteractiveAssistantPanel />
    </div>
  );
};

export default InteractiveAssistant;