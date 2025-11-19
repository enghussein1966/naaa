import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { useLanguage } from '@/hooks/useLanguage';
import { Globe } from 'lucide-react';

const LanguageTestPage = () => {
  const { language, setLanguage, t } = useLanguage();

  const languageOptions = [
    { code: 'ar', name: 'العربية' },
    { code: 'en', name: 'English' },
    { code: 'fr', name: 'Français' },
  ];

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-4xl mx-auto">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">اختبار اللغات المتعددة</h1>
          <p className="text-gray-600">اختبار تبديل اللغات في الوقت الفعلي</p>
        </div>

        <Card className="mb-8">
          <CardHeader>
            <CardTitle className="flex items-center">
              <Globe className="h-5 w-5 mr-2" />
              متحكم اللغات
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex flex-wrap gap-4">
              {languageOptions.map((lang) => (
                <Button
                  key={lang.code}
                  onClick={() => setLanguage(lang.code as 'ar' | 'en' | 'fr')}
                  variant={language === lang.code ? 'default' : 'outline'}
                  className="flex items-center"
                >
                  {lang.name}
                  {language === lang.code && (
                    <span className="ml-2 text-xs bg-white text-blue-600 rounded-full px-2 py-1">
                      نشط
                    </span>
                  )}
                </Button>
              ))}
            </div>
            
            <div className="mt-6 p-4 bg-gray-50 rounded-lg">
              <h3 className="font-medium mb-2">معلومات اللغة الحالية:</h3>
              <p><strong>رمز اللغة:</strong> {language}</p>
              <p><strong>اللغة الحالية:</strong> {
                language === 'ar' ? 'العربية' : 
                language === 'en' ? 'English' : 
                'Français'
              }</p>
            </div>
          </CardContent>
        </Card>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <Card>
            <CardHeader>
              <CardTitle>عناصر التنقل</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                <p><strong>الرئيسية:</strong> {t('nav.home')}</p>
                <p><strong>إرسال تحليل:</strong> {t('nav.submitAnalysis')}</p>
                <p><strong>النتائج:</strong> {t('nav.results')}</p>
                <p><strong>الملف الشخصي:</strong> {t('nav.profile')}</p>
                <p><strong>تسجيل الخروج:</strong> {t('nav.signOut')}</p>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>عناصر الدردشة</CardTitle>
          </CardHeader>
            <CardContent>
              <div className="space-y-2">
                <p><strong>عنوان الدردشة:</strong> {t('aiChat.title')}</p>
                <p><strong>وصف الدردشة:</strong> {t('aiChat.description')}</p>
                <p><strong>مُدخل الرسائل:</strong> {t('aiChat.inputPlaceholder')}</p>
                <p><strong>زر الإرسال:</strong> {t('aiChat.sendButton')}</p>
                <p><strong>إرفاق ملف:</strong> {t('aiChat.attachFile')}</p>
              </div>
            </CardContent>
          </Card>
        </div>

        <Card className="mt-6">
          <CardHeader>
            <CardTitle>أمثلة على اللغات</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="p-4 border rounded-lg">
                <h3 className="font-medium mb-2">العربية (الافتراضية)</h3>
                <p>هذا النص مكتوب باللغة العربية كمثال على كيفية عرض المحتوى باللغة العربية.</p>
              </div>
              
              <div className="p-4 border rounded-lg">
                <h3 className="font-medium mb-2">English (Default)</h3>
                <p>This text is written in English as an example of how content is displayed in English.</p>
              </div>
              
              <div className="p-4 border rounded-lg">
                <h3 className="font-medium mb-2">Français (French)</h3>
                <p>Ce texte est écrit en français comme exemple de la façon dont le contenu est affiché en français.</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default LanguageTestPage;