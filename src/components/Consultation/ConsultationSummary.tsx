import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Label } from '@/components/ui/label';
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group';
import { 
  Stethoscope, 
  Calendar, 
  Clock, 
  FileText,
  Printer,
  Download,
  Star
} from 'lucide-react';

interface ConsultationSummaryProps {
  doctor: {
    name: string;
    specialty: string;
  };
  consultation: {
    date: string;
    duration: string;
    type: string;
  };
  onPrint: () => void;
  onDownload: () => void;
  onSubmitFeedback: (feedback: any) => void;
}

const ConsultationSummary: React.FC<ConsultationSummaryProps> = ({ 
  doctor, 
  consultation,
  onPrint,
  onDownload,
  onSubmitFeedback
}) => {
  const [diagnosis, setDiagnosis] = useState('');
  const [prescription, setPrescription] = useState('');
  const [recommendations, setRecommendations] = useState('');
  const [rating, setRating] = useState<number | null>(null);
  const [feedback, setFeedback] = useState('');

  const handleSubmitFeedback = () => {
    onSubmitFeedback({
      rating,
      feedback,
      diagnosis,
      prescription,
      recommendations
    });
  };

  const getTypeLabel = (type: string) => {
    switch (type) {
      case 'chat':
        return 'محادثة نصية';
      case 'video':
        return 'مكالمة فيديو';
      case 'in_person':
        return 'زيارة شخصية';
      default:
        return 'استشارة';
    }
  };

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>ملخص الاستشارة</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            <div className="flex items-center p-3 bg-blue-50 rounded-lg">
              <Stethoscope className="h-5 w-5 text-blue-600 ml-2" />
              <div>
                <p className="text-sm text-gray-600">الطبيب</p>
                <p className="font-medium">{doctor.name}</p>
                <p className="text-sm text-gray-600">{doctor.specialty}</p>
              </div>
            </div>
            
            <div className="flex items-center p-3 bg-green-50 rounded-lg">
              <Calendar className="h-5 w-5 text-green-600 ml-2" />
              <div>
                <p className="text-sm text-gray-600">التاريخ</p>
                <p className="font-medium">{consultation.date}</p>
                <p className="text-sm text-gray-600">{getTypeLabel(consultation.type)}</p>
              </div>
            </div>
            
            <div className="flex items-center p-3 bg-purple-50 rounded-lg">
              <Clock className="h-5 w-5 text-purple-600 ml-2" />
              <div>
                <p className="text-sm text-gray-600">المدة</p>
                <p className="font-medium">{consultation.duration}</p>
                <p className="text-sm text-gray-600">إلى الآن</p>
              </div>
            </div>
          </div>
          
          <div className="flex space-x-2 space-x-reverse">
            <Button variant="outline" onClick={onPrint}>
              <Printer className="h-4 w-4 ml-2" />
              طباعة
            </Button>
            <Button variant="outline" onClick={onDownload}>
              <Download className="h-4 w-4 ml-2" />
              تحميل PDF
            </Button>
          </div>
        </CardContent>
      </Card>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>التشخيص والعلاج</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="diagnosis">التشخيص</Label>
              <Textarea
                id="diagnosis"
                value={diagnosis}
                onChange={(e) => setDiagnosis(e.target.value)}
                className="min-h-24"
                placeholder="أدخل التشخيص الطبي..."
              />
            </div>
            
            <div>
              <Label htmlFor="prescription">الروشتة الطبية</Label>
              <Textarea
                id="prescription"
                value={prescription}
                onChange={(e) => setPrescription(e.target.value)}
                className="min-h-24"
                placeholder="أدخل الأدوية الموصوفة..."
              />
            </div>
            
            <div>
              <Label htmlFor="recommendations">التوصيات</Label>
              <Textarea
                id="recommendations"
                value={recommendations}
                onChange={(e) => setRecommendations(e.target.value)}
                className="min-h-24"
                placeholder="أدخل التوصيات الطبية..."
              />
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader>
            <CardTitle>تقييم الاستشارة</CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            <div>
              <Label className="mb-3 block">تقييمك للاستشارة</Label>
              <RadioGroup 
                value={rating?.toString() || ''} 
                onValueChange={(value) => setRating(parseInt(value))}
                className="flex space-x-1 space-x-reverse"
              >
                {[1, 2, 3, 4, 5].map((star) => (
                  <div key={star} className="flex flex-col items-center">
                    <RadioGroupItem 
                      value={star.toString()} 
                      id={`star-${star}`} 
                      className="sr-only" 
                    />
                    <Label 
                      htmlFor={`star-${star}`} 
                      className="cursor-pointer"
                    >
                      <Star 
                        className={`h-8 w-8 ${star <= (rating || 0) ? 'text-yellow-400 fill-current' : 'text-gray-300'}`} 
                      />
                    </Label>
                  </div>
                ))}
              </RadioGroup>
            </div>
            
            <div>
              <Label htmlFor="feedback">ملاحظاتك</Label>
              <Textarea
                id="feedback"
                value={feedback}
                onChange={(e) => setFeedback(e.target.value)}
                placeholder="شاركنا تجربتك في هذه الاستشارة..."
                className="min-h-32"
              />
            </div>
            
            <Button 
              onClick={handleSubmitFeedback}
              className="w-full"
              disabled={rating === null}
            >
              إرسال التقييم
            </Button>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default ConsultationSummary;