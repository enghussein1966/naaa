
import React from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Activity, FlaskConical, ClipboardCheck, LogOut, User, CreditCard, Settings } from 'lucide-react';
import { useLocalAuth } from '@/hooks/useLocalAuth';
import { useToast } from '@/hooks/use-toast';
import { ThemeToggle } from '@/components/Theme/ThemeToggle';
import { LanguageSelector } from '@/components/Language/LanguageSelector';
import NotificationCenter from '@/components/Notifications/NotificationCenter';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";

const AuthenticatedNavbar = () => {
  const { user, logout } = useLocalAuth();
  const { toast } = useToast();

  const handleSignOut = async () => {
    try {
      logout();
      toast({
        title: "تم تسجيل الخروج",
        description: "نراك قريباً!",
      });
    } catch (error) {
      toast({
        title: "خطأ",
        description: "حدث خطأ أثناء تسجيل الخروج",
        variant: "destructive",
      });
    }
  };

  return (
    <div className="container mx-auto flex items-center justify-between w-full">
      <div className="flex items-center space-x-4 space-x-reverse">
        <Link to="/" className="flex items-center">
          <FlaskConical className="h-7 w-7 text-medical-blue dark:text-blue-400 mr-2" />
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
        <Link to="/submit-test" className="text-gray-700 dark:text-gray-300 hover:text-medical-blue dark:hover:text-blue-400 transition-colors">
          إرسال تحليل
        </Link>
        <Link to="/results" className="text-gray-700 dark:text-gray-300 hover:text-medical-blue dark:hover:text-blue-400 transition-colors">
          نتائج سابقة
        </Link>
        <Link to="/subscription" className="text-gray-700 dark:text-gray-300 hover:text-medical-blue dark:hover:text-blue-400 transition-colors">
          الاشتراكات
        </Link>
      </div>
      
      <div className="flex items-center space-x-3 space-x-reverse">
        <NotificationCenter />
        <LanguageSelector />
        <ThemeToggle />
        <Button asChild variant="outline" className="flex items-center border-gray-300 dark:border-gray-600 hover:bg-gray-50 dark:hover:bg-gray-800">
          <Link to="/subscription">
            <Activity className="h-4 w-4 mr-2" />
            <span>الاشتراكات</span>
          </Link>
        </Button>
        
        <Button asChild className="bg-medical-blue hover:bg-blue-600 dark:bg-blue-600 dark:hover:bg-blue-700 flex items-center">
          <Link to="/submit-test">
            <ClipboardCheck className="h-4 w-4 mr-2" />
            <span>تحليل جديد</span>
          </Link>
        </Button>

        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" className="flex items-center space-x-2 space-x-reverse">
              <User className="h-4 w-4" />
              <span className="text-sm">{user?.email}</span>
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-56 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700">
            <DropdownMenuLabel>حسابي</DropdownMenuLabel>
            <DropdownMenuSeparator />
            <DropdownMenuItem asChild>
              <Link to="/profile" className="flex items-center hover:bg-gray-100 dark:hover:bg-gray-700">
                <User className="h-4 w-4 mr-2" />
                الملف الشخصي
              </Link>
            </DropdownMenuItem>
            <DropdownMenuItem asChild>
              <Link to="/payment-methods" className="flex items-center hover:bg-gray-100 dark:hover:bg-gray-700">
                <CreditCard className="h-4 w-4 mr-2" />
                وسائل الدفع
              </Link>
            </DropdownMenuItem>
            <DropdownMenuItem asChild>
              <Link to="/subscription" className="flex items-center hover:bg-gray-100 dark:hover:bg-gray-700">
                <Settings className="h-4 w-4 mr-2" />
                إدارة الاشتراك
              </Link>
            </DropdownMenuItem>
            <DropdownMenuSeparator />
            <DropdownMenuItem 
              onClick={handleSignOut}
              className="text-red-600 focus:text-red-600 hover:bg-gray-100 dark:hover:bg-gray-700"
            >
              <LogOut className="h-4 w-4 mr-2" />
              تسجيل الخروج
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </div>
  );
};

export default AuthenticatedNavbar;
