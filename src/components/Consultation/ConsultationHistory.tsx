import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { 
  Stethoscope, 
  Calendar, 
  MessageCircle, 
  Video, 
  User,
  FileText
} from 'lucide-react';

interface Consultation {
  id: number;
  doctor: string;
  doctorSpecialty: string;
  date: string;
  type: 'chat' | 'video' | 'in_person';
  status: 'completed' | 'scheduled' | 'cancelled';
  topic: string;
  duration: string;
  rating?: number;
}

interface ConsultationHistoryProps {
  consultations: Consultation[];
}

const ConsultationHistory: React.FC<ConsultationHistoryProps> = ({ consultations }) => {
  const getTypeIcon = (type: string) => {
    switch (type) {
      case 'chat':
        return <MessageCircle className="h-4 w-4" />;
      case 'video':
        return <Video className="h-4 w-4" />;
      case 'in_person':
        return <User className="h-4 w-4" />;
      default:
        return <MessageCircle className="h-4 w-4" />;
    }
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

  const getStatusVariant = (status: string) => {
    switch (status) {
      case 'completed':
        return 'outline';
      case 'scheduled':
        return 'default';
      case 'cancelled':
        return 'destructive';
      default:
        return 'default';
    }
  };

  const getStatusLabel = (status: string) => {
    switch (status) {
      case 'completed':
        return 'مكتملة';
      case 'scheduled':
        return 'مجدولة';
      case 'cancelled':
        return 'ملغاة';
      default:
        return 'قيد الانتظار';
    }
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>سجل الاستشارات السابقة</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {consultations.map((consultation) => (
            <div key={consultation.id} className="border rounded-lg p-4 hover:bg-gray-50 transition-colors">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-4 space-x-reverse">
                  <div className="p-2 bg-blue-100 rounded-full">
                    <Stethoscope className="h-5 w-5 text-blue-600" />
                  </div>
                  <div>
                    <h3 className="font-medium">{consultation.doctor}</h3>
                    <p className="text-sm text-gray-600">{consultation.doctorSpecialty}</p>
                    <p className="text-sm text-gray-600">{consultation.topic}</p>
                    <div className="flex items-center space-x-4 space-x-reverse text-sm text-gray-500 mt-1">
                      <span className="flex items-center">
                        <Calendar className="h-4 w-4 mr-1" />
                        {consultation.date}
                      </span>
                      <span className="flex items-center">
                        {getTypeIcon(consultation.type)}
                        <span className="mr-1">{getTypeLabel(consultation.type)}</span>
                      </span>
                      <span>{consultation.duration}</span>
                    </div>
                  </div>
                </div>
                <div className="flex items-center space-x-2 space-x-reverse">
                  <Badge variant={getStatusVariant(consultation.status)}>
                    {getStatusLabel(consultation.status)}
                  </Badge>
                  <Button size="sm" variant="outline">
                    عرض التفاصيل
                  </Button>
                </div>
              </div>
            </div>
          ))}
          
          {consultations.length === 0 && (
            <div className="text-center py-8">
              <FileText className="h-12 w-12 text-gray-300 mx-auto mb-4" />
              <h3 className="text-lg font-medium mb-2">لا توجد استشارات سابقة</h3>
              <p className="text-gray-500">
                ستظهر هنا سجل الاستشارات الطبية التي قمت بها
              </p>
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
};

export default ConsultationHistory;