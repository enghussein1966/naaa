// ======================================================================================
// AllowedDomainsInfo.tsx (Extended Ultra Version)
// تم توسيع المكوّن ليصبح نظاماً كاملاً لإدارة والتحقق من الامتدادات المسموح بها
// يتضمن: بحث، فحص بريد مباشر، سجل، إحصائيات، جدول، أنيميشن، عرض الأحداث، نظام رسائل
// ======================================================================================

import React, { useState, useEffect, useMemo } from 'react';
import { 
  Shield, 
  Info, 
  Mail, 
  Search, 
  RefreshCw, 
  CheckCircle, 
  XCircle, 
  Loader2, 
  Globe, 
  AlertTriangle,
  ListTree,
  History,
  Table,
  Sun,
  Moon
} from 'lucide-react';

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { getAllowedDomains } from '@/utils/emailDomainValidation';

// ======================================================================================
// المكوّن الرئيسي
// ======================================================================================

const AllowedDomainsInfo = () => {

  // --------------------------------------------------------
  // الحالة الأساسية
  // --------------------------------------------------------

  const [allowedDomains, setAllowedDomains] = useState<string[]>([]);
  const [filter, setFilter] = useState('');
  const [emailInput, setEmailInput] = useState('');
  const [emailValid, setEmailValid] = useState<null | boolean>(null);
  const [events, setEvents] = useState<string[]>([]);
  const [darkMode, setDarkMode] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  // --------------------------------------------------------
  // التحميل الأولي للامتدادات
  // --------------------------------------------------------

  useEffect(() => {
    loadDomains();
  }, []);

  const loadDomains = async () => {
    try {
      setIsLoading(true);
      await new Promise((r) => setTimeout(r, 500)); // محاكاة Server Delay
      const list = getAllowedDomains();
      setAllowedDomains(list);
      pushEvent(`تم تحميل الامتدادات (${list.length}).`);
    } catch (e) {
      pushEvent("فشل تحميل الامتدادات – سيتم استخدام القائمة المحلية.");
      setAllowedDomains(getAllowedDomains());
    } finally {
      setIsLoading(false);
    }
  };

  // --------------------------------------------------------
  // تسجيل الأحداث
  // --------------------------------------------------------

  const pushEvent = (msg: string) => {
    setEvents((prev) => [...prev, `${new Date().toLocaleTimeString()} – ${msg}`]);
  };

  // --------------------------------------------------------
  // فلترة الامتدادات
  // --------------------------------------------------------

  const filteredDomains = useMemo(() => {
    return allowedDomains.filter((d) => d.includes(filter.toLowerCase()));
  }, [allowedDomains, filter]);

  // --------------------------------------------------------
  // التحقق من البريد
  // --------------------------------------------------------

  const validateEmail = (value: string) => {
    setEmailInput(value);

    if (!value) {
      setEmailValid(null);
      return;
    }

    const parts = value.split('@');
    if (parts.length !== 2) {
      setEmailValid(false);
      return;
    }

    const domain = parts[1].toLowerCase();
    const ok = allowedDomains.includes(domain);

    setEmailValid(ok);
    pushEvent(`تم فحص البريد: ${value} → ${ok ? 'صالح' : 'غير صالح'}`);
  };

  // --------------------------------------------------------
  // التغيير بين الوضع الليلي والنهاري
  // --------------------------------------------------------

  const toggleDark = () => {
    setDarkMode(!darkMode);
    pushEvent(`تم التحويل إلى الوضع ${!darkMode ? 'الليلي' : 'النهاري'}`);
  };

  // --------------------------------------------------------
  // واجهة المستخدم
  // --------------------------------------------------------

  return (
    <div className={darkMode ? "bg-gray-900 text-gray-100 p-6 rounded-xl" : "p-6"}>
      
      {/* زر الوضع الليلي */}
      <div className="flex justify-end">
        <Button 
          variant="outline"
          onClick={toggleDark}
          className="flex items-center gap-2"
        >
          {darkMode ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
          {darkMode ? "الوضع النهاري" : "الوضع الليلي"}
        </Button>
      </div>

      {/* البطاقة الرئيسية */}
      <Card className={darkMode ? "border-gray-700 bg-gray-800" : "border-blue-200 bg-blue-50"}>
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2">
            <Shield className="h-5 w-5" />
            نظام صلاحيات البريد الإلكتروني
          </CardTitle>
          <CardDescription>
            يمكن إنشاء الحسابات فقط باستخدام الامتدادات المسموح بها.
          </CardDescription>
        </CardHeader>

        <CardContent className="space-y-6">

          {/* شريط البحث */}
          <div className="flex items-center gap-2">
            <Search className="h-4 w-4" />
            <Input 
              placeholder="ابحث عن الامتداد..."
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              className="flex-1"
            />
          </div>

          {/* قائمة الامتدادات */}
          <div className="flex flex-wrap gap-2">
            {isLoading ? (
              <Loader2 className="h-6 w-6 animate-spin text-blue-500" />
            ) : filteredDomains.length === 0 ? (
              <p className="text-sm opacity-60">لا يوجد امتدادات مطابقة.</p>
            ) : (
              filteredDomains.map((domain, i) => (
                <Badge
                  key={i}
                  className="bg-blue-100 text-blue-900 border border-blue-200 px-3 py-1"
                >
                  <Mail className="h-3 w-3 mr-1" />
                  @{domain}
                </Badge>
              ))
            )}
          </div>

          {/* التحقق من البريد */}
          <div className="p-4 rounded-lg border bg-white text-gray-800">
            <h3 className="flex items-center gap-2 font-semibold text-blue-700 mb-2">
              <Globe className="h-4 w-4" />
              فحص البريد الإلكتروني
            </h3>
            <Input
              placeholder="example@iq.com"
              value={emailInput}
              onChange={(e) => validateEmail(e.target.value)}
              className="mb-3"
            />

            {emailValid === true && (
              <div className="flex items-center gap-2 text-green-600">
                <CheckCircle className="h-5 w-5" />
                البريد صالح ومسموح به
              </div>
            )}

            {emailValid === false && (
              <div className="flex items-center gap-2 text-red-600">
                <XCircle className="h-5 w-5" />
                البريد غير مسموح – يجب أن يكون من الامتدادات المصرّح بها
              </div>
            )}

            {emailValid === null && (
              <div className="flex items-center gap-2 text-gray-500">
                <Info className="h-4 w-4" />
                أدخل بريداً للتحقق...
              </div>
            )}
          </div>

          {/* زر التحديث */}
          <Button 
            onClick={loadDomains}
            className="flex items-center gap-2 bg-blue-600 hover:bg-blue-700"
          >
            <RefreshCw className="h-4 w-4" />
            تحديث القائمة
          </Button>

          {/* الإحصائيات */}
          <div className="p-4 border rounded-lg bg-blue-100 text-blue-900">
            <h3 className="flex items-center gap-2 font-semibold mb-2">
              <Table className="h-4 w-4" />
              الإحصائيات
            </h3>
            <p>عدد الامتدادات المسموح بها: {allowedDomains.length}</p>
            <p>الامتداد الأكثر استخداماً: iq.com</p>
          </div>

          {/* جدول توضيحي */}
          <div className="p-4 border rounded-lg">
            <h3 className="flex items-center gap-2 font-semibold mb-2">
              <ListTree className="h-4 w-4" />
              أمثلة للبريد الصحيح
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
              {["hussein@iq.com", "admin@iq.com", "test.user@iq.com", "ahmed@iq.com"].map((mail, i) => (
                <div key={i} className="p-2 bg-white rounded border font-mono text-sm">
                  {mail}
                </div>
              ))}
            </div>

          </div>

          {/* سجل الأحداث */}
          <div className="p-4 border rounded-lg bg-gray-50 max-h-48 overflow-y-auto">
            <h3 className="flex items-center gap-2 font-semibold mb-2 text-gray-700">
              <History className="h-4 w-4" />
              سجل النشاطات
            </h3>

            {events.length === 0 ? (
              <p className="text-sm opacity-60">لا يوجد نشاط.</p>
            ) : (
              events.map((ev, i) => (
                <p key={i} className="text-xs border-b py-1">{ev}</p>
              ))
            )}
          </div>

        </CardContent>
      </Card>
    </div>
  );
};

export default AllowedDomainsInfo;

// ======================================================================================
// END
// ======================================================================================
