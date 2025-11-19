import React, { useState } from 'react';
import { Activity, Monitor, Upload, Download, Stethoscope, HeartPulse } from 'lucide-react';
import DeviceCard from '@/components/DeviceIntegration/DeviceCard';
import ConfirmationDialog from '@/components/DeviceIntegration/ConfirmationDialog';
import { useToast } from '@/components/ui/use-toast';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { 
  processPFTData, 
  processABGData, 
  processOximetryData, 
  processImagingData,
  processRiskAssessment
} from '@/services/respiratoryDeviceService';

const respiratoryDevices = [
  {
    id: 'pft-device',
    name: 'جهاز قياس وظائف الرئة',
    description: 'جهاز متقدم لقياس وظائف الرئة وسعة الرئة',
    icon: <Stethoscope className="h-8 w-8 text-blue-500" />,
    isConnected: false,
    dataType: 'pft'
  },
  {
    id: 'oximetry-device',
    name: 'جهاز مراقبة الأوكسجين',
    description: 'جهاز لمراقبة تشبع الأوكسجين في الدم بشكل مستمر',
    icon: <Activity className="h-8 w-8 text-red-500" />,
    isConnected: false,
    dataType: 'oximetry'
  },
  {
    id: 'abg-device',
    name: 'جهاز تحليل الغازات في الدم',
    description: 'جهاز لتحليل الغازات في الدم الشرياني',
    icon: <Monitor className="h-8 w-8 text-green-500" />,
    isConnected: false,
    dataType: 'abg'
  },
  {
    id: 'imaging-device',
    name: 'جهاز التصوير الطبي',
    description: 'جهاز لتصوير الصدر بالأشعة السينية أو المقطعية',
    icon: <HeartPulse className="h-8 w-8 text-purple-500" />,
    isConnected: false,
    dataType: 'imaging'
  },
  {
    id: 'ventilator-device',
    name: 'جهاز التنفس الصناعي',
    description: 'جهاز تنفس صناعي للمرضى الذين يحتاجون لدعم تنفسي',
    icon: <Activity className="h-8 w-8 text-yellow-500" />,
    isConnected: false,
    dataType: 'ventilator'
  }
];

const RespiratoryDeviceIntegration: React.FC = () => {
  const [devices, setDevices] = useState(respiratoryDevices);
  const [selectedDevice, setSelectedDevice] = useState<any>(null);
  const [isDialogOpen, setDialogOpen] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const { toast } = useToast();

  const handleConnectClick = (device: any) => {
    setSelectedDevice(device);
    setDialogOpen(true);
  };

  const handleConfirmConnect = async () => {
    if (selectedDevice) {
      try {
        // In a real implementation, this would connect to the actual device
        console.log(`Connecting to ${selectedDevice.name}...`);
        
        // Update device status
        setDevices(devices.map(d => 
          d.id === selectedDevice.id ? { ...d, isConnected: true } : d
        ));
        
        // Show success toast
        toast({
          title: "تم الربط بنجاح",
          description: `تم ربط جهاز ${selectedDevice.name} بنجاح مع النظام.`,
        });
      } catch (error) {
        // Show error toast
        toast({
          title: "فشل في الربط",
          description: `فشل في ربط جهاز ${selectedDevice.name}. يرجى المحاولة مرة أخرى.`,
          variant: "destructive"
        });
      }
    }
    setDialogOpen(false);
    setSelectedDevice(null);
  };

  const handleDisconnect = (deviceId: string) => {
    setDevices(devices.map(d => 
      d.id === deviceId ? { ...d, isConnected: false } : d
    ));
    
    // Show success toast
    const device = devices.find(d => d.id === deviceId);
    if (device) {
      toast({
        title: "تم قطع الربط",
        description: `تم قطع الربط مع جهاز ${device.name}.`,
      });
    }
  };

  // Sample data processing functions
  const handleProcessSamplePFT = async () => {
    setIsProcessing(true);
    try {
      const sampleData = {
        fev1: 2.5,
        fvc: 3.8,
        fev1_fvc: 0.66,
        dlco: 15.2,
        tlc: 5.1,
        age: 45,
        sex: 'male',
        height: 175
      };
      
      const result = await processPFTData(sampleData);
      
      if (result.success) {
        toast({
          title: "تحليل وظائف الرئة",
          description: "تم تحليل بيانات وظائف الرئة بنجاح. النتائج متاحة في صفحة النتائج.",
        });
      } else {
        throw new Error(result.error || "فشل في تحليل بيانات وظائف الرئة");
      }
    } catch (error) {
      toast({
        title: "خطأ في التحليل",
        description: error instanceof Error ? error.message : "فشل في تحليل بيانات وظائف الرئة",
        variant: "destructive"
      });
    } finally {
      setIsProcessing(false);
    }
  };

  const handleProcessSampleABG = async () => {
    setIsProcessing(true);
    try {
      const sampleData = {
        ph: 7.35,
        paco2: 45,
        po2: 85,
        hco3: 24,
        na: 140,
        cl: 105
      };
      
      const result = await processABGData(sampleData);
      
      if (result.success) {
        toast({
          title: "تحليل الغازات في الدم",
          description: "تم تحليل بيانات الغازات في الدم بنجاح. النتائج متاحة في صفحة النتائج.",
        });
      } else {
        throw new Error(result.error || "فشل في تحليل بيانات الغازات في الدم");
      }
    } catch (error) {
      toast({
        title: "خطأ في التحليل",
        description: error instanceof Error ? error.message : "فشل في تحليل بيانات الغازات في الدم",
        variant: "destructive"
      });
    } finally {
      setIsProcessing(false);
    }
  };

  const handleProcessSampleOximetry = async () => {
    setIsProcessing(true);
    try {
      const sampleData = {
        spo2_values: [98, 97, 99, 96, 98],
        respiratory_rate: [16, 18, 17, 19, 16],
        blood_pressure: [[120, 80], [118, 78], [122, 82], [119, 79], [121, 81]],
        timestamps: [
          new Date().toISOString(),
          new Date(Date.now() - 60000).toISOString(),
          new Date(Date.now() - 120000).toISOString(),
          new Date(Date.now() - 180000).toISOString(),
          new Date(Date.now() - 240000).toISOString()
        ]
      };
      
      const result = await processOximetryData(sampleData);
      
      if (result.success) {
        toast({
          title: "تحليل بيانات الأوكسجين",
          description: "تم تحليل بيانات الأوكسجين بنجاح. النتائج متاحة في صفحة النتائج.",
        });
      } else {
        throw new Error(result.error || "فشل في تحليل بيانات الأوكسجين");
      }
    } catch (error) {
      toast({
        title: "خطأ في التحليل",
        description: error instanceof Error ? error.message : "فشل في تحليل بيانات الأوكسجين",
        variant: "destructive"
      });
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="flex-1 space-y-4 p-8 pt-6">
      <div className="flex items-center justify-between space-y-2">
        <h2 className="text-3xl font-bold tracking-tight">أجهزة الجهاز التنفسي</h2>
      </div>
      <p className="text-muted-foreground">
        قم بربط أجهزة الجهاز التنفسي الخاصة بك لمزامنة بيانات المرضى تلقائيًا مع منصتنا.
      </p>
      
      {/* Connected Devices Section */}
      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        {devices.map((device) => (
          <DeviceCard
            key={device.id}
            name={device.name}
            description={device.description}
            icon={device.icon}
            isConnected={device.isConnected}
            onConnect={() => handleConnectClick(device)}
          />
        ))}
      </div>
      
      {/* Sample Data Processing Section */}
      <Card className="mt-8">
        <CardHeader>
          <CardTitle className="flex items-center">
            <Upload className="ml-2 h-5 w-5" />
            معالجة بيانات تجريبية
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-muted-foreground mb-4">
            يمكنك تجربة معالجة بيانات الجهاز التنفسي باستخدام العينات التالية:
          </p>
          <div className="flex flex-wrap gap-4">
            <Button 
              onClick={handleProcessSamplePFT} 
              disabled={isProcessing}
              className="flex items-center"
            >
              <Stethoscope className="ml-2 h-4 w-4" />
              تحليل وظائف الرئة
            </Button>
            <Button 
              onClick={handleProcessSampleABG} 
              disabled={isProcessing}
              className="flex items-center"
            >
              <Monitor className="ml-2 h-4 w-4" />
              تحليل الغازات في الدم
            </Button>
            <Button 
              onClick={handleProcessSampleOximetry} 
              disabled={isProcessing}
              className="flex items-center"
            >
              <Activity className="ml-2 h-4 w-4" />
              تحليل بيانات الأوكسجين
            </Button>
          </div>
        </CardContent>
      </Card>
      
      {/* Data Export Section */}
      <Card className="mt-8">
        <CardHeader>
          <CardTitle className="flex items-center">
            <Download className="ml-2 h-5 w-5" />
            تصدير البيانات
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-muted-foreground mb-4">
            يمكنك تصدير بيانات المرضى لتحليلها خارج النظام:
          </p>
          <div className="flex flex-wrap gap-4">
            <Button variant="outline" className="flex items-center">
              <Download className="ml-2 h-4 w-4" />
              تصدير بيانات وظائف الرئة
            </Button>
            <Button variant="outline" className="flex items-center">
              <Download className="ml-2 h-4 w-4" />
              تصدير بيانات الغازات في الدم
            </Button>
            <Button variant="outline" className="flex items-center">
              <Download className="ml-2 h-4 w-4" />
              تصدير بيانات الأوكسجين
            </Button>
          </div>
        </CardContent>
      </Card>
      
      <ConfirmationDialog 
        isOpen={isDialogOpen}
        onClose={() => setDialogOpen(false)}
        onConfirm={handleConfirmConnect}
        title={`ربط مع ${selectedDevice?.name}`}
        description={`هل أنت متأكد أنك تريد ربط جهاز ${selectedDevice?.name}؟ سيؤدي هذا إلى مزامنة بيانات المرضى المتعلقة بالجهاز التنفسي.`}
      />
    </div>
  );
};

export default RespiratoryDeviceIntegration;