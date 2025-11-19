import React, { useState } from 'react';
import { Button } from '@/components/ui/button';
import { ScrollArea } from '@/components/ui/scroll-area';
import { 
  X,
  Wifi,
  Bluetooth,
  Usb,
  Network,
  Loader2,
  CheckCircle,
  AlertCircle,
  Info,
  Search,
  RefreshCw,
  Power,
  MinusCircle,
  PlusCircle
} from 'lucide-react';
import { medicalDevices, deviceCategories, MedicalDevice } from '@/data/medicalDevices';
import { translations } from '@/locales';
import { toast } from 'react-toastify'; // ← استيراد مباشر

interface DeviceIntegrationPanelProps {
  isOpen: boolean;
  onClose: () => void;
  onDeviceConnect: (device: MedicalDevice) => void;
}

const DeviceIntegrationPanel: React.FC<DeviceIntegrationPanelProps> = ({ 
  isOpen,
  onClose,
  onDeviceConnect
}) => {
  const [selectedCategory, setSelectedCategory] = useState<string>('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [connectingDeviceId, setConnectingDeviceId] = useState<string | null>(null);
  const [connectedDevices, setConnectedDevices] = useState<string[]>([]);
  const [language, setLanguage] = useState<'ar' | 'en'>('ar');

  const t = translations[language];

  const filteredDevices = medicalDevices
    .filter(device => selectedCategory === 'all' || device.type === selectedCategory)
    .filter(device =>
      device.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      device.description.toLowerCase().includes(searchTerm.toLowerCase())
    );

  const getDeviceById = (id: string) => medicalDevices.find(d => d.id === id);

  const handleConnectDevice = async (device: MedicalDevice) => {
    if (connectingDeviceId === device.id || connectedDevices.includes(device.id)) return;

    setConnectingDeviceId(device.id);

    toast.info(`جارٍ الربط بـ "${device.name}"...`, {
      position: "top-right",
      autoClose: 2000,
    });

    setTimeout(() => {
      setConnectedDevices(prev => [...prev, device.id]);
      setConnectingDeviceId(null);
      onDeviceConnect(device);

      toast.success(`✅ تم الاتصال بـ "${device.name}" بنجاح!`, {
        position: "top-right",
        autoClose: 3000,
      });
    }, 2000);
  };

  const handleDisconnectDevice = (deviceId: string) => {
    setConnectedDevices(prev => prev.filter(id => id !== deviceId));
    toast.warning(`⚠️ تم فصل الجهاز "${getDeviceById(deviceId)?.name}"`, {
      position: "top-right",
      autoClose: 2000,
    });
  };

  const handleReconnectDevice = (device: MedicalDevice) => {
    handleConnectDevice(device);
  };

  const toggleLanguage = () => {
    setLanguage(prev => prev === 'ar' ? 'en' : 'ar');
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'connected': return 'text-green-600';
      case 'busy': return 'text-amber-600';
      case 'offline': return 'text-red-600';
      default: return 'text-blue-600';
    }
  };

  const getConnectionIcon = (connectionType: string) => {
    switch (connectionType) {
      case 'usb': return <Usb className="h-4 w-4" />;
      case 'bluetooth': return <Bluetooth className="h-4 w-4" />;
      case 'wifi': return <Wifi className="h-4 w-4" />;
      case 'network': return <Network className="h-4 w-4" />;
      default: return <Info className="h-4 w-4" />;
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'connected': return <CheckCircle className="h-4 w-4 text-green-500" />;
      case 'busy': return <AlertCircle className="h-4 w-4 text-amber-500" />;
      case 'offline': return <X className="h-4 w-4 text-red-500" />;
      default: return <Info className="h-4 w-4 text-blue-500" />;
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 bg-black/50 flex">
      <div className="ml-auto h-full w-full max-w-md bg-white flex flex-col shadow-xl">
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b bg-gradient-to-r from-blue-500 to-indigo-600 text-white">
          <h2 className="text-lg font-bold">{t.title}</h2>
          <div className="flex items-center space-x-2">
            <Button variant="ghost" size="icon" onClick={toggleLanguage}>
              {language === 'ar' ? 'EN' : 'AR'}
            </Button>
            <Button variant="ghost" size="icon" onClick={onClose}>
              <X className="h-5 w-5" />
            </Button>
          </div>
        </div>

        {/* Search Bar */}
        <div className="p-4 border-b">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
            <input
              type="text"
              placeholder={t.searchPlaceholder}
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
        </div>

        {/* Category Filter */}
        <div className="p-4 border-b">
          <div className="flex flex-wrap gap-2 mb-2">
            <span className="text-sm font-medium text-gray-700">{t.categoryFilter}</span>
          </div>
          <div className="flex flex-wrap gap-2">
            {deviceCategories.map(category => (
              <Button
                key={category.id}
                variant={selectedCategory === category.id ? 'default' : 'outline'}
                size="sm"
                onClick={() => setSelectedCategory(category.id)}
                className="capitalize"
              >
                <span className="mr-1">{category.icon}</span>
                {category.name}
              </Button>
            ))}
          </div>
        </div>

        {/* Device List */}
        <ScrollArea className="flex-1 p-4">
          <div className="space-y-3">
            {filteredDevices.length === 0 ? (
              <div className="text-center py-8">
                <Info className="h-12 w-12 text-gray-300 mx-auto mb-4" />
                <h3 className="text-lg font-medium mb-2">{t.noDevices}</h3>
                <p className="text-gray-500 text-sm">
                  {t.searchPlaceholder}
                </p>
              </div>
            ) : (
              filteredDevices.map(device => (
                <div 
                  key={device.id}
                  className={`border rounded-lg p-4 hover:bg-gray-50 transition-colors ${
                    connectedDevices.includes(device.id) ? 'border-green-200 bg-green-50' : ''
                  }`}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex items-start">
                      <span className="text-2xl mr-3">{device.icon}</span>
                      <div>
                        <h3 className="font-medium">{device.name}</h3>
                        <p className="text-sm text-gray-600 mt-1">
                          {device.description}
                        </p>
                        <div className="flex flex-wrap gap-1 mt-2">
                          {device.capabilities.map((capability, index) => (
                            <span 
                              key={index}
                              className="inline-block px-2 py-1 text-xs bg-blue-100 text-blue-800 rounded-full"
                            >
                              {capability}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>
                  </div>
                  
                  <div className="flex items-center justify-between mt-4 pt-3 border-t">
                    <div className="flex items-center">
                      <div className={`flex items-center text-sm ${getStatusColor(device.status)}`}>
                        {getStatusIcon(device.status)}
                        <span className="ml-1">{t.status[device.status]}</span>
                      </div>
                    </div>
                    
                    <div className="flex items-center space-x-1">
                      {connectedDevices.includes(device.id) ? (
                        <>
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => handleDisconnectDevice(device.id)}
                            disabled={connectingDeviceId === device.id}
                          >
                            <MinusCircle className="h-4 w-4 mr-1" />
                            {t.disconnectAll}
                          </Button>
                          <Button
                            size="sm"
                            variant="secondary"
                            onClick={() => handleReconnectDevice(device)}
                            disabled={connectingDeviceId === device.id}
                          >
                            <RefreshCw className="h-4 w-4 mr-1" />
                            إعادة الاتصال
                          </Button>
                        </>
                      ) : (
                        <Button
                          size="sm"
                          disabled={connectingDeviceId === device.id}
                          onClick={() => handleConnectDevice(device)}
                        >
                          {connectingDeviceId === device.id ? (
                            <>
                              <Loader2 className="h-4 w-4 ml-2 animate-spin" />
                              جاري الربط...
                            </>
                          ) : (
                            t.connectButton
                          )}
                        </Button>
                      )}
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </ScrollArea>

        {/* Connected Devices Summary */}
        <div className="p-4 border-t bg-gray-50">
          <div className="flex items-center justify-between text-sm">
            <div className="flex items-center text-gray-600">
              <Info className="h-4 w-4 ml-1" />
              <span>{t.connectedDevices}: {connectedDevices.length}</span>
            </div>
            <Button 
              variant="outline" 
              size="sm" 
              onClick={() => setConnectedDevices([])}
              disabled={connectedDevices.length === 0}
            >
              <Power className="h-4 w-4 mr-1" />
              {t.disconnectAll}
            </Button>
          </div>

          {connectedDevices.length > 0 && (
            <div className="mt-3 space-y-2">
              <h4 className="font-medium text-sm text-gray-700">الأجهزة المتصلة:</h4>
              <ul className="space-y-1 text-sm">
                {connectedDevices.map(id => {
                  const device = getDeviceById(id);
                  if (!device) return null;
                  return (
                    <li key={id} className="flex items-center justify-between bg-white p-2 rounded-md border">
                      <span className="text-gray-800">{device.name}</span>
                      <Button 
                        variant="ghost" 
                        size="icon" 
                        onClick={() => handleDisconnectDevice(id)}
                      >
                        <X className="h-4 w-4" />
                      </Button>
                    </li>
                  );
                })}
              </ul>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default DeviceIntegrationPanel;