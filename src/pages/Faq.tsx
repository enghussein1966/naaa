import React from 'react';
import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from '@/components/ui/accordion';
import { HelpCircle, User, FileText, Shield, CreditCard } from 'lucide-react';

const faqData = {
  general: [
    {
      question: 'ما هي منصة صحتي شفاء؟',
      answer: 'هي منصة رقمية متكاملة تهدف إلى تسهيل إدارة ومتابعة التحاليل الطبية. تتيح للمستخدمين رفع نتائج التحاليل، الحصول على تفسيرات أولية باستخدام الذكاء الاصطناعي، ومتابعة المؤشرات الصحية مع مرور الوقت.',
    },
    {
      question: 'هل المنصة متاحة في جميع المناطق؟',
      answer: 'نعم، المنصة متاحة للاستخدام في جميع أنحاء العالم. خدمات المختبرات الشريكة قد تكون محددة بمناطق جغرافية معينة.',
    },
  ],
  account: [
    {
      question: 'كيف يمكنني إنشاء حساب جديد؟',
      answer: 'يمكنك إنشاء حساب جديد بسهولة عن طريق الضغط على زر \'تسجيل\' في الصفحة الرئيسية واتباع الخطوات المطلوبة، والتي تتضمن إدخال البريد الإلكتروني وكلمة المرور.',
    },
    {
      question: 'نسيت كلمة المرور، ماذا أفعل؟',
      answer: 'في صفحة تسجيل الدخول، انقر على رابط \'هل نسيت كلمة المرور؟\' واتبع التعليمات لإعادة تعيينها عبر بريدك الإلكتروني.',
    },
  ],
  privacy: [
    {
      question: 'هل بياناتي الصحية آمنة؟',
      answer: 'نعم، نحن نأخذ خصوصية وأمان بياناتك على محمل الجد. نستخدم أحدث تقنيات التشفير لحماية معلوماتك الشخصية والصحية، ولا نشاركها مع أي طرف ثالث بدون موافقتك الصريحة.',
    },
  ],
  payments: [
    {
      question: 'ما هي طرق الدفع المقبولة؟',
      answer: 'نحن نقبل جميع بطاقات الائتمان الرئيسية (فيزا، ماستركارد) بالإضافة إلى خيارات الدفع الرقمية الأخرى المتاحة في بلدك.',
    },
  ],
};

const Faq = () => {
  return (
    <div className="container mx-auto p-4 md:p-8">
      <div className="text-center mb-10">
        <HelpCircle className="mx-auto h-12 w-12 text-blue-500 mb-2" />
        <h1 className="text-4xl font-bold">الأسئلة الشائعة</h1>
        <p className="text-muted-foreground mt-2">كل ما تحتاج معرفته عن منصتنا في مكان واحد.</p>
      </div>

      <div className="max-w-4xl mx-auto">
        <h2 className="text-2xl font-bold mb-4 flex items-center"><User className="mr-2" /> أسئلة عامة</h2>
        <Accordion type="single" collapsible className="w-full mb-8">
          {faqData.general.map((item, index) => (
            <AccordionItem value={`general-${index}`} key={index}>
              <AccordionTrigger>{item.question}</AccordionTrigger>
              <AccordionContent>{item.answer}</AccordionContent>
            </AccordionItem>
          ))}
        </Accordion>

        <h2 className="text-2xl font-bold mb-4 flex items-center"><FileText className="mr-2" /> الحساب والإعدادات</h2>
        <Accordion type="single" collapsible className="w-full mb-8">
          {faqData.account.map((item, index) => (
            <AccordionItem value={`account-${index}`} key={index}>
              <AccordionTrigger>{item.question}</AccordionTrigger>
              <AccordionContent>{item.answer}</AccordionContent>
            </AccordionItem>
          ))}
        </Accordion>

        <h2 className="text-2xl font-bold mb-4 flex items-center"><Shield className="mr-2" /> الخصوصية والأمان</h2>
        <Accordion type="single" collapsible className="w-full mb-8">
          {faqData.privacy.map((item, index) => (
            <AccordionItem value={`privacy-${index}`} key={index}>
              <AccordionTrigger>{item.question}</AccordionTrigger>
              <AccordionContent>{item.answer}</AccordionContent>
            </AccordionItem>
          ))}
        </Accordion>

        <h2 className="text-2xl font-bold mb-4 flex items-center"><CreditCard className="mr-2" /> الدفع والاشتراكات</h2>
        <Accordion type="single" collapsible className="w-full">
          {faqData.payments.map((item, index) => (
            <AccordionItem value={`payments-${index}`} key={index}>
              <AccordionTrigger>{item.question}</AccordionTrigger>
              <AccordionContent>{item.answer}</AccordionContent>
            </AccordionItem>
          ))}
        </Accordion>
      </div>
    </div>
  );
};

export default Faq;
