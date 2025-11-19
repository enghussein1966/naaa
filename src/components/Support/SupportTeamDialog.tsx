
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
import { Button } from '@/components/ui/button';
import { 
  Users, 
  Award, 
  Stethoscope, 
  Brain, 
  Shield, 
  Zap,
  Mail,
  Phone,
  MapPin,
  Calendar
} from 'lucide-react';

interface Props {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

const SupportTeamDialog: React.FC<Props> = ({ open, onOpenChange }) => {
  const teamMembers = [
    {
      name: 'د. أحمد محمد العلي',
      position: 'رئيس الفريق الطبي',
      specialization: 'أمراض الباطنة والغدد الصماء',
      experience: '15 سنة',
      image: 'https://images.unsplash.com/photo-1612349317150-e413f6a5b16d?w=150&h=150&fit=crop&crop=face',
      qualifications: ['دكتوراه في الطب', 'زمالة أمريكية', 'عضو الكلية الملكية'],
      contact: 'ahmad.ali@sehaty-shifa.com'
    },
    {
      name: 'د. فاطمة سالم النور',
      position: 'استشاري علم الأمراض',
      specialization: 'تحليل الأنسجة والخلايا',
      experience: '12 سنة',
      image: 'https://images.unsplash.com/photo-1559839734-2b71ea197ec2?w=150&h=150&fit=crop&crop=face',
      qualifications: ['دكتوراه في علم الأمراض', 'زمالة بريطانية', 'خبير في الفحص المجهري'],
      contact: 'fatima.noor@sehaty-shifa.com'
    },
    {
      name: 'م. سارة عبدالله القحطاني',
      position: 'مدير تقنية المعلومات',
      specialization: 'الذكاء الاصطناعي الطبي',
      experience: '8 سنوات',
      image: 'https://images.unsplash.com/photo-1580489944761-15a19d654956?w=150&h=150&fit=crop&crop=face',
      qualifications: ['ماجستير هندسة الحاسوب', 'خبير في التعلم الآلي', 'معتمد AWS'],
      contact: 'sara.qahtani@sehaty-shifa.com'
    },
    {
      name: 'أ. خالد يوسف المطيري',
      position: 'مدير خدمة العملاء',
      specialization: 'دعم فني وخدمة العملاء',
      experience: '10 سنوات',
      image: 'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=150&h=150&fit=crop&crop=face',
      qualifications: ['بكالوريوس إدارة أعمال', 'خبير في خدمة العملاء', 'معتمد ITIL'],
      contact: 'khalid.mutairi@sehaty-shifa.com'
    }
  ];

  const supportStats = [
    { icon: <Users className="h-6 w-6" />, label: 'أعضاء الفريق', value: '85+' },
    { icon: <Award className="h-6 w-6" />, label: 'سنوات الخبرة', value: '200+' },
    { icon: <Stethoscope className="h-6 w-6" />, label: 'استشاري طبي', value: '25+' },
    { icon: <Brain className="h-6 w-6" />, label: 'خبير تقني', value: '30+' }
  ];

  const departments = [
    {
      name: 'الفريق الطبي',
      description: 'أطباء واستشاريون متخصصون في مختلف المجالات الطبية',
      icon: <Stethoscope className="h-6 w-6" />,
      color: 'text-blue-600 bg-blue-50'
    },
    {
      name: 'فريق التقنية',
      description: 'مهندسين ومطورون متخصصون في الذكاء الاصطناعي والتحليل',
      icon: <Brain className="h-6 w-6" />,
      color: 'text-purple-600 bg-purple-50'
    },
    {
      name: 'فريق الأمان',
      description: 'خبراء أمن المعلومات لحماية البيانات الطبية',
      icon: <Shield className="h-6 w-6" />,
      color: 'text-green-600 bg-green-50'
    },
    {
      name: 'فريق الدعم',
      description: 'متخصصون في خدمة العملاء والدعم الفني',
      icon: <Zap className="h-6 w-6" />,
      color: 'text-orange-600 bg-orange-50'
    }
  ];

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-6xl max-h-[85vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="text-2xl font-bold text-medical-blue">
            الفرق والمنظمات الداعمة للمنصة
          </DialogTitle>
          <DialogDescription>
            تعرف على الفريق المتخصص الذي يقف وراء منصة صحتي شفاء والشركاء الداعمين لنا
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-8">
          {/* Support Statistics */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {supportStats.map((stat, index) => (
              <Card key={index}>
                <CardContent className="p-4 text-center">
                  <div className="flex justify-center mb-2 text-medical-blue">
                    {stat.icon}
                  </div>
                  <div className="text-2xl font-bold text-medical-blue">{stat.value}</div>
                  <div className="text-sm text-gray-600">{stat.label}</div>
                </CardContent>
              </Card>
            ))}
          </div>

          {/* Team Members */}
          <div className="space-y-4">
            <h3 className="text-xl font-bold">أعضاء الفريق الأساسي</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {teamMembers.map((member, index) => (
                <Card key={index}>
                  <CardContent className="p-6">
                    <div className="flex items-start space-x-4 space-x-reverse">
                      <img
                        src={member.image}
                        alt={member.name}
                        className="w-16 h-16 rounded-full object-cover"
                      />
                      <div className="flex-1">
                        <h4 className="font-bold text-lg">{member.name}</h4>
                        <p className="text-medical-blue font-medium">{member.position}</p>
                        <p className="text-sm text-gray-600 mb-2">{member.specialization}</p>
                        
                        <div className="flex items-center space-x-2 space-x-reverse mb-2">
                          <Calendar className="h-4 w-4 text-gray-500" />
                          <span className="text-sm text-gray-600">خبرة {member.experience}</span>
                        </div>

                        <div className="flex flex-wrap gap-1 mb-3">
                          {member.qualifications.map((qual, idx) => (
                            <Badge key={idx} variant="outline" className="text-xs">
                              {qual}
                            </Badge>
                          ))}
                        </div>

                        <div className="flex items-center space-x-2 space-x-reverse">
                          <Mail className="h-4 w-4 text-gray-400" />
                          <span className="text-sm text-gray-600">{member.contact}</span>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>

          {/* Departments */}
          <div className="space-y-4">
            <h3 className="text-xl font-bold">الأقسام المتخصصة</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {departments.map((dept, index) => (
                <Card key={index}>
                  <CardContent className="p-4">
                    <div className="flex items-start space-x-3 space-x-reverse">
                      <div className={`p-2 rounded-lg ${dept.color}`}>
                        {dept.icon}
                      </div>
                      <div>
                        <h4 className="font-semibold mb-1">{dept.name}</h4>
                        <p className="text-sm text-gray-600">{dept.description}</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>

          {/* Partner Organizations */}
          <div className="space-y-4">
            <h3 className="text-xl font-bold">الشركاء والمنظمات الداعمة</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <Card>
                <CardContent className="p-4 text-center">
                  <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-3">
                    <Award className="h-6 w-6 text-green-600" />
                  </div>
                  <h4 className="font-semibold mb-2">وزارة الصحة العراقية</h4>
                  <p className="text-sm text-gray-600">ترخيص وإشراف رسمي</p>
                </CardContent>
              </Card>

              <Card>
                <CardContent className="p-4 text-center">
                  <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-3">
                    <Shield className="h-6 w-6 text-blue-600" />
                  </div>
                  <h4 className="font-semibold mb-2">هيئة المعلومات العراقية</h4>
                  <p className="text-sm text-gray-600">حماية وأمان البيانات</p>
                </CardContent>
              </Card>

              <Card>
                <CardContent className="p-4 text-center">
                  <div className="w-12 h-12 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-3">
                    <Brain className="h-6 w-6 text-purple-600" />
                  </div>
                  <h4 className="font-semibold mb-2">جامعة الديوانية</h4>
                  <p className="text-sm text-gray-600">شراكة في البحث والتطوير</p>
                </CardContent>
              </Card>
            </div>
          </div>

          {/* Contact Information */}
          <Card className="bg-gradient-to-r from-medical-blue to-medical-teal text-white">
            <CardContent className="p-6">
              <h3 className="text-xl font-bold mb-4">تواصل مع الفريق</h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="flex items-center space-x-2 space-x-reverse">
                  <Phone className="h-5 w-5" />
                  <div>
                    <p className="font-medium">هاتف الطوارئ</p>
                    <p className="text-sm opacity-90">+964 781 642 4887</p>
                  </div>
                </div>
                <div className="flex items-center space-x-2 space-x-reverse">
                  <Mail className="h-5 w-5" />
                  <div>
                    <p className="font-medium">البريد الإلكتروني</p>
                    <p className="text-sm opacity-90">team@sehaty-shifa.iq</p>
                  </div>
                </div>
                <div className="flex items-center space-x-2 space-x-reverse">
                  <MapPin className="h-5 w-5" />
                  <div>
                    <p className="font-medium">المقر الرئيسي</p>
                    <p className="text-sm opacity-90">الديوانية، العراق</p>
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

export default SupportTeamDialog;
