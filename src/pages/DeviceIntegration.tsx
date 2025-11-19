import React, { useState } from 'react';
import { Apple, HeartPulse, Activity } from 'lucide-react'; // Using generic icons for representation
import DeviceCard from '@/components/DeviceIntegration/DeviceCard';
import ConfirmationDialog from '@/components/DeviceIntegration/ConfirmationDialog';

const initialDevices = [
  {
    id: 'apple-health',
    name: 'Apple Health',
    description: 'مزامنة بياناتك من تطبيق الصحة على أجهزة Apple.',
    icon: <Apple className="h-8 w-8" />,
    isConnected: false,
  },
  {
    id: 'google-fit',
    name: 'Google Fit',
    description: 'مزامنة بياناتك من Google Fit على أجهزة Android.',
    icon: <HeartPulse className="h-8 w-8 text-red-500" />,
    isConnected: false,
  },
  {
    id: 'garmin',
    name: 'Garmin',
    description: 'ربط ساعتك أو جهاز Garmin الخاص بك لمزامنة الأنشطة.',
    icon: <Activity className="h-8 w-8 text-blue-600" />,
    isConnected: true, // Example of a connected device
  },
  {
    id: 'fitbit',
    name: 'Fitbit',
    description: 'مزامنة بياناتك من أجهزة تتبع اللياقة البدنية Fitbit.',
    icon: <Activity className="h-8 w-8 text-teal-500" />,
    isConnected: false,
  },
];

const DeviceIntegration: React.FC = () => {
  const [devices, setDevices] = useState(initialDevices);
  const [selectedDevice, setSelectedDevice] = useState<any>(null);
  const [isDialogOpen, setDialogOpen] = useState(false);

  const handleConnectClick = (device: any) => {
    setSelectedDevice(device);
    setDialogOpen(true);
  };

  const handleConfirmConnect = () => {
    if (selectedDevice) {
      console.log(`Connecting to ${selectedDevice.name}...`);
      setDevices(devices.map(d => 
        d.id === selectedDevice.id ? { ...d, isConnected: true } : d
      ));
    }
    setDialogOpen(false);
    setSelectedDevice(null);
  };

  return (
    <div className="flex-1 space-y-4 p-8 pt-6">
      <div className="flex items-center justify-between space-y-2">
        <h2 className="text-3xl font-bold tracking-tight">الربط مع الأجهزة</h2>
      </div>
      <p className="text-muted-foreground">
        قم بربط تطبيقاتك وأجهزتك الصحية لمزامنة بياناتك تلقائيًا مع منصتنا.
      </p>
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
      <ConfirmationDialog 
        isOpen={isDialogOpen}
        onClose={() => setDialogOpen(false)}
        onConfirm={handleConfirmConnect}
        title={`ربط مع ${selectedDevice?.name}`}
        description={`هل أنت متأكد أنك تريد ربط حسابك مع ${selectedDevice?.name}؟ سيؤدي هذا إلى مزامنة بياناتك الصحية.`}
      />
    </div>
  );
};

export default DeviceIntegration;
