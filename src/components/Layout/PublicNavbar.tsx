
import React from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { FlaskConical, LogIn, UserPlus } from 'lucide-react';
import { ThemeToggle } from '@/components/Theme/ThemeToggle';
import { LanguageSelector } from '@/components/Language/LanguageSelector';
import NotificationCenter from '@/components/Notifications/NotificationCenter';

const PublicNavbar = () => {
  return (
    <div className="container mx-auto flex items-center justify-between w-full">
      <div className="flex items-center space-x-4 space-x-reverse">
        <Link to="/" className="flex items-center">
          <span className="text-2xl font-bold text-gray-800 dark:text-white">صحتي شفاء</span>
        </Link>
        
        <span className="text-xs text-medical-green dark:text-green-400 font-semibold px-2 py-1 bg-green-50 dark:bg-green-900/20 rounded-full">
          منصة التحليلات الطبية
        </span>
      </div>
      
      <div className="hidden md:flex items-center space-x-6 space-x-reverse">
        <Link to="/" className="text-gray-700 dark:text-gray-300 hover:text-medical-blue dark:hover:text-blue-400 transition-colors">
          الرئيسية
        </Link>
        <span className="text-gray-400 dark:text-gray-500">إرسال تحليل</span>
        <span className="text-gray-400 dark:text-gray-500">نتائج سابقة</span>
      </div>
      
      <div className="flex items-center space-x-3 space-x-reverse">
        <NotificationCenter />
        <LanguageSelector />
        <ThemeToggle />
        <Link to="/auth">
          <Button variant="outline" className="flex items-center border-gray-300 dark:border-gray-600 hover:bg-gray-50 dark:hover:bg-gray-800">
            <LogIn className="h-4 w-4 mr-2" />
            <span>تسجيل الدخول</span>
          </Button>
        </Link>
        <Link to="/auth">
          <Button className="bg-medical-blue hover:bg-blue-600 dark:bg-blue-600 dark:hover:bg-blue-700 flex items-center">
            <UserPlus className="h-4 w-4 mr-2" />
            <span>حساب جديد</span>
          </Button>
        </Link>
      </div>
    </div>
  );
};

export default PublicNavbar;
