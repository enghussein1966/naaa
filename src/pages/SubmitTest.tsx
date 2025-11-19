
import React from 'react';
import Footer from '@/components/Layout/Footer';
import TestSubmissionForm from '@/components/Forms/TestSubmissionForm';

const SubmitTest = () => {
  return (
    <div className="min-h-screen flex flex-col bg-gray-50">
      <main className="flex-grow py-12">
        <div className="container mx-auto px-4">
          <div className="max-w-3xl mx-auto">
            <div className="mb-8 text-center">
              <h1 className="text-3xl font-bold mb-2">إرسال تحليل جديد</h1>
              <p className="text-gray-600">
                يرجى تعبئة النموذج أدناه بمعلومات المريض وتفاصيل العينة للبدء في عملية التحليل
              </p>
            </div>
            
            <TestSubmissionForm />
            
            <div className="mt-8 bg-blue-50 border border-blue-200 p-6 rounded-lg">
              <h3 className="font-bold text-medical-blue mb-3">تعليمات هامة:</h3>
              <ul className="space-y-2 text-sm">
                <li className="flex items-start">
                  <div className="h-5 w-5 bg-medical-blue rounded-full flex-shrink-0 flex items-center justify-center text-white text-xs ml-3">1</div>
                  <span>تأكد من تعبئة جميع البيانات المطلوبة بدقة لضمان الحصول على نتائج تحليل صحيحة.</span>
                </li>
                <li className="flex items-start">
                  <div className="h-5 w-5 bg-medical-blue rounded-full flex-shrink-0 flex items-center justify-center text-white text-xs ml-3">2</div>
                  <span>يجب أخذ العينات وفقاً للإرشادات الطبية المناسبة لكل نوع من أنواع التحاليل.</span>
                </li>
                <li className="flex items-start">
                  <div className="h-5 w-5 bg-medical-blue rounded-full flex-shrink-0 flex items-center justify-center text-white text-xs ml-3">3</div>
                  <span>يمكن إرفاق صور للعينات أو التقارير الطبية السابقة إن وجدت لمساعدتنا في التحليل.</span>
                </li>
                <li className="flex items-start">
                  <div className="h-5 w-5 bg-medical-blue rounded-full flex-shrink-0 flex items-center justify-center text-white text-xs ml-3">4</div>
                  <span>سيتم إرسال نتائج التحليل خلال 12-24 ساعة من استلام العينة والمعلومات كاملة.</span>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </main>
      
      <Footer />
    </div>
  );
};

export default SubmitTest;
