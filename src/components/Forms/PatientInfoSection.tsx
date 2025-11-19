
import React from 'react';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';

interface Props {
  formData: any;
  handleChange: (e: React.ChangeEvent<HTMLInputElement>) => void;
  handleSelectChange: (name: string, value: string) => void;
}

const PatientInfoSection: React.FC<Props> = ({ formData, handleChange, handleSelectChange }) => (
  <div className="bg-blue-50 border border-blue-100 rounded-md p-4 mb-6">
    <div className="flex items-center text-medical-blue mb-2 font-bold">
      <svg className="mr-2 h-5 w-5" fill="none" viewBox="0 0 24 24"><path stroke="currentColor" strokeWidth="2" d="M3 12h18M12 3v18" /></svg>
      <h3>معلومات المريض والعينة</h3>
    </div>
    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
      <div className="space-y-2">
        <Label htmlFor="patientName">اسم المريض</Label>
        <Input 
          id="patientName"
          name="patientName"
          placeholder="الاسم الكامل"
          required
          value={formData.patientName}
          onChange={handleChange}
        />
      </div>
      
      <div className="space-y-2">
        <Label htmlFor="patientID">رقم هوية المريض</Label>
        <Input 
          id="patientID"
          name="patientID"
          placeholder="رقم الهوية أو الملف الطبي"
          required
          value={formData.patientID}
          onChange={handleChange}
        />
      </div>
      
      <div className="space-y-2">
        <Label htmlFor="patientAge">العمر</Label>
        <Input 
          id="patientAge"
          name="patientAge"
          type="number"
          placeholder="العمر بالسنوات"
          required
          value={formData.patientAge}
          onChange={handleChange}
        />
      </div>

      <div className="space-y-2">
        <Label htmlFor="gender">الجنس</Label>
        <Select
          value={formData.gender}
          onValueChange={(value) => handleSelectChange('gender', value)}
        >
          <SelectTrigger>
            <SelectValue placeholder="اختر الجنس" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="male">ذكر</SelectItem>
            <SelectItem value="female">أنثى</SelectItem>
          </SelectContent>
        </Select>
      </div>
    </div>
  </div>
);

export default PatientInfoSection;
