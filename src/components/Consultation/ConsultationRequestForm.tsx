import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';

interface ConsultationRequestFormProps {
  onSubmit: (data: any) => void;
}

const ConsultationRequestForm: React.FC<ConsultationRequestFormProps> = ({ onSubmit }) => {
  const [consultationType, setConsultationType] = useState('chat');
  const [specialty, setSpecialty] = useState('');
  const [priority, setPriority] = useState('normal');
  const [symptoms, setSymptoms] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit({
      consultationType,
      specialty,
      priority,
      symptoms
    });
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>طلب استشارة طبية جديدة</CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Button
              type="button"
              variant={consultationType === 'chat' ? 'default' : 'outline'}
              className="h-20 flex flex-col"
              onClick={() => setConsultationType('chat')}
            >
              <div className="flex flex-col items-center">
                <span className="text-2xl mb-2">💬</span>
                <span>محادثة نصية</span>
              </div>
            </Button>
            <Button
              type="button"
              variant={consultationType === 'video' ? 'default' : 'outline'}
              className="h-20 flex flex-col"
              onClick={() => setConsultationType('video')}
            >
              <div className="flex flex-col items-center">
                <span className="text-2xl mb-2">🎥</span>
                <span>مكالمة فيديو</span>
              </div>
            </Button>
            <Button
              type="button"
              variant={consultationType === 'in_person' ? 'default' : 'outline'}
              className="h-20 flex flex-col"
              onClick={() => setConsultationType('in_person')}
            >
              <div className="flex flex-col items-center">
                <span className="text-2xl mb-2">🏥</span>
                <span>زيارة شخصية</span>
              </div>
            </Button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium mb-2">التخصص المطلوب</label>
              <Select value={specialty} onValueChange={setSpecialty}>
                <SelectTrigger>
                  <SelectValue placeholder="اختر التخصص" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="general">طب باطني</SelectItem>
                  <SelectItem value="cardiology">أمراض القلب</SelectItem>
                  <SelectItem value="endocrinology">الغدد الصماء</SelectItem>
                  <SelectItem value="dermatology">الأمراض الجلدية</SelectItem>
                  <SelectItem value="pediatrics">طب الأطفال</SelectItem>
                  <SelectItem value="neurology">أمراض الأعصاب</SelectItem>
                  <SelectItem value="orthopedics">العظام</SelectItem>
                  <SelectItem value="gynecology">أمراض النساء</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div>
              <label className="block text-sm font-medium mb-2">الأولوية</label>
              <Select value={priority} onValueChange={setPriority}>
                <SelectTrigger>
                  <SelectValue placeholder="اختر الأولوية" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="normal">عادي</SelectItem>
                  <SelectItem value="medium">متوسط</SelectItem>
                  <SelectItem value="urgent">عاجل</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">وصف الحالة أو الأعراض</label>
            <Textarea 
              value={symptoms}
              onChange={(e) => setSymptoms(e.target.value)}
              placeholder="اكتب وصفاً مفصلاً عن حالتك أو الأعراض التي تعاني منها..."
              className="min-h-32"
            />
          </div>

          <div className="p-4 bg-blue-50 rounded-lg">
            <h3 className="font-medium text-blue-900 mb-2">نصائح للحصول على أفضل استشارة:</h3>
            <ul className="text-sm text-blue-800 space-y-1">
              <li>• كن واضحاً ومفصلاً في وصف الأعراض</li>
              <li>• اذكر أي أدوية تتناولها حالياً</li>
              <li>• أرفق نتائج التحاليل إن وجدت</li>
              <li>• اذكر التاريخ المرضي ذا الصلة</li>
            </ul>
          </div>

          <Button type="submit" className="w-full" size="lg">
            إرسال الطلب
          </Button>
        </form>
      </CardContent>
    </Card>
  );
};

export default ConsultationRequestForm;