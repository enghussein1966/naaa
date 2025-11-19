import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Switch } from '@/components/ui/switch';
import { Button } from '@/components/ui/button';
import { Shield, Lock, Eye, FileText, Share2, Trash2, Key, Download, Upload, AlertTriangle, CheckCircle } from 'lucide-react';

const PrivacySecurity = () => {
  const [twoFactorEnabled, setTwoFactorEnabled] = useState(false);
  const [researchConsent, setResearchConsent] = useState(true);

  const handleExportData = () => {
    // In a real implementation, this would export user data
    alert('سيبدأ تصدير بياناتك قريباً. سيتم إرسال رابط التنزيل إلى بريدك الإلكتروني.');
  };

  const handleDeleteAccount = () => {
    if (confirm('هل أنت متأكد من رغبتك في حذف حسابك نهائياً؟ هذه العملية لا يمكن التراجع عنها وسيتم حذف جميع بياناتك بشكل دائم.')) {
      alert('سيتم حذف حسابك نهائياً خلال 30 يوماً. يمكنك إلغاء العملية خلال هذه الفترة عن طريق الاتصال بفريق الدعم.');
    }
  };

  return (
    <div className="container mx-auto p-4 md:p-8">
      <div className="text-center mb-12">
        <Shield className="mx-auto h-12 w-12 text-blue-500 mb-2" />
        <h1 className="text-4xl font-bold">الخصوصية والأمان</h1>
        <p className="text-muted-foreground mt-2">التزامنا بحماية بياناتك وإعدادات التحكم الخاصة بك.</p>
      </div>

      <div className="grid gap-8 lg:grid-cols-3">
        {/* Main Content - Privacy Policy and Security Information */}
        <div className="lg:col-span-2 space-y-8">
          {/* Security Measures */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center text-2xl">
                <Lock className="mr-3 h-6 w-6" />
                تدابير الأمان
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="flex items-start space-x-4 space-x-reverse">
                <CheckCircle className="h-6 w-6 text-green-500 mt-1 flex-shrink-0" />
                <div>
                  <h3 className="font-bold text-lg">تشفير البيانات</h3>
                  <p className="text-muted-foreground">جميع بياناتك مشفرة باستخدام تقنيات تشفير متقدمة أثناء النقل والتخزين.</p>
                </div>
              </div>
              
              <div className="flex items-start space-x-4 space-x-reverse">
                <CheckCircle className="h-6 w-6 text-green-500 mt-1 flex-shrink-0" />
                <div>
                  <h3 className="font-bold text-lg">الحماية على مستوى الصفوف (RLS)</h3>
                  <p className="text-muted-foreground">نظام حماية متقدم يضمن أن كل مستخدم يمكنه الوصول فقط لبياناته الخاصة.</p>
                </div>
              </div>
              
              <div className="flex items-start space-x-4 space-x-reverse">
                <CheckCircle className="h-6 w-6 text-green-500 mt-1 flex-shrink-0" />
                <div>
                  <h3 className="font-bold text-lg">المصادقة المتعددة العوامل</h3>
                  <p className="text-muted-foreground">حماية إضافية لحسابك باستخدام رموز التحقق عند تسجيل الدخول.</p>
                </div>
              </div>
              
              <div className="flex items-start space-x-4 space-x-reverse">
                <CheckCircle className="h-6 w-6 text-green-500 mt-1 flex-shrink-0" />
                <div>
                  <h3 className="font-bold text-lg">مراقبة مستمرة</h3>
                  <p className="text-muted-foreground">نظام مراقبة متقدم يكتشف ويمنع أي محاولات اختراق أو استخدام غير مصرح.</p>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Privacy Policy */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center text-2xl">
                <FileText className="mr-3 h-6 w-6" />
                سياسة الخصوصية
              </CardTitle>
            </CardHeader>
            <CardContent className="prose prose-sm max-w-none text-muted-foreground">
              <p>آخر تحديث: 23 أكتوبر 2025</p>
              <h4>1. مقدمة</h4>
              <p>نحن في "صحتي شفاء" نلتزم بحماية خصوصيتك. توضح هذه السياسة كيفية جمعنا واستخدامنا وحمايتنا لمعلوماتك الشخصية والصحية.</p>
              <h4>2. المعلومات التي نجمعها</h4>
              <p>نقوم بجمع المعلومات التي تقدمها مباشرة عند التسجيل (الاسم، البريد الإلكتروني)، والمعلومات الصحية التي ترفعها (نتائج التحاليل)، وبيانات الاستخدام لتحسين خدماتنا.</p>
              <h4>3. كيف نستخدم معلوماتك</h4>
              <p>تُستخدم معلوماتك لتقديم خدماتنا وتخصيصها، بما في ذلك تحليل البيانات الصحية، وتقديم التوصيات، والتواصل معك بشأن حسابك. لا نبيع بياناتك الشخصية لأطراف ثالثة.</p>
              <h4>4. أمان البيانات</h4>
              <p>نستخدم تدابير أمنية متقدمة، بما فيcluding التشفير الكامل (end-to-end encryption) لحماية بياناتك أثناء النقل والتخزين. يتم تخزين البيانات في خوادم آمنة ومتوافقة مع معايير الصناعة.</p>
              <h4>5. مشاركة البيانات</h4>
              <p>لا نشارك بياناتك مع أطراف ثالثة إلا في الحالات التالية: بموافقتك الصريحة، عند الالتزام بالقوانين، أو لتحسين خدماتنا مع ضمان إبقاء البيانات مجهولة الهوية.</p>
              <h4>6. حقوقك</h4>
              <p>لديك الحق في الوصول إلى بياناتك، تعديلها، حذفها، أو الاعتراض على معالجتها. يمكنك ممارسة هذه الحقوق في أي وقت عن طريق الاتصال بفريق الدعم.</p>
            </CardContent>
          </Card>

          {/* Data Management */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center text-2xl">
                <Upload className="mr-3 h-6 w-6" />
                إدارة البيانات
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <p className="text-muted-foreground">تحكم في بياناتك وقرر كيف تُستخدم:</p>
              
              <div className="flex items-center justify-between p-4 border rounded-lg">
                <div>
                  <h3 className="font-medium">تصدير بياناتي</h3>
                  <p className="text-sm text-muted-foreground">احصل على نسخة من جميع بياناتك بصيغة قابلة للقراءة</p>
                </div>
                <Button onClick={handleExportData} variant="outline">
                  <Download className="h-4 w-4 mr-2" />
                  تصدير
                </Button>
              </div>
              
              <div className="flex items-center justify-between p-4 border rounded-lg">
                <div>
                  <h3 className="font-medium">حذف الحساب</h3>
                  <p className="text-sm text-muted-foreground">احذف حسابك وجميع بياناتك بشكل دائم</p>
                </div>
                <Button onClick={handleDeleteAccount} variant="destructive">
                  <Trash2 className="h-4 w-4 mr-2" />
                  حذف
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Sidebar - Settings */}
        <div className="lg:col-span-1 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <Lock className="mr-2 h-5 w-5" />
                إعدادات الأمان
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <label htmlFor="2fa-switch" className="font-medium">المصادقة الثنائية (2FA)</label>
                  <p className="text-sm text-muted-foreground">حماية إضافية لحسابك</p>
                </div>
                <Switch 
                  id="2fa-switch" 
                  checked={twoFactorEnabled}
                  onCheckedChange={setTwoFactorEnabled}
                />
              </div>
              
              {twoFactorEnabled && (
                <div className="p-3 bg-green-50 rounded-lg border border-green-200">
                  <div className="flex items-center">
                    <CheckCircle className="h-4 w-4 text-green-600 mr-2" />
                    <span className="text-sm font-medium text-green-800">المصادقة الثنائية مفعلة</span>
                  </div>
                  <p className="text-xs text-green-700 mt-1">سيتم طلب رمز التحقق عند كل تسجيل دخول</p>
                </div>
              )}
              
              <Button variant="outline" className="w-full">
                <Key className="h-4 w-4 mr-2" />
                تغيير كلمة المرور
              </Button>
              
              <Button variant="outline" className="w-full">
                أجهزتي المتصلة
              </Button>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <Share2 className="mr-2 h-5 w-5" />
                إدارة مشاركة البيانات
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <label htmlFor="research-switch" className="text-sm font-medium">المساهمة في الأبحاث</label>
                  <p className="text-xs text-muted-foreground">مشاركة بيانات مجهولة الهوية للأبحاث الطبية</p>
                </div>
                <Switch 
                  id="research-switch" 
                  checked={researchConsent}
                  onCheckedChange={setResearchConsent}
                />
              </div>
              
              <Button variant="outline" className="w-full">
                إدارة الأذونات مع الأطباء
              </Button>
              
              <div className="p-3 bg-blue-50 rounded-lg border border-blue-200">
                <div className="flex items-center">
                  <Eye className="h-4 w-4 text-blue-600 mr-2" />
                  <span className="text-sm font-medium text-blue-800">بياناتك محمية</span>
                </div>
                <p className="text-xs text-blue-700 mt-1">جميع البيانات مجهولة الهوية قبل المشاركة</p>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <AlertTriangle className="mr-2 h-5 w-5" />
                تنبيهات الأمان
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="p-3 bg-yellow-50 rounded-lg border border-yellow-200">
                <div className="flex items-center">
                  <AlertTriangle className="h-4 w-4 text-yellow-600 mr-2" />
                  <span className="text-sm font-medium text-yellow-800">تنبيه أمان</span>
                </div>
                <p className="text-xs text-yellow-700 mt-1">آخر تسجيل دخول من عنوان IP جديد في 15 أكتوبر 2025</p>
              </div>
              
              <Button variant="outline" className="w-full">
                عرض سجل الأنشطة
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default PrivacySecurity;