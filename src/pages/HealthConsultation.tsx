import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Button } from '@/components/ui/button';
import { X } from 'lucide-react';
import ConsultationChat from '@/components/Consultation/ConsultationChat';
import ConsultationHistory from '@/components/Consultation/ConsultationHistory';
import DoctorSelection from '@/components/Consultation/DoctorSelection';
import ConsultationRequestForm from '@/components/Consultation/ConsultationRequestForm';

interface Doctor {
  id: number;
  name: string;
  specialty: string;
  rating: number;
  experience: string;
  price: number;
  image: string;
  available: boolean;
  languages: string[];
  location: string;
}

interface Consultation {
  id: number;
  doctor: string;
  doctorSpecialty: string;
  date: string;
  type: 'chat' | 'video' | 'in_person';
  status: 'completed' | 'scheduled' | 'cancelled';
  topic: string;
  duration: string;
}

const HealthConsultation = () => {
  const [selectedDoctor, setSelectedDoctor] = useState<Doctor | null>(null);
  const [isInConsultation, setIsInConsultation] = useState(false);

  const doctors: Doctor[] = [
    {
      id: 1,
      name: 'د. سارة أحمد',
      specialty: 'طب باطني',
      rating: 4.9,
      experience: '15 سنة',
      price: 150,
      image: '/placeholder.svg',
      available: true,
      languages: ['العربية', 'الإنجليزية'],
      location: 'الديوانية'
    },
    {
      id: 2,
      name: 'د. محمد علي',
      specialty: 'أمراض القلب',
      rating: 4.8,
      experience: '12 سنة',
      price: 200,
      image: '/placeholder.svg',
      available: false,
      languages: ['العربية'],
      location: 'الديوانية'
    },
    {
      id: 3,
      name: 'د. فاطمة حسن',
      specialty: 'الغدد الصماء',
      rating: 4.7,
      experience: '10 سنوات',
      price: 175,
      image: '/placeholder.svg',
      available: true,
      languages: ['العربية', 'الفرنسية'],
      location: 'الديوانية'
    }
  ];

  const consultationHistory: Consultation[] = [
    {
      id: 1,
      doctor: 'د. سارة أحمد',
      doctorSpecialty: 'طب باطني',
      date: '2025-06-25',
      type: 'video',
      status: 'completed',
      topic: 'مراجعة نتائج التحاليل',
      duration: '30 دقيقة'
    },
    {
      id: 2,
      doctor: 'د. محمد علي',
      doctorSpecialty: 'أمراض القلب',
      date: '2025-06-20',
      type: 'chat',
      status: 'completed',
      topic: 'استشارة حول ضغط الدم',
      duration: '25 دقيقة'
    },
    {
      id: 3,
      doctor: 'د. فاطمة حسن',
      doctorSpecialty: 'الغدد الصماء',
      date: '2025-06-15',
      type: 'chat',
      status: 'completed',
      topic: 'متابعة السكر',
      duration: '20 دقيقة'
    }
  ];

  const handleStartConsultation = (doctor: Doctor) => {
    setSelectedDoctor(doctor);
    setIsInConsultation(true);
  };

  const handleEndConsultation = () => {
    setIsInConsultation(false);
    setSelectedDoctor(null);
  };

  const handleConsultationRequest = (data: any) => {
    console.log('Consultation request submitted:', data);
    // In a real application, this would send the request to the backend
    alert('تم إرسال طلب الاستشارة بنجاح! سيتم التواصل معك قريباً.');
  };

  if (isInConsultation && selectedDoctor) {
    return (
      <div className="container mx-auto px-4 py-8 h-screen">
        <div className="max-w-4xl mx-auto h-full flex flex-col">
          <div className="flex items-center justify-between mb-4">
            <h1 className="text-2xl font-bold">استشارة طبية مع {selectedDoctor.name}</h1>
            <Button variant="ghost" size="icon" onClick={handleEndConsultation}>
              <X className="h-5 w-5" />
            </Button>
          </div>
          <Card className="flex-1 flex flex-col">
            <ConsultationChat 
              doctor={selectedDoctor} 
              onEndConsultation={handleEndConsultation} 
            />
          </Card>
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">الاستشارات الطبية</h1>
          <p className="text-gray-600">تواصل مع أطباء مختصين للحصول على استشارة طبية</p>
        </div>

        <Tabs defaultValue="doctors" className="space-y-6">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="doctors">الأطباء المتاحون</TabsTrigger>
            <TabsTrigger value="request">طلب استشارة</TabsTrigger>
            <TabsTrigger value="history">سجل الاستشارات</TabsTrigger>
          </TabsList>

          <TabsContent value="doctors">
            <DoctorSelection 
              doctors={doctors} 
              onSelectDoctor={handleStartConsultation} 
            />
          </TabsContent>

          <TabsContent value="request">
            <ConsultationRequestForm onSubmit={handleConsultationRequest} />
          </TabsContent>

          <TabsContent value="history">
            <ConsultationHistory consultations={consultationHistory} />
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

export default HealthConsultation;