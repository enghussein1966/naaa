import React, { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  Wrench, 
  CheckCircle, 
  XCircle, 
  AlertTriangle, 
  RefreshCw, 
  Database,
  Info,
  ExternalLink,
  Copy,
  Download
} from 'lucide-react';
import { 
  fixBasicDatabaseIssues, 
  generateFixReport,
  quickFix,
  FixResult 
} from '@/utils/databaseFix';

const DatabaseFix = () => {
  const [isLoading, setIsLoading] = useState(false);
  const [fixResults, setFixResults] = useState<FixResult[]>([]);
  const [report, setReport] = useState('');

  const runQuickFix = async () => {
    setIsLoading(true);
    try {
      console.log('🔧 بدء الإصلاح السريع...');
      const results = await quickFix();
      setFixResults(results);
      
      const reportText = generateFixReport(results);
      setReport(reportText);
      
      console.log('✅ تم الإصلاح السريع');
    } catch (error) {
      console.error('❌ خطأ في الإصلاح السريع:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const runFullFix = async () => {
    setIsLoading(true);
    try {
      console.log('🔧 بدء الإصلاح الشامل...');
      const results = await fixBasicDatabaseIssues();
      setFixResults(results);
      
      const reportText = generateFixReport(results);
      setReport(reportText);
      
      console.log('✅ تم الإصلاح الشامل');
    } catch (error) {
      console.error('❌ خطأ في الإصلاح الشامل:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    // يمكن إضافة toast notification هنا
  };

  const downloadReport = () => {
    const blob = new Blob([report], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'database-fix-report.txt';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const getStatusIcon = (success: boolean) => {
    return success ? (
      <CheckCircle className="h-5 w-5 text-green-500" />
    ) : (
      <XCircle className="h-5 w-5 text-red-500" />
    );
  };

  const getStatusBadge = (success: boolean) => {
    return success ? (
      <Badge variant="default" className="bg-green-100 text-green-800">
        نجح
      </Badge>
    ) : (
      <Badge variant="destructive" className="bg-red-100 text-red-800">
        فشل
      </Badge>
    );
  };

  return (
    <div className="container mx-auto px-4 py-8 space-y-6">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-800 mb-2">إصلاح قاعدة البيانات</h1>
        <p className="text-gray-600">أدوات إصلاح وإعداد قاعدة البيانات</p>
      </div>

      {/* Action Buttons */}
      <div className="flex flex-wrap gap-4 justify-center">
        <Button 
          onClick={runQuickFix} 
          disabled={isLoading}
          className="bg-green-600 hover:bg-green-700"
        >
          <Wrench className="h-4 w-4 mr-2" />
          إصلاح سريع
        </Button>
        
        <Button 
          onClick={runFullFix} 
          disabled={isLoading}
          className="bg-blue-600 hover:bg-blue-700"
        >
          <Database className="h-4 w-4 mr-2" />
          إصلاح شامل
        </Button>
      </div>

      {isLoading && (
        <div className="text-center py-8">
          <RefreshCw className="h-8 w-8 animate-spin mx-auto mb-4 text-blue-600" />
          <p className="text-gray-600">جاري الإصلاح...</p>
        </div>
      )}

      {/* Fix Results */}
      {fixResults.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Wrench className="h-5 w-5" />
              نتائج الإصلاح
            </CardTitle>
            <CardDescription>
              تفاصيل عملية إصلاح قاعدة البيانات
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {fixResults.map((result, index) => (
                <div key={index} className="border rounded-lg p-4">
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-2">
                      {getStatusIcon(result.success)}
                      <span className="font-medium">{result.step}</span>
                    </div>
                    {getStatusBadge(result.success)}
                  </div>
                  
                  <p className="text-gray-600 mb-2">{result.message}</p>
                  
                  {result.details && (
                    <div className="bg-gray-50 p-3 rounded-lg">
                      <div className="flex items-start gap-2">
                        <Info className="h-4 w-4 text-blue-600 mt-0.5 flex-shrink-0" />
                        <div className="flex-1">
                          <p className="text-sm font-medium text-blue-800 mb-1">التفاصيل:</p>
                          <pre className="text-xs text-gray-700 whitespace-pre-wrap">
                            {JSON.stringify(result.details, null, 2)}
                          </pre>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Report */}
      {report && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <FileText className="h-5 w-5" />
              التقرير المفصل
            </CardTitle>
            <div className="flex gap-2">
              <Button 
                variant="outline" 
                size="sm"
                onClick={() => copyToClipboard(report)}
              >
                <Copy className="h-4 w-4 mr-2" />
                نسخ
              </Button>
              <Button 
                variant="outline" 
                size="sm"
                onClick={downloadReport}
              >
                <Download className="h-4 w-4 mr-2" />
                تحميل
              </Button>
            </div>
          </CardHeader>
          <CardContent>
            <div className="bg-gray-50 p-4 rounded-lg">
              <pre className="whitespace-pre-wrap text-sm text-gray-700">
                {report}
              </pre>
            </div>
          </CardContent>
        </Card>
      )}

      {/* SQL Commands */}
      <Card>
        <CardHeader>
          <CardTitle>أوامر SQL للإصلاح اليدوي</CardTitle>
          <CardDescription>
            استخدم هذه الأوامر في Supabase Dashboard لإصلاح المشاكل يدوياً
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="bg-gray-50 p-4 rounded-lg">
              <h4 className="font-medium mb-2">1. إنشاء الجداول الأساسية:</h4>
              <pre className="text-xs text-gray-700 whitespace-pre-wrap">
{`-- إنشاء جدول الملفات الشخصية
CREATE TABLE IF NOT EXISTS public.profiles (
  id UUID REFERENCES auth.users(id) ON DELETE CASCADE PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  full_name TEXT NOT NULL,
  avatar_url TEXT,
  phone TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- إنشاء جدول الفحوصات الطبية
CREATE TABLE IF NOT EXISTS public.medical_tests (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
  test_name TEXT NOT NULL,
  test_type TEXT NOT NULL,
  status TEXT DEFAULT 'pending',
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- إنشاء جدول النتائج
CREATE TABLE IF NOT EXISTS public.test_results (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  test_id UUID REFERENCES public.medical_tests(id) ON DELETE CASCADE,
  user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
  result_data JSONB NOT NULL,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- إنشاء جدول الإشعارات
CREATE TABLE IF NOT EXISTS public.notifications (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  message TEXT NOT NULL,
  is_read BOOLEAN DEFAULT false,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);`}
              </pre>
              <Button 
                variant="outline" 
                size="sm" 
                className="mt-2"
                onClick={() => copyToClipboard(`-- إنشاء جدول الملفات الشخصية
CREATE TABLE IF NOT EXISTS public.profiles (
  id UUID REFERENCES auth.users(id) ON DELETE CASCADE PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  full_name TEXT NOT NULL,
  avatar_url TEXT,
  phone TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- إنشاء جدول الفحوصات الطبية
CREATE TABLE IF NOT EXISTS public.medical_tests (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
  test_name TEXT NOT NULL,
  test_type TEXT NOT NULL,
  status TEXT DEFAULT 'pending',
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- إنشاء جدول النتائج
CREATE TABLE IF NOT EXISTS public.test_results (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  test_id UUID REFERENCES public.medical_tests(id) ON DELETE CASCADE,
  user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
  result_data JSONB NOT NULL,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- إنشاء جدول الإشعارات
CREATE TABLE IF NOT EXISTS public.notifications (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  message TEXT NOT NULL,
  is_read BOOLEAN DEFAULT false,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);`)}
              >
                <Copy className="h-4 w-4 mr-2" />
                نسخ الكود
              </Button>
            </div>

            <div className="bg-gray-50 p-4 rounded-lg">
              <h4 className="font-medium mb-2">2. إعداد سياسات RLS:</h4>
              <pre className="text-xs text-gray-700 whitespace-pre-wrap">
{`-- تفعيل RLS
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.medical_tests ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.test_results ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.notifications ENABLE ROW LEVEL SECURITY;

-- سياسات الملفات الشخصية
CREATE POLICY "Users can view own profile" ON public.profiles
  FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can update own profile" ON public.profiles
  FOR UPDATE USING (auth.uid() = id);

-- سياسات الفحوصات الطبية
CREATE POLICY "Users can view own tests" ON public.medical_tests
  FOR SELECT USING (auth.uid() = user_id);

-- سياسات النتائج
CREATE POLICY "Users can view own results" ON public.test_results
  FOR SELECT USING (auth.uid() = user_id);

-- سياسات الإشعارات
CREATE POLICY "Users can view own notifications" ON public.notifications
  FOR SELECT USING (auth.uid() = user_id);`}
              </pre>
              <Button 
                variant="outline" 
                size="sm" 
                className="mt-2"
                onClick={() => copyToClipboard(`-- تفعيل RLS
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.medical_tests ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.test_results ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.notifications ENABLE ROW LEVEL SECURITY;

-- سياسات الملفات الشخصية
CREATE POLICY "Users can view own profile" ON public.profiles
  FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can update own profile" ON public.profiles
  FOR UPDATE USING (auth.uid() = id);

-- سياسات الفحوصات الطبية
CREATE POLICY "Users can view own tests" ON public.medical_tests
  FOR SELECT USING (auth.uid() = user_id);

-- سياسات النتائج
CREATE POLICY "Users can view own results" ON public.test_results
  FOR SELECT USING (auth.uid() = user_id);

-- سياسات الإشعارات
CREATE POLICY "Users can view own notifications" ON public.notifications
  FOR SELECT USING (auth.uid() = user_id);`)}
              >
                <Copy className="h-4 w-4 mr-2" />
                نسخ الكود
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>إجراءات سريعة</CardTitle>
          <CardDescription>روابط مفيدة لإصلاح مشاكل قاعدة البيانات</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Button 
              variant="outline" 
              className="justify-start"
              onClick={() => window.open('https://supabase.com/dashboard', '_blank')}
            >
              <ExternalLink className="h-4 w-4 mr-2" />
              Supabase Dashboard
            </Button>
            
            <Button 
              variant="outline" 
              className="justify-start"
              onClick={() => window.open('https://supabase.com/docs/guides/database', '_blank')}
            >
              <ExternalLink className="h-4 w-4 mr-2" />
              دليل قاعدة البيانات
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default DatabaseFix;
