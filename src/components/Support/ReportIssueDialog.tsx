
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
import { Checkbox } from '@/components/ui/checkbox';
import { 
  AlertTriangle, 
  Bug, 
  Smartphone, 
  Monitor, 
  Upload,
  Send,
  CheckCircle
} from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

interface Props {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

const ReportIssueDialog: React.FC<Props> = ({ open, onOpenChange }) => {
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    category: '',
    severity: 'medium',
    browser: '',
    device: '',
    steps: '',
    email: '',
    allowContact: false
  });
  const [attachments, setAttachments] = useState<File[]>([]);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const { toast } = useToast();

  const categories = [
    { value: 'bug', label: 'خطأ في النظام', icon: <Bug className="h-4 w-4" />, color: 'bg-red-100 text-red-800' },
    { value: 'ui', label: 'مشكلة في الواجهة', icon: <Monitor className="h-4 w-4" />, color: 'bg-blue-100 text-blue-800' },
    { value: 'performance', label: 'بطء في الأداء', icon: <AlertTriangle className="h-4 w-4" />, color: 'bg-yellow-100 text-yellow-800' },
    { value: 'mobile', label: 'مشكلة في الجوال', icon: <Smartphone className="h-4 w-4" />, color: 'bg-purple-100 text-purple-800' },
    { value: 'other', label: 'أخرى', icon: <AlertTriangle className="h-4 w-4" />, color: 'bg-gray-100 text-gray-800' }
  ];

  const severityLevels = [
    { value: 'low', label: 'منخفض', color: 'bg-green-100 text-green-800', description: 'لا يؤثر على الاستخدام' },
    { value: 'medium', label: 'متوسط', color: 'bg-yellow-100 text-yellow-800', description: 'يسبب إزعاجاً بسيطاً' },
    { value: 'high', label: 'عالي', color: 'bg-orange-100 text-orange-800', description: 'يعيق الاستخدام' },
    { value: 'critical', label: 'حرج', color: 'bg-red-100 text-red-800', description: 'يمنع الاستخدام تماماً' }
  ];

  const handleInputChange = (field: string, value: string | boolean) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(event.target.files || []);
    setAttachments(prev => [...prev, ...files].slice(0, 5)); // Max 5 files
  };

  const removeAttachment = (index: number) => {
    setAttachments(prev => prev.filter((_, i) => i !== index));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);

    // Simulate API call
    setTimeout(() => {
      toast({
        title: "تم إرسال البلاغ بنجاح",
        description: "شكراً لك، سيتم التحقق من المشكلة والرد عليك قريباً",
      });
      setIsSubmitting(false);
      onOpenChange(false);
      // Reset form
      setFormData({
        title: '',
        description: '',
        category: '',
        severity: 'medium',
        browser: '',
        device: '',
        steps: '',
        email: '',
        allowContact: false
      });
      setAttachments([]);
    }, 2000);
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-4xl max-h-[85vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="text-xl font-bold text-red-600">
            إبلاغ عن مشكلة
          </DialogTitle>
          <DialogDescription>
            ساعدنا في تحسين المنصة من خلال الإبلاغ عن أي مشاكل تواجهها
          </DialogDescription>
        </DialogHeader>

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Issue Title */}
          <div>
            <Label htmlFor="title">عنوان المشكلة *</Label>
            <Input
              id="title"
              value={formData.title}
              onChange={(e) => handleInputChange('title', e.target.value)}
              placeholder="اكتب عنواناً مختصراً للمشكلة"
              required
            />
          </div>

          {/* Category Selection */}
          <div>
            <Label>نوع المشكلة *</Label>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-2 mt-2">
              {categories.map((category) => (
                <Card
                  key={category.value}
                  className={`cursor-pointer transition-all ${
                    formData.category === category.value 
                      ? 'ring-2 ring-medical-blue bg-blue-50' 
                      : 'hover:bg-gray-50'
                  }`}
                  onClick={() => handleInputChange('category', category.value)}
                >
                  <CardContent className="p-3">
                    <div className="flex items-center space-x-2 space-x-reverse">
                      <div className={`p-1 rounded ${category.color}`}>
                        {category.icon}
                      </div>
                      <span className="text-sm font-medium">{category.label}</span>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>

          {/* Severity Level */}
          <div>
            <Label>مستوى الخطورة</Label>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-2 mt-2">
              {severityLevels.map((level) => (
                <div
                  key={level.value}
                  className={`cursor-pointer p-3 border rounded-lg transition-all ${
                    formData.severity === level.value 
                      ? 'ring-2 ring-medical-blue bg-blue-50' 
                      : 'hover:bg-gray-50'
                  }`}
                  onClick={() => handleInputChange('severity', level.value)}
                >
                  <Badge className={`mb-1 ${level.color}`}>
                    {level.label}
                  </Badge>
                  <p className="text-xs text-gray-600">{level.description}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Description */}
          <div>
            <Label htmlFor="description">وصف المشكلة *</Label>
            <Textarea
              id="description"
              value={formData.description}
              onChange={(e) => handleInputChange('description', e.target.value)}
              placeholder="اشرح المشكلة بالتفصيل..."
              rows={4}
              required
            />
          </div>

          {/* Steps to Reproduce */}
          <div>
            <Label htmlFor="steps">خطوات إعادة إنتاج المشكلة</Label>
            <Textarea
              id="steps"
              value={formData.steps}
              onChange={(e) => handleInputChange('steps', e.target.value)}
              placeholder="1. اذهب إلى...&#10;2. اضغط على...&#10;3. لاحظ..."
              rows={3}
            />
          </div>

          {/* System Information */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <Label htmlFor="browser">المتصفح المستخدم</Label>
              <Input
                id="browser"
                value={formData.browser}
                onChange={(e) => handleInputChange('browser', e.target.value)}
                placeholder="مثل: Chrome 120, Safari 17"
              />
            </div>
            <div>
              <Label htmlFor="device">نوع الجهاز</Label>
              <Input
                id="device"
                value={formData.device}
                onChange={(e) => handleInputChange('device', e.target.value)}
                placeholder="مثل: iPhone 15, Windows 11"
              />
            </div>
          </div>

          {/* File Attachments */}
          <div>
            <Label>إرفاق ملفات (اختياري)</Label>
            <div className="mt-2">
              <input
                type="file"
                multiple
                accept="image/*,.pdf,.doc,.docx"
                onChange={handleFileUpload}
                className="hidden"
                id="file-upload"
              />
              <label
                htmlFor="file-upload"
                className="cursor-pointer inline-flex items-center px-4 py-2 border border-gray-300 rounded-md bg-white hover:bg-gray-50"
              >
                <Upload className="h-4 w-4 mr-2" />
                اختر ملفات
              </label>
              <p className="text-xs text-gray-500 mt-1">
                يمكنك إرفاق صور أو مستندات (حد أقصى 5 ملفات)
              </p>
              
              {attachments.length > 0 && (
                <div className="mt-2 space-y-1">
                  {attachments.map((file, index) => (
                    <div key={index} className="flex items-center justify-between bg-gray-50 p-2 rounded">
                      <span className="text-sm">{file.name}</span>
                      <Button
                        type="button"
                        variant="ghost"
                        size="sm"
                        onClick={() => removeAttachment(index)}
                      >
                        ×
                      </Button>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Contact Information */}
          <div>
            <Label htmlFor="email">البريد الإلكتروني للمتابعة</Label>
            <Input
              id="email"
              type="email"
              value={formData.email}
              onChange={(e) => handleInputChange('email', e.target.value)}
              placeholder="your.email@example.com"
            />
            <div className="flex items-center space-x-2 space-x-reverse mt-2">
              <Checkbox
                id="allowContact"
                checked={formData.allowContact}
                onCheckedChange={(checked) => handleInputChange('allowContact', checked)}
              />
              <Label htmlFor="allowContact" className="text-sm">
                أوافق على التواصل معي للحصول على معلومات إضافية
              </Label>
            </div>
          </div>

          {/* Submit Button */}
          <div className="flex justify-end space-x-2 space-x-reverse pt-4">
            <Button
              type="button"
              variant="outline"
              onClick={() => onOpenChange(false)}
            >
              إلغاء
            </Button>
            <Button 
              type="submit" 
              disabled={isSubmitting || !formData.title || !formData.description || !formData.category}
              className="bg-red-600 hover:bg-red-700"
            >
              {isSubmitting ? (
                'جاري الإرسال...'
              ) : (
                <>
                  <Send className="h-4 w-4 mr-2" />
                  إرسال البلاغ
                </>
              )}
            </Button>
          </div>
        </form>

        {/* Help Section */}
        <Card className="mt-6 bg-blue-50">
          <CardContent className="p-4">
            <div className="flex items-start space-x-2 space-x-reverse">
              <CheckCircle className="h-5 w-5 text-blue-600 mt-0.5" />
              <div>
                <h4 className="font-semibold text-blue-900 mb-1">نصائح لتقديم بلاغ فعال:</h4>
                <ul className="text-sm text-blue-800 space-y-1">
                  <li>• كن مفصلاً في وصف المشكلة</li>
                  <li>• اذكر الخطوات التي أدت للمشكلة</li>
                  <li>• أرفق صوراً إذا كان ذلك مفيداً</li>
                  <li>• اذكر معلومات الجهاز والمتصفح</li>
                </ul>
              </div>
            </div>
          </CardContent>
        </Card>
      </DialogContent>
    </Dialog>
  );
};

export default ReportIssueDialog;
