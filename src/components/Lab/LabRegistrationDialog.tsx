
import React, { useState } from 'react';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Checkbox } from '@/components/ui/checkbox';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Separator } from '@/components/ui/separator';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { 
  Building, 
  MapPin, 
  Phone, 
  Mail, 
  FileText, 
  Users, 
  Calendar,
  Shield,
  Award,
  Clock,
  CheckCircle,
  Upload,
  Plus,
  X
} from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

interface Props {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

const LabRegistrationDialog: React.FC<Props> = ({ open, onOpenChange }) => {
  const { toast } = useToast();
  const [currentStep, setCurrentStep] = useState(1);
  const [formData, setFormData] = useState({
    // Basic Information
    labName: '',
    labNameEn: '',
    licenseNumber: '',
    establishmentDate: '',
    labType: '',
    
    // Contact Information
    phone: '',
    mobile: '',
    email: '',
    website: '',
    address: '',
    city: '',
    region: '',
    postalCode: '',
    
    // Services
    services: [] as string[],
    specializations: [] as string[],
    workingHours: {
      weekdays: { from: '', to: '' },
      weekends: { from: '', to: '' }
    },
    
    // Staff Information
    totalStaff: '',
    medicalStaff: '',
    technicalStaff: '',
    adminStaff: '',
    
    // Certifications
    certifications: [] as string[],
    accreditations: [] as string[],
    
    // Equipment
    equipment: [] as string[],
    
    // Terms
    agreedToTerms: false,
    agreedToPrivacy: false,
    receiveUpdates: false
  });

  const totalSteps = 6;
  const progress = (currentStep / totalSteps) * 100;

  const handleInputChange = (field: string, value: any) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleArrayAdd = (field: string, value: string) => {
    if (value.trim()) {
      setFormData(prev => ({
        ...prev,
        [field]: [...(prev[field] as string[]), value.trim()]
      }));
    }
  };

  const handleArrayRemove = (field: string, index: number) => {
    setFormData(prev => ({
      ...prev,
      [field]: (prev[field] as string[]).filter((_, i) => i !== index)
    }));
  };

  const nextStep = () => {
    if (currentStep < totalSteps) {
      setCurrentStep(currentStep + 1);
    }
  };

  const prevStep = () => {
    if (currentStep > 1) {
      setCurrentStep(currentStep - 1);
    }
  };

  const handleSubmit = () => {
    if (!formData.agreedToTerms || !formData.agreedToPrivacy) {
      toast({
        title: "خطأ",
        description: "يجب الموافقة على الشروط والأحكام وسياسة الخصوصية",
        variant: "destructive"
      });
      return;
    }

    toast({
      title: "تم إرسال الطلب بنجاح",
      description: "سيتم مراجعة طلب تسجيل المختبر والرد عليك خلال 3-5 أيام عمل"
    });
    
    onOpenChange(false);
    setCurrentStep(1);
  };

  const ServiceInput = ({ field, placeholder }: { field: string, placeholder: string }) => {
    const [inputValue, setInputValue] = useState('');
    
    return (
      <div className="space-y-2">
        <div className="flex gap-2">
          <Input
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder={placeholder}
            onKeyPress={(e) => {
              if (e.key === 'Enter') {
                e.preventDefault();
                handleArrayAdd(field, inputValue);
                setInputValue('');
              }
            }}
          />
          <Button
            type="button"
            onClick={() => {
              handleArrayAdd(field, inputValue);
              setInputValue('');
            }}
            size="sm"
          >
            <Plus className="h-4 w-4" />
          </Button>
        </div>
        <div className="flex flex-wrap gap-2">
          {(formData[field] as string[]).map((item, index) => (
            <Badge key={index} variant="secondary" className="flex items-center gap-1">
              {item}
              <X 
                className="h-3 w-3 cursor-pointer" 
                onClick={() => handleArrayRemove(field, index)}
              />
            </Badge>
          ))}
        </div>
      </div>
    );
  };

  const renderStepContent = () => {
    switch (currentStep) {
      case 1:
        return (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <Building className="h-5 w-5 mr-2" />
                المعلومات الأساسية
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="labName">اسم المختبر (عربي)</Label>
                  <Input
                    id="labName"
                    value={formData.labName}
                    onChange={(e) => handleInputChange('labName', e.target.value)}
                    placeholder="مختبر الشفاء الطبي"
                  />
                </div>
                <div>
                  <Label htmlFor="labNameEn">اسم المختبر (إنجليزي)</Label>
                  <Input
                    id="labNameEn"
                    value={formData.labNameEn}
                    onChange={(e) => handleInputChange('labNameEn', e.target.value)}
                    placeholder="Al-Shifa Medical Laboratory"
                  />
                </div>
                <div>
                  <Label htmlFor="licenseNumber">رقم الترخيص</Label>
                  <Input
                    id="licenseNumber"
                    value={formData.licenseNumber}
                    onChange={(e) => handleInputChange('licenseNumber', e.target.value)}
                    placeholder="LAB-2024-001"
                  />
                </div>
                <div>
                  <Label htmlFor="establishmentDate">تاريخ التأسيس</Label>
                  <Input
                    id="establishmentDate"
                    type="date"
                    value={formData.establishmentDate}
                    onChange={(e) => handleInputChange('establishmentDate', e.target.value)}
                  />
                </div>
              </div>
              
              <div>
                <Label htmlFor="labType">نوع المختبر</Label>
                <Select onValueChange={(value) => handleInputChange('labType', value)}>
                  <SelectTrigger>
                    <SelectValue placeholder="اختر نوع المختبر" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="medical">مختبر طبي عام</SelectItem>
                    <SelectItem value="pathology">مختبر علم الأمراض</SelectItem>
                    <SelectItem value="microbiology">مختبر الأحياء الدقيقة</SelectItem>
                    <SelectItem value="genetics">مختبر الوراثة</SelectItem>
                    <SelectItem value="molecular">مختبر البيولوجيا الجزيئية</SelectItem>
                    <SelectItem value="specialized">مختبر متخصص</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </CardContent>
          </Card>
        );

      case 2:
        return (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <MapPin className="h-5 w-5 mr-2" />
                معلومات الاتصال والموقع
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="phone">رقم الهاتف</Label>
                  <Input
                    id="phone"
                    value={formData.phone}
                    onChange={(e) => handleInputChange('phone', e.target.value)}
                    placeholder="+966 11 123 4567"
                  />
                </div>
                <div>
                  <Label htmlFor="mobile">رقم الجوال</Label>
                  <Input
                    id="mobile"
                    value={formData.mobile}
                    onChange={(e) => handleInputChange('mobile', e.target.value)}
                    placeholder="+966 50 123 4567"
                  />
                </div>
                <div>
                  <Label htmlFor="email">البريد الإلكتروني</Label>
                  <Input
                    id="email"
                    type="email"
                    value={formData.email}
                    onChange={(e) => handleInputChange('email', e.target.value)}
                    placeholder="info@lab.com"
                  />
                </div>
                <div>
                  <Label htmlFor="website">الموقع الإلكتروني</Label>
                  <Input
                    id="website"
                    value={formData.website}
                    onChange={(e) => handleInputChange('website', e.target.value)}
                    placeholder="www.lab.com"
                  />
                </div>
              </div>
              
              <div>
                <Label htmlFor="address">العنوان التفصيلي</Label>
                <Textarea
                  id="address"
                  value={formData.address}
                  onChange={(e) => handleInputChange('address', e.target.value)}
                  placeholder="شارع الملك فهد، حي العليا، المبنى رقم 123"
                />
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                  <Label htmlFor="city">المدينة</Label>
                  <Input
                    id="city"
                    value={formData.city}
                    onChange={(e) => handleInputChange('city', e.target.value)}
                    placeholder="الديوانية"
                  />
                </div>
                <div>
                  <Label htmlFor="region">المنطقة</Label>
                  <Input
                    id="region"
                    value={formData.region}
                    onChange={(e) => handleInputChange('region', e.target.value)}
                    placeholder="محافظة الديوانية"
                  />
                </div>
                <div>
                  <Label htmlFor="postalCode">الرمز البريدي</Label>
                  <Input
                    id="postalCode"
                    value={formData.postalCode}
                    onChange={(e) => handleInputChange('postalCode', e.target.value)}
                    placeholder="31001"
                  />
                </div>
              </div>
            </CardContent>
          </Card>
        );

      case 3:
        return (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <FileText className="h-5 w-5 mr-2" />
                الخدمات والتخصصات
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              <div>
                <Label>الخدمات المقدمة</Label>
                <ServiceInput 
                  field="services" 
                  placeholder="أدخل خدمة جديدة (مثل: تحليل الدم الشامل)" 
                />
              </div>
              
              <div>
                <Label>التخصصات</Label>
                <ServiceInput 
                  field="specializations" 
                  placeholder="أدخل تخصص جديد (مثل: علم الأمراض)" 
                />
              </div>
              
              <div>
                <Label>ساعات العمل</Label>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <Card>
                    <CardHeader className="pb-2">
                      <CardTitle className="text-sm">أيام الأسبوع</CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-2">
                      <div className="flex gap-2">
                        <div className="flex-1">
                          <Label className="text-xs">من</Label>
                          <Input
                            type="time"
                            value={formData.workingHours.weekdays.from}
                            onChange={(e) => handleInputChange('workingHours', {
                              ...formData.workingHours,
                              weekdays: { ...formData.workingHours.weekdays, from: e.target.value }
                            })}
                          />
                        </div>
                        <div className="flex-1">
                          <Label className="text-xs">إلى</Label>
                          <Input
                            type="time"
                            value={formData.workingHours.weekdays.to}
                            onChange={(e) => handleInputChange('workingHours', {
                              ...formData.workingHours,
                              weekdays: { ...formData.workingHours.weekdays, to: e.target.value }
                            })}
                          />
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                  
                  <Card>
                    <CardHeader className="pb-2">
                      <CardTitle className="text-sm">عطل نهاية الأسبوع</CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-2">
                      <div className="flex gap-2">
                        <div className="flex-1">
                          <Label className="text-xs">من</Label>
                          <Input
                            type="time"
                            value={formData.workingHours.weekends.from}
                            onChange={(e) => handleInputChange('workingHours', {
                              ...formData.workingHours,
                              weekends: { ...formData.workingHours.weekends, from: e.target.value }
                            })}
                          />
                        </div>
                        <div className="flex-1">
                          <Label className="text-xs">إلى</Label>
                          <Input
                            type="time"
                            value={formData.workingHours.weekends.to}
                            onChange={(e) => handleInputChange('workingHours', {
                              ...formData.workingHours,
                              weekends: { ...formData.workingHours.weekends, to: e.target.value }
                            })}
                          />
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                </div>
              </div>
            </CardContent>
          </Card>
        );

      case 4:
        return (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <Users className="h-5 w-5 mr-2" />
                معلومات الطاقم
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="totalStaff">إجمالي عدد الموظفين</Label>
                  <Input
                    id="totalStaff"
                    type="number"
                    value={formData.totalStaff}
                    onChange={(e) => handleInputChange('totalStaff', e.target.value)}
                    placeholder="50"
                  />
                </div>
                <div>
                  <Label htmlFor="medicalStaff">الطاقم الطبي</Label>
                  <Input
                    id="medicalStaff"
                    type="number"
                    value={formData.medicalStaff}
                    onChange={(e) => handleInputChange('medicalStaff', e.target.value)}
                    placeholder="15"
                  />
                </div>
                <div>
                  <Label htmlFor="technicalStaff">الطاقم التقني</Label>
                  <Input
                    id="technicalStaff"
                    type="number"
                    value={formData.technicalStaff}
                    onChange={(e) => handleInputChange('technicalStaff', e.target.value)}
                    placeholder="25"
                  />
                </div>
                <div>
                  <Label htmlFor="adminStaff">الطاقم الإداري</Label>
                  <Input
                    id="adminStaff"
                    type="number"
                    value={formData.adminStaff}
                    onChange={(e) => handleInputChange('adminStaff', e.target.value)}
                    placeholder="10"
                  />
                </div>
              </div>
            </CardContent>
          </Card>
        );

      case 5:
        return (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <Award className="h-5 w-5 mr-2" />
                الشهادات والاعتمادات
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              <div>
                <Label>الشهادات</Label>
                <ServiceInput 
                  field="certifications" 
                  placeholder="أدخل شهادة جديدة (مثل: ISO 15189)" 
                />
              </div>
              
              <div>
                <Label>الاعتمادات</Label>
                <ServiceInput 
                  field="accreditations" 
                  placeholder="أدخل اعتماد جديد (مثل: اعتماد وزارة الصحة)" 
                />
              </div>
              
              <div>
                <Label>المعدات والأجهزة</Label>
                <ServiceInput 
                  field="equipment" 
                  placeholder="أدخل جهاز جديد (مثل: جهاز تحليل الدم الآلي)" 
                />
              </div>
            </CardContent>
          </Card>
        );

      case 6:
        return (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <Shield className="h-5 w-5 mr-2" />
                الشروط والأحكام
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="space-y-4">
                <div className="flex items-start space-x-2 space-x-reverse">
                  <Checkbox
                    id="terms"
                    checked={formData.agreedToTerms}
                    onCheckedChange={(checked) => handleInputChange('agreedToTerms', checked)}
                  />
                  <Label htmlFor="terms" className="text-sm leading-relaxed">
                    أوافق على <span className="text-blue-600 underline cursor-pointer">الشروط والأحكام</span> الخاصة بتسجيل المختبرات في منصة صحتي شفاء
                  </Label>
                </div>
                
                <div className="flex items-start space-x-2 space-x-reverse">
                  <Checkbox
                    id="privacy"
                    checked={formData.agreedToPrivacy}
                    onCheckedChange={(checked) => handleInputChange('agreedToPrivacy', checked)}
                  />
                  <Label htmlFor="privacy" className="text-sm leading-relaxed">
                    أوافق على <span className="text-blue-600 underline cursor-pointer">سياسة الخصوصية</span> وأفهم كيفية معالجة بياناتي
                  </Label>
                </div>
                
                <div className="flex items-start space-x-2 space-x-reverse">
                  <Checkbox
                    id="updates"
                    checked={formData.receiveUpdates}
                    onCheckedChange={(checked) => handleInputChange('receiveUpdates', checked)}
                  />
                  <Label htmlFor="updates" className="text-sm leading-relaxed">
                    أرغب في تلقي التحديثات والإشعارات حول الخدمات الجديدة (اختياري)
                  </Label>
                </div>
              </div>
              
              <div className="bg-blue-50 p-4 rounded-lg">
                <h4 className="font-semibold mb-2">ملاحظات هامة:</h4>
                <ul className="text-sm space-y-1 text-gray-700">
                  <li>• سيتم مراجعة طلبكم خلال 3-5 أيام عمل</li>
                  <li>• قد نطلب مستندات إضافية للتحقق من البيانات</li>
                  <li>• سيتم إرسال رسالة تأكيد عبر البريد الإلكتروني</li>
                  <li>• يمكنكم متابعة حالة الطلب من خلال لوحة التحكم</li>
                </ul>
              </div>
            </CardContent>
          </Card>
        );

      default:
        return null;
    }
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-4xl max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="text-xl">تسجيل مختبر جديد</DialogTitle>
          <DialogDescription>
            يرجى تعبئة جميع المعلومات المطلوبة لتسجيل مختبركم في منصة صحتي شفاء
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-6">
          {/* Progress Bar */}
          <div className="space-y-2">
            <div className="flex justify-between text-sm">
              <span>الخطوة {currentStep} من {totalSteps}</span>
              <span>{Math.round(progress)}% مكتمل</span>
            </div>
            <Progress value={progress} className="h-2" />
          </div>

          {/* Step Content */}
          {renderStepContent()}

          {/* Navigation Buttons */}
          <div className="flex justify-between pt-6">
            <Button
              variant="outline"
              onClick={prevStep}
              disabled={currentStep === 1}
            >
              السابق
            </Button>
            
            {currentStep === totalSteps ? (
              <Button onClick={handleSubmit} className="bg-green-600 hover:bg-green-700">
                <CheckCircle className="h-4 w-4 mr-2" />
                إرسال الطلب
              </Button>
            ) : (
              <Button onClick={nextStep}>
                التالي
              </Button>
            )}
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
};

export default LabRegistrationDialog;
