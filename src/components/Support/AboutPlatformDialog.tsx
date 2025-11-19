
import React from 'react';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from '@/components/ui/dialog';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent } from '@/components/ui/card';
import { 
  Microscope, 
  Brain, 
  Shield, 
  Clock, 
  Award,
  Users,
  BarChart3,
  Zap
} from 'lucide-react';

interface Props {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

const AboutPlatformDialog: React.FC<Props> = ({ open, onOpenChange }) => {
  const features = [
    {
      icon: <Brain className="h-6 w-6" />,
      title: 'الذكاء الاصطناعي الطبي',
      description: 'تحليل متقدم للنتائج باستخدام خوارزميات الذكاء الاصطناعي المتطورة'
    },
    {
      icon: <Shield className="h-6 w-6" />,
      title: 'الأمان والخصوصية',
      description: 'حماية قصوى للبيانات الطبية وفقاً لأعلى المعايير الدولية'
    },
    {
      icon: <Clock className="h-6 w-6" />,
      title: 'نتائج سريعة',
      description: 'الحصول على النتائج والتوصيات خلال 12 ساعة كحد أقصى'
    },
    {
      icon: <Award className="h-6 w-6" />,
      title: 'دقة عالية',
      description: 'دقة تشخيصية تصل إلى 99.2% بفضل التقنيات المتقدمة'
    }
  ];

  const stats = [
    { label: 'تحاليل منجزة', value: '24,500+', color: 'text-blue-600' },
    { label: 'مستخدم نشط', value: '15,200+', color: 'text-green-600' },
    { label: 'مختبر شريك', value: '150+', color: 'text-purple-600' },
    { label: 'طبيب استشاري', value: '85+', color: 'text-orange-600' }
  ];

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-4xl max-h-[80vh] overflow-y-auto">
        <DialogHeader className="text-center">
          <div className="flex items-center justify-center mb-4">
            <div className="p-3 bg-medical-blue rounded-full">
              <Microscope className="h-8 w-8 text-white" />
            </div>
          </div>
          <DialogTitle className="text-2xl font-bold text-medical-blue">
            منصة صحتي شفاء للتحاليل الطبية
          </DialogTitle>
          <DialogDescription className="text-lg">
            منصة تحليلية شاملة تستخدم أحدث التقنيات لتقديم تشخيص دقيق وتوصيات طبية مخصصة
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-6">
          {/* Platform Stats */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {stats.map((stat, index) => (
              <Card key={index}>
                <CardContent className="p-4 text-center">
                  <div className={`text-2xl font-bold ${stat.color}`}>
                    {stat.value}
                  </div>
                  <div className="text-sm text-gray-600">{stat.label}</div>
                </CardContent>
              </Card>
            ))}
          </div>

          {/* About Section */}
          <div className="space-y-4">
            <h3 className="text-xl font-bold">عن المنصة</h3>
            <div className="text-gray-700 space-y-2">
              <p>
                تأسست منصة صحتي شفاء عام 2020 بهدف ثورة حقيقية في مجال التحاليل الطبية والتشخيص. 
                نحن نجمع بين الخبرة الطبية التراكمية والتكنولوجيا المتطورة لتقديم خدمات تحليلية تتسم بالدقة والسرعة.
              </p>
              <p>
                تعتمد منصتنا على خوارزميات الذكاء الاصطناعي المتقدمة المدربة على ملايين العينات الطبية، 
                مما يمكننا من تقديم تشخيص دقيق وتوصيات طبية مخصصة لكل حالة على حدة.
              </p>
            </div>
          </div>

          {/* Features */}
          <div className="space-y-4">
            <h3 className="text-xl font-bold">المميزات الرئيسية</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {features.map((feature, index) => (
                <Card key={index}>
                  <CardContent className="p-4">
                    <div className="flex items-start space-x-3 space-x-reverse">
                      <div className="p-2 bg-blue-50 rounded-lg text-medical-blue">
                        {feature.icon}
                      </div>
                      <div>
                        <h4 className="font-semibold mb-1">{feature.title}</h4>
                        <p className="text-sm text-gray-600">{feature.description}</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>

          {/* Mission & Vision */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <Card>
              <CardContent className="p-6">
                <h3 className="text-lg font-bold mb-3 text-medical-blue">رؤيتنا</h3>
                <p className="text-gray-700">
                  أن نكون المنصة الرائدة في المنطقة العربية لتقديم خدمات التحاليل الطبية المدعومة 
                  بالذكاء الاصطناعي، مع ضمان أعلى معايير الجودة والدقة.
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardContent className="p-6">
                <h3 className="text-lg font-bold mb-3 text-medical-green">رسالتنا</h3>
                <p className="text-gray-700">
                  تمكين الأفراد والأطباء من اتخاذ قرارات صحية مدروسة من خلال توفير تحاليل دقيقة 
                  وتوصيات طبية مخصصة وسهلة الفهم.
                </p>
              </CardContent>
            </Card>
          </div>

          {/* Certifications */}
          <div className="space-y-4">
            <h3 className="text-xl font-bold">الشهادات والاعتمادات</h3>
            <div className="flex flex-wrap gap-2">
              <Badge variant="outline" className="text-green-700 border-green-300">
                ISO 15189 معتمد
              </Badge>
              <Badge variant="outline" className="text-blue-700 border-blue-300">
                ISO 27001 أمان المعلومات
              </Badge>
              <Badge variant="outline" className="text-purple-700 border-purple-300">
                HIPAA متوافق
              </Badge>
              <Badge variant="outline" className="text-orange-700 border-orange-300">
                وزارة الصحة العراقية
              </Badge>
              <Badge variant="outline" className="text-red-700 border-red-300">
                وزارة الصحة العراقية
              </Badge>
            </div>
          </div>

          {/* Contact Info */}
          <Card className="bg-gray-50">
            <CardContent className="p-6">
              <h3 className="text-lg font-bold mb-3">معلومات التواصل</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                <div>
                  <p><strong>العنوان:</strong> الديوانية، العراق</p>
                  <p><strong>الهاتف:</strong> +964 781 642 4887</p>
                </div>
                <div>
                  <p><strong>البريد الإلكتروني:</strong> info@sehaty-shifa.iq</p>
                  <p><strong>ساعات العمل:</strong> 24/7 دعم فني</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </DialogContent>
    </Dialog>
  );
};

export default AboutPlatformDialog;
