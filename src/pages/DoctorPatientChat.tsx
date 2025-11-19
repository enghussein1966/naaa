import React from 'react';
import DoctorPatientChat from '@/components/Chat/DoctorPatientChat';

const DoctorPatientChatPage = () => {
  return (
    <div className="container mx-auto p-4 md:p-8">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">الدردشة المباشرة بين الطبيب والمريض</h1>
        <p className="text-gray-600">تواصل مباشر وآمن بين الأطباء والمرضى</p>
      </div>
      
      <DoctorPatientChat />
    </div>
  );
};

export default DoctorPatientChatPage;