import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Switch } from '@/components/ui/switch';
import { Slider } from '@/components/ui/slider';
import { toast } from 'sonner';
import { Upload, Link, Database, FlaskConical, AlertTriangle, PlusCircle } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { ScrollArea } from '@/components/ui/scroll-area';
import PatientInfoSection from './PatientInfoSection';
import AnalysisInfoSection from './AnalysisInfoSection';
import AIOptionsSection from './AIOptionsSection';
import FileUploadInput from './FileUploadInput';
import DeviceConnectionTab from './DeviceConnectionTab';

const TestSubmissionForm: React.FC = () => {
  const navigate = useNavigate();
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isDeviceConnected, setIsDeviceConnected] = useState(false);
  const [aiAnalysisLevel, setAiAnalysisLevel] = useState(50);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [formData, setFormData] = useState({
    patientName: '',
    patientAge: '',
    patientID: '',
    gender: '',
    testType: '',
    sampleDate: '',
    sampleType: '',
    symptoms: '',
    medicalHistory: '',
    deviceID: '',
    labTechnician: '',
    urgencyLevel: 'normal',
    useAI: true,
    previousTests: [] as string[]
  });

  const connectedDevices = [
    { id: 'HEM-5000', name: 'Hematology Analyzer XN-5000', status: 'متصل', type: 'blood' },
    { id: 'CHEM-3600', name: 'Clinical Chemistry Analyzer AU5800', status: 'متصل', type: 'chemistry' },
    { id: 'PATH-2000', name: 'Digital Pathology Scanner', status: 'غير متصل', type: 'pathology' },
    { id: 'URN-1500', name: 'Urinalysis System', status: 'متصل', type: 'urine' }
  ];

  const aiModels = [
    { id: 'med-gpt-4', name: 'MedGPT-4 (متقدم)', description: 'نموذج متقدم للتشخيص الطبي مع دقة 97.5%', recommended: true },
    { id: 'path-vision', name: 'PathologyVision', description: 'متخصص في تحليل صور الأنسجة والخلايا', recommended: false },
    { id: 'blood-analyzer', name: 'BloodAnalyzer AI', description: 'متخصص في اضطرابات الدم والكريات', recommended: false },
    { id: 'diagnostic-suite', name: 'DiagnosticSuite Pro', description: 'حزمة شاملة للتشخيص متعدد التخصصات', recommended: false }
  ];

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleSelectChange = (name: string, value: string) => {
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleDeviceConnect = (deviceId: string) => {
    setIsDeviceConnected(true);
    setFormData(prev => ({ ...prev, deviceID: deviceId }));
    toast.success('تم الاتصال بالجهاز بنجاح', {
      description: `تم الاتصال بجهاز ${deviceId} وهو جاهز للاستخدام.`
    });
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setSelectedFile(e.target.files[0]);
      toast.success('تم رفع الملف بنجاح', {
        description: `تم رفع الملف ${e.target.files[0].name}`
      });
    }
  };

  const handleAIToggle = (checked: boolean) => {
    setFormData(prev => ({ ...prev, useAI: checked }));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    
    setTimeout(() => {
      toast.success('تم إرسال التحليل بنجاح!', {
        description: 'جاري معالجة البيانات وتحليلها باستخدام الذكاء الاصطناعي المتقدم.'
      });
      setIsSubmitting(false);
      navigate('/results');
    }, 1500);
  };

  return (
    <Card className="p-6 bg-white shadow-sm">
      <Tabs defaultValue="manual" className="w-full mb-6">
        <TabsList className="grid w-full grid-cols-2">
          <TabsTrigger value="manual">إدخال يدوي للبيانات</TabsTrigger>
          <TabsTrigger value="device">اتصال بأجهزة المختبر</TabsTrigger>
        </TabsList>
        
        <TabsContent value="manual">
          <form onSubmit={handleSubmit} className="space-y-6">
            <PatientInfoSection 
              formData={formData}
              handleChange={handleChange}
              handleSelectChange={handleSelectChange}
            />
            <AnalysisInfoSection
              formData={formData}
              handleChange={handleChange}
              handleSelectChange={handleSelectChange}
            >
              <FileUploadInput
                selectedFile={selectedFile}
                handleFileChange={handleFileChange}
              />
            </AnalysisInfoSection>
            <AIOptionsSection
              formData={formData}
              aiAnalysisLevel={aiAnalysisLevel}
              setAiAnalysisLevel={setAiAnalysisLevel}
              handleAIToggle={handleAIToggle}
              aiModels={aiModels}
            />
            <div className="space-y-2">
              <div className="flex justify-between items-center">
                <Label htmlFor="symptoms">الأعراض الحالية</Label>
                <span className="text-xs text-gray-500">هذه المعلومات تساعد الذكاء الاصطناعي في دقة التحليل</span>
              </div>
              <Textarea 
                id="symptoms"
                name="symptoms"
                placeholder="صف الأعراض التي يعاني منها المريض..."
                rows={3}
                value={formData.symptoms}
                onChange={handleChange}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="medicalHistory">التاريخ المرضي</Label>
              <Textarea 
                id="medicalHistory"
                name="medicalHistory"
                placeholder="أي أمراض مزمنة أو سوابق مرضية..."
                rows={3}
                value={formData.medicalHistory}
                onChange={handleChange}
              />
            </div>
            <div className="flex justify-end">
              <Button 
                type="submit" 
                className="bg-medical-blue hover:bg-blue-600" 
                disabled={isSubmitting}
              >
                {isSubmitting ? (
                  <>
                    <svg className="animate-spin -ml-1 mr-2 h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    جاري معالجة البيانات...
                  </>
                ) : (
                  'إرسال التحليل'
                )}
              </Button>
            </div>
          </form>
        </TabsContent>
        <TabsContent value="device">
          <DeviceConnectionTab
            connectedDevices={connectedDevices}
            isDeviceConnected={isDeviceConnected}
            formData={formData}
            handleDeviceConnect={handleDeviceConnect}
            handleSubmit={handleSubmit}
            setIsDeviceConnected={setIsDeviceConnected}
            handleChange={handleChange}
            isSubmitting={isSubmitting}
          />
        </TabsContent>
      </Tabs>
    </Card>
  );
};

export default TestSubmissionForm;
