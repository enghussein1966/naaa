import React, { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { testAuthSystem, testLogin, testSignup, testSignOut } from '@/utils/testAuth';
import { performFullDatabaseCheck, fixDatabaseIssues } from '@/utils/databaseConnection';
import { createCompleteTestUser, loginWithTestUser, deleteTestUser } from '@/utils/createTestUser';
import { testAndFixDatabase, testBasicConnection, testDatabaseSetup } from '@/utils/testDatabaseConnection';
import { diagnoseDatabaseIssues, autoFixDatabaseIssues, generateDiagnosisReport } from '@/utils/diagnoseDatabase';
import { useAuth } from '@/hooks/useAuth';
import { CheckCircle, XCircle, Loader2 } from 'lucide-react';

const TestAuth = () => {
  const [testResults, setTestResults] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [testEmail, setTestEmail] = useState('test@example.com');
  const [testPassword, setTestPassword] = useState('password123');
  const [testFullName, setTestFullName] = useState('مستخدم تجريبي');
  const { user } = useAuth();

  const addTestResult = (test: string, success: boolean, message: string) => {
    setTestResults(prev => [...prev, {
      id: Date.now(),
      test,
      success,
      message,
      timestamp: new Date().toLocaleString('ar-IQ')
    }]);
  };

  const runSystemTest = async () => {
    setIsLoading(true);
    addTestResult('اختبار النظام', true, 'بدء اختبار شامل للنظام...');
    
    try {
      const result = await testAuthSystem();
      addTestResult(
        'اختبار النظام', 
        result, 
        result ? 'جميع الاختبارات نجحت!' : 'فشل في بعض الاختبارات'
      );
    } catch (error) {
      addTestResult('اختبار النظام', false, `خطأ: ${error}`);
    } finally {
      setIsLoading(false);
    }
  };

  const runDatabaseTest = async () => {
    setIsLoading(true);
    addTestResult('اختبار قاعدة البيانات', true, 'بدء اختبار قاعدة البيانات...');
    
    try {
      const result = await performFullDatabaseCheck();
      addTestResult(
        'اختبار قاعدة البيانات', 
        result.overall, 
        result.overall ? 'قاعدة البيانات تعمل بشكل صحيح!' : `مشاكل في قاعدة البيانات: ${result.connection.message}`
      );
      
      if (!result.overall) {
        addTestResult('إصلاح قاعدة البيانات', true, 'محاولة إصلاح المشاكل...');
        const fixResult = await fixDatabaseIssues();
        addTestResult(
          'إصلاح قاعدة البيانات', 
          fixResult.isConnected, 
          fixResult.isConnected ? 'تم إصلاح المشاكل!' : `فشل في الإصلاح: ${fixResult.message}`
        );
      }
    } catch (error) {
      addTestResult('اختبار قاعدة البيانات', false, `خطأ: ${error}`);
    } finally {
      setIsLoading(false);
    }
  };

  const runLoginTest = async () => {
    setIsLoading(true);
    addTestResult('اختبار تسجيل الدخول', true, 'محاولة تسجيل الدخول...');
    
    try {
      const result = await testLogin(testEmail, testPassword);
      addTestResult(
        'اختبار تسجيل الدخول', 
        result.success, 
        result.success ? `نجح تسجيل الدخول: ${result.user?.email}` : `فشل: ${result.error}`
      );
    } catch (error) {
      addTestResult('اختبار تسجيل الدخول', false, `خطأ: ${error}`);
    } finally {
      setIsLoading(false);
    }
  };

  const runSignupTest = async () => {
    setIsLoading(true);
    addTestResult('اختبار إنشاء حساب', true, 'محاولة إنشاء حساب جديد...');
    
    try {
      const result = await testSignup(testEmail, testPassword, testFullName);
      addTestResult(
        'اختبار إنشاء حساب', 
        result.success, 
        result.success ? `تم إنشاء الحساب: ${result.user?.email}` : `فشل: ${result.error}`
      );
    } catch (error) {
      addTestResult('اختبار إنشاء حساب', false, `خطأ: ${error}`);
    } finally {
      setIsLoading(false);
    }
  };

  const runSignoutTest = async () => {
    setIsLoading(true);
    addTestResult('اختبار تسجيل الخروج', true, 'محاولة تسجيل الخروج...');
    
    try {
      const result = await testSignOut();
      addTestResult(
        'اختبار تسجيل الخروج', 
        result.success, 
        result.success ? 'تم تسجيل الخروج بنجاح' : `فشل: ${result.error}`
      );
    } catch (error) {
      addTestResult('اختبار تسجيل الخروج', false, `خطأ: ${error}`);
    } finally {
      setIsLoading(false);
    }
  };

  const createTestUser = async () => {
    setIsLoading(true);
    addTestResult('إنشاء حساب تجريبي', true, 'بدء إنشاء حساب تجريبي كامل...');
    
    try {
      const result = await createCompleteTestUser();
      addTestResult(
        'إنشاء حساب تجريبي', 
        result.success, 
        result.success ? 'تم إنشاء الحساب التجريبي بنجاح مع جميع البيانات!' : `فشل: ${result.error}`
      );
      
      if (result.success) {
        addTestResult('تفاصيل الحساب', true, 'البريد: test.user@sihti-shifa.com | كلمة المرور: TestUser123!');
      }
    } catch (error) {
      addTestResult('إنشاء حساب تجريبي', false, `خطأ: ${error}`);
    } finally {
      setIsLoading(false);
    }
  };

  const loginTestUser = async () => {
    setIsLoading(true);
    addTestResult('تسجيل دخول تجريبي', true, 'محاولة تسجيل الدخول بالحساب التجريبي...');
    
    try {
      const result = await loginWithTestUser();
      addTestResult(
        'تسجيل دخول تجريبي', 
        result.success, 
        result.success ? 'تم تسجيل الدخول بالحساب التجريبي بنجاح!' : `فشل: ${result.error}`
      );
    } catch (error) {
      addTestResult('تسجيل دخول تجريبي', false, `خطأ: ${error}`);
    } finally {
      setIsLoading(false);
    }
  };

  const deleteTestUserAccount = async () => {
    setIsLoading(true);
    addTestResult('حذف الحساب التجريبي', true, 'محاولة حذف الحساب التجريبي...');
    
    try {
      const result = await deleteTestUser();
      addTestResult(
        'حذف الحساب التجريبي', 
        result.success, 
        result.success ? 'تم حذف الحساب التجريبي بنجاح!' : `فشل: ${result.error}`
      );
    } catch (error) {
      addTestResult('حذف الحساب التجريبي', false, `خطأ: ${error}`);
    } finally {
      setIsLoading(false);
    }
  };

  const testDatabaseConnection = async () => {
    setIsLoading(true);
    addTestResult('اختبار اتصال قاعدة البيانات', true, 'بدء اختبار اتصال قاعدة البيانات...');
    
    try {
      const result = await testAndFixDatabase();
      addTestResult(
        'اختبار اتصال قاعدة البيانات', 
        result.success, 
        result.success ? 'قاعدة البيانات تعمل بشكل مثالي!' : `فشل: ${result.message}`
      );
      
      if (!result.success) {
        addTestResult('اقتراحات الإصلاح', false, 'يرجى تطبيق ملف setup_database.sql في Supabase Dashboard');
      }
    } catch (error) {
      addTestResult('اختبار اتصال قاعدة البيانات', false, `خطأ: ${error}`);
    } finally {
      setIsLoading(false);
    }
  };

  const testBasicDatabaseConnection = async () => {
    setIsLoading(true);
    addTestResult('اختبار اتصال بسيط', true, 'بدء اختبار اتصال بسيط...');
    
    try {
      const result = await testBasicConnection();
      addTestResult(
        'اختبار اتصال بسيط', 
        result.success, 
        result.success ? 'تم الاتصال بقاعدة البيانات بنجاح!' : `فشل: ${result.message}`
      );
    } catch (error) {
      addTestResult('اختبار اتصال بسيط', false, `خطأ: ${error}`);
    } finally {
      setIsLoading(false);
    }
  };

  const testDatabaseTables = async () => {
    setIsLoading(true);
    addTestResult('اختبار الجداول', true, 'بدء اختبار الجداول...');
    
    try {
      const result = await testDatabaseSetup();
      addTestResult(
        'اختبار الجداول', 
        result.success, 
        result.success ? 'جميع الجداول موجودة!' : `فشل: ${result.message}`
      );
    } catch (error) {
      addTestResult('اختبار الجداول', false, `خطأ: ${error}`);
    } finally {
      setIsLoading(false);
    }
  };

  const runDetailedDiagnosis = async () => {
    setIsLoading(true);
    addTestResult('تشخيص مفصل', true, 'بدء التشخيص المفصل لقاعدة البيانات...');
    
    try {
      const results = await diagnoseDatabaseIssues();
      
      // إضافة كل نتيجة كرسالة منفصلة
      results.forEach(result => {
        addTestResult(
          result.step,
          result.success,
          result.success ? result.message : `${result.message} - ${result.suggestion || ''}`
        );
      });
      
      // إنشاء تقرير شامل
      const report = generateDiagnosisReport(results);
      addTestResult('تقرير التشخيص', true, report);
      
    } catch (error) {
      addTestResult('تشخيص مفصل', false, `خطأ في التشخيص: ${error}`);
    } finally {
      setIsLoading(false);
    }
  };

  const runAutoFix = async () => {
    setIsLoading(true);
    addTestResult('إصلاح تلقائي', true, 'بدء الإصلاح التلقائي...');
    
    try {
      const results = await autoFixDatabaseIssues();
      
      // إضافة كل نتيجة كرسالة منفصلة
      results.forEach(result => {
        addTestResult(
          result.step,
          result.success,
          result.success ? result.message : `${result.message} - ${result.suggestion || ''}`
        );
      });
      
    } catch (error) {
      addTestResult('إصلاح تلقائي', false, `خطأ في الإصلاح: ${error}`);
    } finally {
      setIsLoading(false);
    }
  };

  const clearResults = () => {
    setTestResults([]);
  };

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-4xl mx-auto space-y-6">
        <Card>
          <CardHeader>
            <CardTitle className="text-2xl font-bold text-center">
              🧪 اختبار نظام المصادقة
            </CardTitle>
            <CardDescription className="text-center">
              صفحة اختبار للمطورين - تحقق من عمل نظام تسجيل الدخول وقاعدة البيانات
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            {/* معلومات المستخدم الحالي */}
            {user && (
              <Alert>
                <CheckCircle className="h-4 w-4" />
                <AlertDescription>
                  <strong>مستخدم مسجل الدخول:</strong> {user.email}
                </AlertDescription>
              </Alert>
            )}

            {/* أزرار الاختبار */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              <Button 
                onClick={runDetailedDiagnosis} 
                disabled={isLoading}
                className="w-full bg-purple-600 hover:bg-purple-700"
              >
                {isLoading ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : null}
                🔍 تشخيص مفصل
              </Button>

              <Button 
                onClick={runAutoFix} 
                disabled={isLoading}
                className="w-full bg-red-600 hover:bg-red-700"
              >
                {isLoading ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : null}
                🔧 إصلاح تلقائي
              </Button>

              <Button 
                onClick={testBasicDatabaseConnection} 
                disabled={isLoading}
                variant="secondary"
                className="w-full"
              >
                {isLoading ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : null}
                🔗 اختبار اتصال
              </Button>

              <Button 
                onClick={testDatabaseTables} 
                disabled={isLoading}
                variant="secondary"
                className="w-full"
              >
                {isLoading ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : null}
                📊 فحص الجداول
              </Button>

              <Button 
                onClick={createTestUser} 
                disabled={isLoading}
                variant="default"
                className="w-full bg-green-600 hover:bg-green-700"
              >
                {isLoading ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : null}
                👤 إنشاء حساب تجريبي
              </Button>

              <Button 
                onClick={loginTestUser} 
                disabled={isLoading}
                variant="default"
                className="w-full bg-blue-600 hover:bg-blue-700"
              >
                {isLoading ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : null}
                🔐 تسجيل دخول تجريبي
              </Button>
            </div>

            {/* حقول الاختبار */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="space-y-2">
                <Label htmlFor="testEmail">البريد الإلكتروني</Label>
                <Input
                  id="testEmail"
                  type="email"
                  value={testEmail}
                  onChange={(e) => setTestEmail(e.target.value)}
                  placeholder="test@example.com"
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="testPassword">كلمة المرور</Label>
                <Input
                  id="testPassword"
                  type="password"
                  value={testPassword}
                  onChange={(e) => setTestPassword(e.target.value)}
                  placeholder="password123"
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="testFullName">الاسم الكامل</Label>
                <Input
                  id="testFullName"
                  type="text"
                  value={testFullName}
                  onChange={(e) => setTestFullName(e.target.value)}
                  placeholder="مستخدم تجريبي"
                />
              </div>
            </div>

            {/* أزرار الاختبارات المحددة */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Button 
                onClick={runLoginTest} 
                disabled={isLoading}
                variant="secondary"
                className="w-full"
              >
                {isLoading ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : null}
                اختبار تسجيل الدخول
              </Button>

              <Button 
                onClick={runSignupTest} 
                disabled={isLoading}
                variant="secondary"
                className="w-full"
              >
                {isLoading ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : null}
                اختبار إنشاء حساب
              </Button>
            </div>

            {/* زر مسح النتائج */}
            <div className="text-center">
              <Button 
                onClick={clearResults} 
                variant="outline"
                disabled={testResults.length === 0}
              >
                مسح النتائج
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* نتائج الاختبارات */}
        {testResults.length > 0 && (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                نتائج الاختبارات
                <span className="text-sm font-normal text-gray-500">
                  {testResults.length} اختبار
                </span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {testResults.map((result) => (
                  <div 
                    key={result.id}
                    className={`p-4 rounded-lg border ${
                      result.success 
                        ? 'bg-green-50 border-green-200' 
                        : 'bg-red-50 border-red-200'
                    }`}
                  >
                    <div className="flex items-start space-x-3">
                      {result.success ? (
                        <CheckCircle className="h-5 w-5 text-green-600 mt-0.5" />
                      ) : (
                        <XCircle className="h-5 w-5 text-red-600 mt-0.5" />
                      )}
                      <div className="flex-1">
                        <div className="flex items-center justify-between">
                          <h4 className="font-medium text-gray-900">
                            {result.test}
                          </h4>
                          <span className="text-xs text-gray-500">
                            {result.timestamp}
                          </span>
                        </div>
                        <p className="text-sm text-gray-600 mt-1">
                          {result.message}
                        </p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        )}

        {/* تعليمات الاستخدام */}
        <Card>
          <CardHeader>
            <CardTitle>📋 تعليمات الاستخدام</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <h4 className="font-medium mb-2">1. 🔍 تشخيص مفصل:</h4>
              <p className="text-sm text-gray-600">
                تشخيص شامل لقاعدة البيانات مع تقرير مفصل - ابدأ بهذا أولاً!
              </p>
            </div>
            
            <div>
              <h4 className="font-medium mb-2">2. 🔧 إصلاح تلقائي:</h4>
              <p className="text-sm text-gray-600">
                محاولة إصلاح المشاكل تلقائياً مع اقتراحات محددة
              </p>
            </div>
            
            <div>
              <h4 className="font-medium mb-2">3. 🔗 اختبار اتصال:</h4>
              <p className="text-sm text-gray-600">
                اختبار الاتصال الأساسي بقاعدة البيانات
              </p>
            </div>
            
            <div>
              <h4 className="font-medium mb-2">4. 📊 فحص الجداول:</h4>
              <p className="text-sm text-gray-600">
                التحقق من وجود جميع الجداول المطلوبة
              </p>
            </div>
            
            <div>
              <h4 className="font-medium mb-2">5. 👤 إنشاء حساب تجريبي:</h4>
              <p className="text-sm text-gray-600">
                ينشئ حساب تجريبي كامل مع جميع البيانات (فحوصات، نتائج، إشعارات، اشتراك)
              </p>
            </div>
            
            <div>
              <h4 className="font-medium mb-2">6. 🔐 تسجيل دخول تجريبي:</h4>
              <p className="text-sm text-gray-600">
                يسجل الدخول بالحساب التجريبي تلقائياً (البريد: test.user@sihti-shifa.com)
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default TestAuth;
