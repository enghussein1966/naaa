
import React from 'react';
import { Button } from '@/components/ui/button';
import { useNotifications } from '@/hooks/useNotifications';
import { Bell, CheckCircle, XCircle, AlertTriangle, Info } from 'lucide-react';

const NotificationDemo = () => {
  const { showSuccess, showError, showWarning, showInfo } = useNotifications();

  const demoNotifications = [
    {
      title: 'تم تحليل العينة بنجاح',
      message: 'تحليل الدم الشامل CBC جاهز للمراجعة',
      type: 'success' as const,
      icon: CheckCircle,
    },
    {
      title: 'تحذير: قيم غير طبيعية',
      message: 'بعض القيم في تحليل السكر تحتاج متابعة طبية',
      type: 'warning' as const,
      icon: AlertTriangle,
    },
    {
      title: 'فشل في رفع الملف',
      message: 'حاول مرة أخرى أو تواصل مع الدعم الفني',
      type: 'error' as const,
      icon: XCircle,
    },
    {
      title: 'موعد التحليل القادم',
      message: 'لا تنس موعد تحليل الكوليسترول يوم الأحد',
      type: 'info' as const,
      icon: Info,
    },
  ];

  const sendTestNotification = (demo: typeof demoNotifications[0]) => {
    switch (demo.type) {
      case 'success':
        showSuccess(demo.title, demo.message);
        break;
      case 'error':
        showError(demo.title, demo.message);
        break;
      case 'warning':
        showWarning(demo.title, demo.message);
        break;
      case 'info':
        showInfo(demo.title, demo.message);
        break;
    }
  };

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-6 border border-gray-200 dark:border-gray-700">
      <div className="flex items-center mb-4">
        <Bell className="h-5 w-5 text-medical-blue dark:text-blue-400 mr-2" />
        <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
          تجربة نظام الإشعارات
        </h3>
      </div>
      
      <p className="text-gray-600 dark:text-gray-300 mb-6">
        اختبر أنواع الإشعارات المختلفة التي ستتلقاها في المنصة
      </p>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {demoNotifications.map((demo, index) => {
          const IconComponent = demo.icon;
          return (
            <Button
              key={index}
              variant="outline"
              onClick={() => sendTestNotification(demo)}
              className="flex items-center justify-start p-4 h-auto text-right border-gray-200 dark:border-gray-600 hover:bg-gray-50 dark:hover:bg-gray-700"
            >
              <IconComponent className={`h-5 w-5 mr-3 ${
                demo.type === 'success' ? 'text-green-500' :
                demo.type === 'error' ? 'text-red-500' :
                demo.type === 'warning' ? 'text-yellow-500' :
                'text-blue-500'
              }`} />
              <div className="text-right">
                <div className="font-medium text-gray-900 dark:text-white">
                  {demo.title}
                </div>
                <div className="text-sm text-gray-600 dark:text-gray-300 mt-1">
                  {demo.message}
                </div>
              </div>
            </Button>
          );
        })}
      </div>
      
      <div className="mt-6 p-4 bg-blue-50 dark:bg-blue-900/20 rounded-lg">
        <div className="flex items-start">
          <Info className="h-5 w-5 text-blue-500 mr-2 mt-0.5 flex-shrink-0" />
          <div className="text-sm text-blue-800 dark:text-blue-300">
            <p className="font-medium mb-1">نصائح حول الإشعارات:</p>
            <ul className="list-disc list-inside space-y-1 text-xs">
              <li>الإشعارات تظهر في أعلى يمين الشاشة</li>
              <li>يمكنك مراجعة جميع الإشعارات من أيقونة الجرس</li>
              <li>الإشعارات المهمة تبقى حتى تقوم بقراءتها</li>
              <li>يمكنك السماح للمتصفح بإرسال إشعارات سطح المكتب</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};

export default NotificationDemo;
