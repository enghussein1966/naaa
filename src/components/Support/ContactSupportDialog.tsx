
import React, { useState } from 'react';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent } from '@/components/ui/card';
import { 
  MessageSquare, 
  Phone, 
  Mail, 
  Clock,
  CheckCircle,
  Send
} from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

interface Props {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

const ContactSupportDialog: React.FC<Props> = ({ open, onOpenChange }) => {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    phone: '',
    subject: '',
    message: '',
    priority: 'medium'
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const { toast } = useToast();

  const handleInputChange = (field: string, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);

    // Simulate API call
    setTimeout(() => {
      toast({
        title: "تم إرسال طلبك بنجاح",
        description: "سيتم التواصل معك في أقرب وقت ممكن",
      });
      setIsSubmitting(false);
      onOpenChange(false);
      // Reset form
      setFormData({
        name: '',
        email: '',
        phone: '',
        subject: '',
        message: '',
        priority: 'medium'
      });
    }, 2000);
  };

  const contactMethods = [
    {
      icon: <Phone className="h-5 w-5" />,
      title: 'الهاتف',
      value: '+966 123 456 7890',
      description: 'متاح 24/7',
      color: 'text-green-600'
    },
    {
      icon: <Mail className="h-5 w-5" />,
      title: 'البريد الإلكتروني',
      value: 'support@sehaty-shifa.com',
      description: 'رد خلال 2-4 ساعات',
      color: 'text-blue-600'
    },
    {
      icon: <MessageSquare className="h-5 w-5" />,
      title: 'الدردشة المباشرة',
      value: 'متوفرة الآن',
      description: 'رد فوري',
      color: 'text-purple-600'
    }
  ];

  const priorities = [
    { value: 'low', label: 'منخفض', color: 'bg-gray-100 text-gray-800' },
    { value: 'medium', label: 'متوسط', color: 'bg-yellow-100 text-yellow-800' },
    { value: 'high', label: 'عالي', color: 'bg-orange-100 text-orange-800' },
    { value: 'urgent', label: 'عاجل', color: 'bg-red-100 text-red-800' }
  ];

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-4xl max-h-[85vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="text-xl font-bold text-medical-blue">
            اتصال بفريق الدعم الفني
          </DialogTitle>
          <DialogDescription>
            نحن هنا لمساعدتك في أي وقت. اختر الطريقة المناسبة للتواصل معنا
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-6">
          {/* Contact Methods */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {contactMethods.map((method, index) => (
              <Card key={index}>
                <CardContent className="p-4 text-center">
                  <div className={`inline-flex p-2 rounded-full bg-gray-50 ${method.color} mb-2`}>
                    {method.icon}
                  </div>
                  <h3 className="font-semibold mb-1">{method.title}</h3>
                  <p className="text-sm font-medium">{method.value}</p>
                  <p className="text-xs text-gray-500">{method.description}</p>
                </CardContent>
              </Card>
            ))}
          </div>

          {/* Support Hours */}
          <Card className="bg-blue-50">
            <CardContent className="p-4">
              <div className="flex items-center space-x-2 space-x-reverse">
                <Clock className="h-5 w-5 text-blue-600" />
                <div>
                  <h3 className="font-semibold text-blue-900">ساعات الدعم الفني</h3>
                  <p className="text-sm text-blue-700">
                    متوفرون على مدار الساعة طوال أيام الأسبوع لخدمتكم
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Contact Form */}
          <Card>
            <CardContent className="p-6">
              <h3 className="text-lg font-bold mb-4">إرسال طلب دعم</h3>
              <form onSubmit={handleSubmit} className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="name">الاسم الكامل *</Label>
                    <Input
                      id="name"
                      value={formData.name}
                      onChange={(e) => handleInputChange('name', e.target.value)}
                      placeholder="أدخل اسمك الكامل"
                      required
                    />
                  </div>
                  <div>
                    <Label htmlFor="email">البريد الإلكتروني *</Label>
                    <Input
                      id="email"
                      type="email"
                      value={formData.email}
                      onChange={(e) => handleInputChange('email', e.target.value)}
                      placeholder="example@email.com"
                      required
                    />
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="phone">رقم الهاتف</Label>
                    <Input
                      id="phone"
                      value={formData.phone}
                      onChange={(e) => handleInputChange('phone', e.target.value)}
                      placeholder="+966 50 123 4567"
                    />
                  </div>
                  <div>
                    <Label htmlFor="priority">أولوية الطلب</Label>
                    <div className="flex flex-wrap gap-2 mt-1">
                      {priorities.map((priority) => (
                        <Badge
                          key={priority.value}
                          variant={formData.priority === priority.value ? "default" : "outline"}
                          className={`cursor-pointer ${formData.priority === priority.value ? priority.color : ''}`}
                          onClick={() => handleInputChange('priority', priority.value)}
                        >
                          {priority.label}
                        </Badge>
                      ))}
                    </div>
                  </div>
                </div>

                <div>
                  <Label htmlFor="subject">موضوع الطلب *</Label>
                  <Input
                    id="subject"
                    value={formData.subject}
                    onChange={(e) => handleInputChange('subject', e.target.value)}
                    placeholder="اكتب موضوع طلبك هنا"
                    required
                  />
                </div>

                <div>
                  <Label htmlFor="message">تفاصيل الطلب *</Label>
                  <Textarea
                    id="message"
                    value={formData.message}
                    onChange={(e) => handleInputChange('message', e.target.value)}
                    placeholder="اشرح طلبك أو مشكلتك بالتفصيل..."
                    rows={5}
                    required
                  />
                </div>

                <div className="flex justify-end space-x-2 space-x-reverse">
                  <Button
                    type="button"
                    variant="outline"
                    onClick={() => onOpenChange(false)}
                  >
                    إلغاء
                  </Button>
                  <Button 
                    type="submit" 
                    disabled={isSubmitting}
                    className="bg-medical-blue hover:bg-blue-700"
                  >
                    {isSubmitting ? (
                      'جاري الإرسال...'
                    ) : (
                      <>
                        <Send className="h-4 w-4 mr-2" />
                        إرسال الطلب
                      </>
                    )}
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>

          {/* FAQ Section */}
          <Card>
            <CardContent className="p-6">
              <h3 className="text-lg font-bold mb-4">الأسئلة الشائعة</h3>
              <div className="space-y-3">
                <div className="flex items-start space-x-2 space-x-reverse">
                  <CheckCircle className="h-4 w-4 text-green-600 mt-0.5 flex-shrink-0" />
                  <div>
                    <p className="font-medium">كم من الوقت يستغرق الحصول على النتائج؟</p>
                    <p className="text-sm text-gray-600">عادة ما تكون النتائج جاهزة خلال 12 ساعة من تقديم العينة.</p>
                  </div>
                </div>
                <div className="flex items-start space-x-2 space-x-reverse">
                  <CheckCircle className="h-4 w-4 text-green-600 mt-0.5 flex-shrink-0" />
                  <div>
                    <p className="font-medium">هل البيانات الطبية آمنة؟</p>
                    <p className="text-sm text-gray-600">نعم، نحن نلتزم بأعلى معايير الأمان وحماية البيانات الطبية.</p>
                  </div>
                </div>
                <div className="flex items-start space-x-2 space-x-reverse">
                  <CheckCircle className="h-4 w-4 text-green-600 mt-0.5 flex-shrink-0" />
                  <div>
                    <p className="font-medium">كيف يمكنني تحديث معلوماتي الشخصية؟</p>
                    <p className="text-sm text-gray-600">يمكنك تحديث معلوماتك من خلال صفحة الملف الشخصي.</p>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </DialogContent>
    </Dialog>
  );
};

export default ContactSupportDialog;
