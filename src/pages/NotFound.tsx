import { Link, useLocation } from "react-router-dom";
import { useEffect } from "react";
import { FileSearch2, Search, LifeBuoy, Flag } from 'lucide-react';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';

const NotFound = () => {
  const location = useLocation();

  useEffect(() => {
    console.error(
      "404 Error: User attempted to access non-existent route:",
      location.pathname
    );
  }, [location.pathname]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 dark:bg-gray-900 p-4">
      <div className="text-center space-y-6">
        <FileSearch2 className="mx-auto h-24 w-24 text-blue-500" />
        <h1 className="text-6xl font-extrabold text-gray-800 dark:text-gray-200">404</h1>
        <p className="text-2xl font-medium text-gray-600 dark:text-gray-400">عذراً، الصفحة غير موجودة</p>
        <p className="text-lg text-gray-500 dark:text-gray-500">
          الصفحة التي تبحث عنها قد تكون حُذفت أو تم تغيير اسمها.
        </p>
        <div className="w-full max-w-md space-y-4">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400" />
            <Input type="search" placeholder="ابحث في الموقع..." className="w-full pl-10" />
          </div>
          <div className="flex justify-center gap-4">
            <Button asChild>
              <Link to="/dashboard">العودة إلى لوحة التحكم</Link>
            </Button>
            <Button variant="secondary" asChild>
              <Link to="/">العودة إلى الرئيسية</Link>
            </Button>
          </div>
        </div>

        <div className="pt-8 border-t border-gray-200 dark:border-gray-700 w-full max-w-4xl">
          <h3 className="text-xl font-semibold text-gray-800 dark:text-gray-200 mb-6">أو استكشف هذه الأقسام:</h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-8 text-left">
            <div>
              <h4 className="font-semibold mb-3">الحساب</h4>
              <ul className="space-y-2">
                <li><Link to="/profile" className="text-muted-foreground hover:text-primary">الملف الشخصي</Link></li>
                <li><Link to="/settings" className="text-muted-foreground hover:text-primary">الإعدادات</Link></li>
                <li><Link to="/subscription" className="text-muted-foreground hover:text-primary">الاشتراك</Link></li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-3">البيانات الصحية</h4>
              <ul className="space-y-2">
                <li><Link to="/dashboard" className="text-muted-foreground hover:text-primary">لوحة التحكم</Link></li>
                <li><Link to="/results" className="text-muted-foreground hover:text-primary">نتائج الفحوصات</Link></li>
                <li><Link to="/advanced-reports" className="text-muted-foreground hover:text-primary">التقارير المتقدمة</Link></li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-3">الميزات</h4>
              <ul className="space-y-2">
                <li><Link to="/health-tracking" className="text-muted-foreground hover:text-primary">متابعة الصحة</Link></li>
                <li><Link to="/device-integration" className="text-muted-foreground hover:text-primary">ربط الأجهزة</Link></li>
                <li><Link to="/community" className="text-muted-foreground hover:text-primary">المجتمع</Link></li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-3">المساعدة</h4>
              <ul className="space-y-2">
                <li><Link to="/faq" className="text-muted-foreground hover:text-primary">الأسئلة الشائعة</Link></li>
                <li><Link to="/user-guide" className="text-muted-foreground hover:text-primary">دليل المستخدم</Link></li>
                <li><Link to="/contact-support" className="text-muted-foreground hover:text-primary">الدعم الفني</Link></li>
              </ul>
            </div>
          </div>
        </div>

        <div className="flex items-center justify-center gap-4 pt-8">
            <Button variant="outline">
                <Flag className="ml-2 h-4 w-4" />
                الإبلاغ عن رابط معطوب
            </Button>
            <Button variant="ghost">
                <LifeBuoy className="ml-2 h-4 w-4" />
                التواصل مع الدعم
            </Button>
        </div>
      </div>
    </div>
  );
};

export default NotFound;
