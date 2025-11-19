import React from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Switch } from '@/components/ui/switch';
import { Button } from '@/components/ui/button';
import { Checkbox } from '@/components/ui/checkbox';
import { Bell, Mail, MessageSquare, Smartphone } from 'lucide-react';

const notificationCategories = [
  {
    id: 'results',
    title: 'نتائج التحاليل',
    description: 'تلقي إشعار عند صدور نتائج تحاليلك الجديدة.',
    channels: { email: true, push: true, sms: false },
  },
  {
    id: 'reminders',
    title: 'تذكيرات الأدوية',
    description: 'تذكير بمواعيد تناول جرعات الأدوية الخاصة بك.',
    channels: { email: false, push: true, sms: true },
  },
  {
    id: 'appointments',
    title: 'المواعيد المجدولة',
    description: 'تذكيرات بالمواعيد القادمة للتحاليل أو الاستشارات.',
    channels: { email: true, push: true, sms: true },
  },
  {
    id: 'community',
    title: 'تفاعلات المجتمع الصحي',
    description: 'إشعارات حول الردود على منشوراتك أو الرسائل الجديدة.',
    channels: { email: true, push: false, sms: false },
  },
  {
    id: 'promotions',
    title: 'العروض والتحديثات',
    description: 'تلقي إشعارات حول الميزات الجديدة والعروض الخاصة من المنصة.',
    channels: { email: true, push: false, sms: false },
  },
];

const NotificationSettings = () => {
  return (
    <div className="container mx-auto p-4 md:p-8">
      <div className="text-center mb-12">
        <Bell className="mx-auto h-12 w-12 text-blue-500 mb-2" />
        <h1 className="text-4xl font-bold">إعدادات الإشعارات</h1>
        <p className="text-muted-foreground mt-2">تحكم في كيفية ووقت تواصلنا معك.</p>
      </div>

      <Card className="max-w-4xl mx-auto">
        <CardHeader>
          <CardTitle>قنوات الإشعارات</CardTitle>
          <CardDescription>اختر القنوات التي تفضل تلقي الإشعارات من خلالها.</CardDescription>
        </CardHeader>
        <CardContent className="grid gap-6 sm:grid-cols-3">
          <div className="flex items-center space-x-2 space-x-reverse">
            <Checkbox id="email-channel" defaultChecked />
            <label htmlFor="email-channel" className="flex items-center font-medium">
              <Mail className="mr-2 h-5 w-5" />
              البريد الإلكتروني
            </label>
          </div>
          <div className="flex items-center space-x-2 space-x-reverse">
            <Checkbox id="push-channel" defaultChecked />
            <label htmlFor="push-channel" className="flex items-center font-medium">
              <Smartphone className="mr-2 h-5 w-5" />
              إشعارات التطبيق
            </label>
          </div>
          <div className="flex items-center space-x-2 space-x-reverse">
            <Checkbox id="sms-channel" />
            <label htmlFor="sms-channel" className="flex items-center font-medium">
              <MessageSquare className="mr-2 h-5 w-5" />
              رسائل نصية (SMS)
            </label>
          </div>
        </CardContent>
      </Card>

      <div className="max-w-4xl mx-auto mt-8">
        <h2 className="text-2xl font-bold mb-4">أنواع الإشعارات</h2>
        <div className="space-y-6">
          {notificationCategories.map(category => (
            <Card key={category.id}>
              <CardHeader>
                <CardTitle>{category.title}</CardTitle>
                <CardDescription>{category.description}</CardDescription>
              </CardHeader>
              <CardContent className="flex flex-col sm:flex-row sm:justify-between sm:items-center space-y-4 sm:space-y-0">
                <p className="font-semibold">تفعيل عبر:</p>
                <div className="flex items-center space-x-4 space-x-reverse">
                  <div className="flex items-center space-x-2 space-x-reverse">
                    <Switch id={`email-${category.id}`} defaultChecked={category.channels.email} />
                    <label htmlFor={`email-${category.id}`}>بريد إلكتروني</label>
                  </div>
                  <div className="flex items-center space-x-2 space-x-reverse">
                    <Switch id={`push-${category.id}`} defaultChecked={category.channels.push} />
                    <label htmlFor={`push-${category.id}`}>التطبيق</label>
                  </div>
                  <div className="flex items-center space-x-2 space-x-reverse">
                    <Switch id={`sms-${category.id}`} defaultChecked={category.channels.sms} />
                    <label htmlFor={`sms-${category.id}`}>SMS</label>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>

      <div className="max-w-4xl mx-auto mt-8 text-center">
        <Button size="lg">حفظ التغييرات</Button>
      </div>
    </div>
  );
};

export default NotificationSettings;
