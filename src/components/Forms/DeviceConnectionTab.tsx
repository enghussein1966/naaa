import React, { useState, useMemo } from "react";
import { AlertTriangle, Link, PlusCircle, Circle, CheckCircle } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { toast } from "react-hot-toast"; // أداة toast بسيطة

interface Device {
  id: string;
  name: string;
  status: "متصل" | "غير متصل";
  type: string;
}

interface FormData {
  deviceID: string;
  patientID: string;
  patientName: string;
}

interface Props {
  connectedDevices: Device[];
  isDeviceConnected: boolean;
  formData: FormData;
  handleDeviceConnect: (id: string) => Promise<boolean>; // async لتحديد النجاح
  handleSubmit: (e: React.FormEvent) => Promise<void>;
  setIsDeviceConnected: (b: boolean) => void;
  handleChange: (e: React.ChangeEvent<HTMLInputElement>) => void;
  isSubmitting: boolean;
}

const DeviceConnectionTab: React.FC<Props> = ({
  connectedDevices,
  isDeviceConnected,
  formData,
  handleDeviceConnect,
  handleSubmit,
  setIsDeviceConnected,
  handleChange,
  isSubmitting,
}) => {
  const [searchTerm, setSearchTerm] = useState("");
  const [connectingDevice, setConnectingDevice] = useState<string | null>(null);

  const filteredDevices = useMemo(
    () =>
      connectedDevices
        .filter((d) => d.name.includes(searchTerm))
        .sort((a, b) => {
          if (a.status === b.status) return a.name.localeCompare(b.name);
          return a.status === "متصل" ? -1 : 1;
        }),
    [connectedDevices, searchTerm]
  );

  const connectDevice = async (id: string) => {
    setConnectingDevice(id);
    try {
      const success = await handleDeviceConnect(id);
      if (success) toast.success("تم الاتصال بالجهاز بنجاح");
      else toast.error("فشل الاتصال بالجهاز");
    } catch (err) {
      toast.error("حدث خطأ أثناء الاتصال");
    } finally {
      setConnectingDevice(null);
    }
  };

  const submitHandler = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await handleSubmit(e);
      toast.success("تم تحليل البيانات بنجاح");
    } catch (err) {
      toast.error("فشل تحليل البيانات");
    }
  };

  const confirmDisconnect = () => {
    if (window.confirm("هل أنت متأكد من قطع الاتصال؟")) {
      setIsDeviceConnected(false);
      handleChange({ target: { name: "deviceID", value: "" } } as any);
      toast("تم قطع الاتصال بالجهاز", { icon: "⚠️" });
    }
  };

  return (
    <div className="space-y-6">
      {/* تعليمات الاتصال */}
      <div className="bg-amber-50 border border-amber-200 rounded-lg p-4 flex items-start">
        <AlertTriangle className="h-5 w-5 text-amber-500 mr-2 mt-0.5 flex-shrink-0" />
        <div>
          <h3 className="font-medium text-amber-800">تعليمات الاتصال بالأجهزة</h3>
          <p className="text-sm text-amber-700 mt-1">
            لاتصال آمن بأجهزة المختبر، يرجى التأكد من الاتصال بشبكة المختبر المحلية أولاً،
            ثم تفعيل بروتوكول الاتصال ASTM/HL7 من إعدادات الجهاز.
          </p>
        </div>
      </div>

      {/* قائمة الأجهزة */}
      <div className="border rounded-lg">
        <div className="p-4 border-b bg-gray-50 flex flex-col md:flex-row md:justify-between md:items-center">
          <h3 className="font-medium">الأجهزة المتاحة للاتصال</h3>
          <Input
            placeholder="ابحث عن جهاز..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="mt-2 md:mt-0 md:w-64"
          />
        </div>

        <div className="p-4 divide-y">
          {filteredDevices.map((device, index) => (
            <div key={index} className="py-3 flex items-center justify-between">
              <div>
                <div className="flex items-center space-x-2">
                  <h4 className="font-medium">{device.name}</h4>
                  <Badge
                    className={`mr-2 ${device.status === "متصل" ? "bg-green-100 text-green-800" : "bg-gray-100 text-gray-800"}`}
                    variant="outline"
                  >
                    {device.status}
                  </Badge>
                  {device.status === "متصل" ? (
                    <CheckCircle className="h-4 w-4 text-green-500" />
                  ) : (
                    <Circle className="h-4 w-4 text-gray-400" />
                  )}
                </div>
                <p className="text-sm text-gray-500">معرف الجهاز: {device.id}</p>
              </div>
              <Button
                variant="outline"
                size="sm"
                onClick={() => connectDevice(device.id)}
                disabled={device.status !== "متصل" || isDeviceConnected}
              >
                {connectingDevice === device.id
                  ? "جاري الاتصال..."
                  : isDeviceConnected && formData.deviceID === device.id
                  ? "تم الاتصال"
                  : "اتصال"}
              </Button>
            </div>
          ))}
          {filteredDevices.length === 0 && (
            <p className="text-sm text-gray-500 mt-2">لا يوجد أجهزة مطابقة للبحث.</p>
          )}
        </div>

        {/* أزرار إضافة/إدارة */}
        <div className="p-4 border-t bg-gray-50 flex justify-end space-x-2">
          <Button variant="outline" className="flex items-center">
            <PlusCircle className="h-4 w-4 mr-2" />
            إضافة جهاز جديد
          </Button>
          <Button variant="outline" className="flex items-center">
            <Link className="h-4 w-4 mr-2" />
            إدارة الاتصالات
          </Button>
        </div>
      </div>

      {/* قسم الجهاز المتصل */}
      {isDeviceConnected && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center">
              <div className="h-2 w-2 rounded-full bg-green-500 animate-pulse mr-2"></div>
              <h3 className="font-medium text-green-800">جهاز متصل: {formData.deviceID}</h3>
            </div>
            <Button
              variant="outline"
              size="sm"
              onClick={confirmDisconnect}
              className="text-red-500 hover:text-red-600 hover:bg-red-50"
            >
              قطع الاتصال
            </Button>
          </div>

          <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="patientID">معرف المريض</Label>
              <Input
                id="patientID"
                name="patientID"
                placeholder="أدخل معرف المريض للجهاز"
                required
                value={formData.patientID}
                onChange={handleChange}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="patientName">اسم المريض</Label>
              <Input
                id="patientName"
                name="patientName"
                placeholder="اسم المريض الكامل"
                required
                value={formData.patientName}
                onChange={handleChange}
              />
            </div>
          </div>

          <div className="mt-4 flex justify-between">
            <Button variant="outline" disabled={isSubmitting}>
              {isSubmitting ? "جاري الاستيراد..." : "استيراد البيانات من الجهاز"}
            </Button>
            <Button
              className="bg-medical-blue hover:bg-blue-600"
              onClick={submitHandler}
              disabled={isSubmitting}
            >
              {isSubmitting ? "جاري المعالجة..." : "تحليل البيانات"}
            </Button>
          </div>
        </div>
      )}
    </div>
  );
};

export default DeviceConnectionTab;
