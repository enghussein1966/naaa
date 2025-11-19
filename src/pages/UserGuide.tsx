import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { BookOpen, UserPlus, Upload, BarChart2, FlaskConical, Bell, Settings } from 'lucide-react';

const guideSections = [
  {
    id: 'getting-started',
    title: 'البداية السريعة',
    icon: UserPlus,
    steps: [
      { title: '1. إنشاء حساب',
        description: 'ابدأ بإنشاء حساب جديد باستخدام بريدك الإلكتروني. ستحصل على وصول فوري إلى جميع الميزات الأساسية للمنصة.',
      },
      { title: '2. إكمال ملفك الشخصي',
        description: 'املأ معلوماتك الشخصية الأساسية في صفحة الملف الشخصي. هذا يساعد في تخصيص تجربتك.',
      },
    ],
  },
  {
    id: 'uploading-results',
    title: 'رفع وإدارة التحاليل',
    icon: Upload,
    steps: [
      { title: '1. اذهب إلى صفحة إرسال تحليل',
        description: 'من القائمة الجانبية، اختر \'إرسال تحليل\' لبدء عملية رفع تقرير طبي جديد.',
      },
      { title: '2. اختر ملف التقرير',
        description: 'يمكنك سحب وإفلات ملف PDF أو صورة للتقرير، أو النقر لاختياره من جهازك.',
      },
      { title: '3. عرض النتائج',
        description: 'بعد الرفع، ستجد تحليلك في صفحة \'النتائج\'. يمكنك عرض التفاصيل وطباعة التقارير من هناك.',
      },
    ],
  },
  {
    id: 'ai-analysis',
    title: 'استخدام تحليل الذكاء الاصطناعي',
    icon: FlaskConical,
    steps: [
      { title: '1. انتقل إلى صفحة تحليل AI',
        description: 'من قسم \'الميزات المتقدمة\' في القائمة، اختر \'تحليل الذكاء الاصطناعي\'.',
      },
      { title: '2. ارفع تقريرك',
        description: 'اتبع نفس خطوات رفع الملفات. سيقوم نظامنا الذكي بقراءة التقرير واستخلاص البيانات.',
      },
      { title: '3. احصل على ملخص فوري',
        description: 'ستحصل على ملخص سهل الفهم للمؤشرات الحيوية الرئيسية، مع تحديد القيم الطبيعية وغير الطبيعية.',
      },
    ],
  },
  {
    id: 'health-tracking',
    title: 'تتبع المؤشرات الصحية',
    icon: BarChart2,
    steps: [
      { title: '1. سجل قراءاتك اليومية',
        description: 'في صفحة \'تتبع الصحة\', يمكنك إضافة قراءاتك اليومية مثل سكر الدم، ضغط الدم، والوزن.',
      },
      { title: '2. شاهد الرسوم البيانية',
        description: 'تعرض الصفحة رسومًا بيانية توضح تطور مؤشراتك الصحية مع مرور الوقت، مما يساعدك على فهم حالتك بشكل أفضل.',
      },
    ],
  },
];

const UserGuide = () => {
  return (
    <div className="container mx-auto p-4 md:p-8">
      <div className="text-center mb-12">
        <BookOpen className="mx-auto h-12 w-12 text-blue-500 mb-2" />
        <h1 className="text-4xl font-bold">دليل المستخدم</h1>
        <p className="text-muted-foreground mt-2">دليلك خطوة بخطوة للاستفادة القصوى من منصة صحتي شفاء.</p>
      </div>

      <div className="grid gap-8 md:grid-cols-2">
        {guideSections.map(section => {
          const Icon = section.icon;
          return (
            <Card key={section.id}>
              <CardHeader>
                <CardTitle className="flex items-center text-2xl">
                  <Icon className="mr-3 h-8 w-8 text-blue-500" />
                  {section.title}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ul className="space-y-4">
                  {section.steps.map((step, index) => (
                    <li key={index} className="flex">
                      <div className="flex flex-col items-center mr-4">
                        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-blue-500 text-white flex items-center justify-center font-bold">
                          {step.title.charAt(0)}
                        </div>
                        {index !== section.steps.length - 1 && (
                          <div className="w-px h-full bg-gray-300"></div>
                        )}
                      </div>
                      <div>
                        <h4 className="font-semibold">{step.title}</h4>
                        <p className="text-muted-foreground text-sm">{step.description}</p>
                      </div>
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          );
        })}
      </div>
    </div>
  );
};

export default UserGuide;
