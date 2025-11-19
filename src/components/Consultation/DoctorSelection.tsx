import React from 'react';
import { Card, CardContent, CardHeader } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';
import { 
  Star,
  MapPin,
  Stethoscope,
  User
} from 'lucide-react';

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

interface DoctorSelectionProps {
  doctors: Doctor[];
  onSelectDoctor: (doctor: Doctor) => void;
}

const DoctorSelection: React.FC<DoctorSelectionProps> = ({ doctors, onSelectDoctor }) => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {doctors.map((doctor) => (
        <Card key={doctor.id} className="hover:shadow-lg transition-shadow">
          <CardHeader>
            <div className="flex items-center space-x-4 space-x-reverse">
              <Avatar className="h-16 w-16">
                <AvatarImage src={doctor.image} alt={doctor.name} />
                <AvatarFallback>
                  <User className="h-8 w-8" />
                </AvatarFallback>
              </Avatar>
              <div className="flex-1">
                <h3 className="text-lg font-semibold">{doctor.name}</h3>
                <p className="text-gray-600">{doctor.specialty}</p>
                <div className="flex items-center mt-1">
                  <Star className="h-4 w-4 text-yellow-400 fill-current" />
                  <span className="text-sm text-gray-600 mr-1">{doctor.rating}</span>
                </div>
              </div>
            </div>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              <div className="flex items-center text-sm text-gray-600">
                <Stethoscope className="h-4 w-4 mr-2" />
                خبرة {doctor.experience}
              </div>
              <div className="flex items-center text-sm text-gray-600">
                <MapPin className="h-4 w-4 mr-2" />
                {doctor.location}
              </div>
              <div className="flex flex-wrap gap-1">
                {doctor.languages.map((lang, index) => (
                  <Badge key={index} variant="secondary" className="text-xs">
                    {lang}
                  </Badge>
                ))}
              </div>
              <div className="flex items-center justify-between pt-3">
                <div>
                  <span className="text-lg font-bold text-medical-blue">
                    {doctor.price} ريال
                  </span>
                  <p className="text-xs text-gray-500">للاستشارة الواحدة</p>
                </div>
                <div className="flex items-center space-x-2 space-x-reverse">
                  <Badge 
                    variant={doctor.available ? "default" : "secondary"}
                    className={doctor.available ? "bg-green-500" : ""}
                  >
                    {doctor.available ? "متاح" : "مشغول"}
                  </Badge>
                </div>
              </div>
              <div className="flex space-x-2 space-x-reverse pt-2">
                <Button 
                  size="sm" 
                  className="flex-1"
                  disabled={!doctor.available}
                  onClick={() => onSelectDoctor(doctor)}
                >
                  استشارة الآن
                </Button>
                <Button size="sm" variant="outline" className="flex-1">
                  حجز موعد
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
};

export default DoctorSelection;