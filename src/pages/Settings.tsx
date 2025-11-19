
import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Switch } from '@/components/ui/switch';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { 
  Settings as SettingsIcon, 
  User, 
  Bell, 
  Shield, 
  Globe, 
  Palette,
  Database,
  Download,
  Upload,
  Trash2,
  Eye,
  EyeOff,
  Save,
  HardDriveDownload,
  Activity,
  Apple,
  Lock,
  RefreshCw
} from 'lucide-react';

const Settings = () => {
  const [connectedDevices, setConnectedDevices] = useState([
    { id: 'garmin', name: 'Garmin', icon: <Activity className="h-6 w-6 text-blue-600" /> },
    { id: 'apple-health', name: 'Apple Health', icon: <Apple className="h-6 w-6" /> },
  ]);
  const [profileSettings, setProfileSettings] = useState({
    firstName: 'أحمد',
    lastName: 'محمد',
    email: 'ahmed@example.com',
    phone: '+966501234567',
    dateOfBirth: '1990-01-01',
    gender: 'male',
    language: 'ar'
  });

  const [privacySettings, setPrivacySettings] = useState({
    profileVisibility: 'private',
    shareData: false,
    allowAnalytics: true,
    marketingConsent: false,
    twoFactorAuth: false
  });

  const [appearanceSettings, setAppearanceSettings] = useState({
    theme: 'light',
    fontSize: 'medium',
    highContrast: false,
    animations: true
  });

  const [dataSettings, setDataSettings] = useState({
    autoBackup: true,
    backupFrequency: 'weekly',
    dataRetention: '1year'
  });

  const [showPassword, setShowPassword] = useState(false);
  const [passwords, setPasswords] = useState({
    current: '',
    new: '',
    confirm: ''
  });

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-4xl mx-auto">
        <div className="mb-8">
          <div className="flex items-center mb-4">
            <SettingsIcon className="h-8 w-8 text-gray-600 mr-3" />
            <h1 className="text-3xl font-bold text-gray-900">الإعدادات</h1>
          </div>
          <p className="text-gray-600">إدارة إعدادات حسابك وتفضيلاتك</p>
        </div>

        <Tabs defaultValue="profile" className="space-y-6">
          <TabsList className="grid w-full grid-cols-6">
            <TabsTrigger value="profile">الملف الشخصي</TabsTrigger>
            <TabsTrigger value="security">الأمان</TabsTrigger>
            <TabsTrigger value="privacy">الخصوصية</TabsTrigger>
            <TabsTrigger value="appearance">المظهر</TabsTrigger>
            <TabsTrigger value="data">البيانات</TabsTrigger>
            <TabsTrigger value="devices">الأجهزة المتصلة</TabsTrigger>
          </TabsList>

          <TabsContent value="profile">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <User className="h-5 w-5 mr-2" />
                  معلومات الملف الشخصي
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-6">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium mb-2">الاسم الأول</label>
                      <Input
                        value={profileSettings.firstName}
                        onChange={(e) => setProfileSettings(prev => ({ ...prev, firstName: e.target.value }))}
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium mb-2">الاسم الأخير</label>
                      <Input
                        value={profileSettings.lastName}
                        onChange={(e) => setProfileSettings(prev => ({ ...prev, lastName: e.target.value }))}
                      />
                    </div>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium mb-2">البريد الإلكتروني</label>
                      <Input
                        type="email"
                        value={profileSettings.email}
                        onChange={(e) => setProfileSettings(prev => ({ ...prev, email: e.target.value }))}
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium mb-2">رقم الهاتف</label>
                      <Input
                        value={profileSettings.phone}
                        onChange={(e) => setProfileSettings(prev => ({ ...prev, phone: e.target.value }))}
                      />
                    </div>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium mb-2">تاريخ الميلاد</label>
                      <Input
                        type="date"
                        value={profileSettings.dateOfBirth}
                        onChange={(e) => setProfileSettings(prev => ({ ...prev, dateOfBirth: e.target.value }))}
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium mb-2">الجنس</label>
                      <select
                        value={profileSettings.gender}
                        onChange={(e) => setProfileSettings(prev => ({ ...prev, gender: e.target.value }))}
                        className="w-full p-2 border border-gray-300 rounded-md"
                      >
                        <option value="male">ذكر</option>
                        <option value="female">أنثى</option>
                      </select>
                    </div>
                  </div>

                  <div>
                    <label className="block text-sm font-medium mb-2">اللغة</label>
                    <select
                      value={profileSettings.language}
                      onChange={(e) => setProfileSettings(prev => ({ ...prev, language: e.target.value }))}
                      className="w-full p-2 border border-gray-300 rounded-md"
                    >
                      <option value="ar">العربية</option>
                    </select>
                  </div>

                  <Button className="w-full">
                    <Save className="h-4 w-4 mr-2" />
                    حفظ التغييرات
                  </Button>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="security">
            <div className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Shield className="h-5 w-5 mr-2" />
                    تغيير كلمة المرور
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium mb-2">كلمة المرور الحالية</label>
                      <div className="relative">
                        <Input
                          type={showPassword ? 'text' : 'password'}
                          value={passwords.current}
                          onChange={(e) => setPasswords(prev => ({ ...prev, current: e.target.value }))}
                        />
                        <button
                          type="button"
                          onClick={() => setShowPassword(!showPassword)}
                          className="absolute left-3 top-3 text-gray-400"
                        >
                          {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                        </button>
                      </div>
                    </div>

                    <div>
                      <label className="block text-sm font-medium mb-2">كلمة المرور الجديدة</label>
                      <Input
                        type={showPassword ? 'text' : 'password'}
                        value={passwords.new}
                        onChange={(e) => setPasswords(prev => ({ ...prev, new: e.target.value }))}
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium mb-2">تأكيد كلمة المرور الجديدة</label>
                      <Input
                        type={showPassword ? 'text' : 'password'}
                        value={passwords.confirm}
                        onChange={(e) => setPasswords(prev => ({ ...prev, confirm: e.target.value }))}
                      />
                    </div>

                    <Button>تحديث كلمة المرور</Button>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Lock className="h-5 w-5 mr-2" />
                    المصادقة الثنائية
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="font-medium">تفعيل المصادقة الثنائية</h3>
                      <p className="text-sm text-gray-600">حماية إضافية لحسابك</p>
                    </div>
                    <Switch
                      checked={privacySettings.twoFactorAuth}
                      onCheckedChange={(checked) => 
                        setPrivacySettings(prev => ({ ...prev, twoFactorAuth: checked }))
                      }
                    />
                  </div>
                  {privacySettings.twoFactorAuth && (
                    <div className="mt-4 p-4 bg-green-50 rounded-lg">
                      <p className="text-sm text-green-800">
                        المصادقة الثنائية مفعلة. ستحتاج إلى رمز التحقق عند تسجيل الدخول.
                      </p>
                    </div>
                  )}
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Activity className="h-5 w-5 mr-2" />
                    أجهزتي المتصلة
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="flex items-center justify-between p-3 border rounded-lg">
                      <div className="flex items-center space-x-3 space-x-reverse">
                        <div className="p-2 bg-blue-100 rounded-lg">
                          <Activity className="h-5 w-5 text-blue-600" />
                        </div>
                        <div>
                          <p className="font-medium">Windows 11 - Chrome</p>
                          <p className="text-sm text-gray-500">آخر استخدام: اليوم 10:30 صباحاً</p>
                        </div>
                      </div>
                      <Button variant="outline" size="sm">قطع الاتصال</Button>
                    </div>
                    
                    <div className="flex items-center justify-between p-3 border rounded-lg">
                      <div className="flex items-center space-x-3 space-x-reverse">
                        <div className="p-2 bg-green-100 rounded-lg">
                          <Apple className="h-5 w-5 text-green-600" />
                        </div>
                        <div>
                          <p className="font-medium">iPhone 14 - Safari</p>
                          <p className="text-sm text-gray-500">آخر استخدام: أمس 8:45 مساءً</p>
                        </div>
                      </div>
                      <Button variant="outline" size="sm">قطع الاتصال</Button>
                    </div>
                    
                    <Button variant="outline" className="w-full">
                      <RefreshCw className="h-4 w-4 mr-2" />
                      تحديث القائمة
                    </Button>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="privacy">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Shield className="h-5 w-5 mr-2" />
                  إعدادات الخصوصية
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="font-medium">مشاركة البيانات للبحث العلمي</h3>
                      <p className="text-sm text-gray-600">المساهمة في تطوير الطب عبر مشاركة البيانات المجهولة</p>
                    </div>
                    <Switch
                      checked={privacySettings.shareData}
                      onCheckedChange={(checked) => 
                        setPrivacySettings(prev => ({ ...prev, shareData: checked }))
                      }
                    />
                  </div>

                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="font-medium">السماح بالتحليلات</h3>
                      <p className="text-sm text-gray-600">مساعدتنا في تحسين الخدمة عبر تحليل الاستخدام</p>
                    </div>
                    <Switch
                      checked={privacySettings.allowAnalytics}
                      onCheckedChange={(checked) => 
                        setPrivacySettings(prev => ({ ...prev, allowAnalytics: checked }))
                      }
                    />
                  </div>

                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="font-medium">الموافقة على التسويق</h3>
                      <p className="text-sm text-gray-600">استقبال عروض وأخبار المنصة</p>
                    </div>
                    <Switch
                      checked={privacySettings.marketingConsent}
                      onCheckedChange={(checked) => 
                        setPrivacySettings(prev => ({ ...prev, marketingConsent: checked }))
                      }
                    />
                  </div>

                  <div>
                    <h3 className="font-medium mb-2">مستوى الخصوصية</h3>
                    <select
                      value={privacySettings.profileVisibility}
                      onChange={(e) => setPrivacySettings(prev => ({ ...prev, profileVisibility: e.target.value }))}
                      className="w-full p-2 border border-gray-300 rounded-md"
                    >
                      <option value="private">خاص - لا يمكن لأحد رؤية ملفك</option>
                      <option value="limited">محدود - للأطباء المعتمدين فقط</option>
                      <option value="public">عام - للجميع</option>
                    </select>
                  </div>

                  <div className="p-4 bg-blue-50 rounded-lg border border-blue-200">
                    <h4 className="font-medium text-blue-800 flex items-center">
                      <Shield className="h-4 w-4 mr-2" />
                      التحكم في البيانات
                    </h4>
                    <p className="text-sm text-blue-700 mt-1">
                      لديك السيطرة الكاملة على بياناتك. يمكنك تصديرها أو حذفها في أي وقت.
                    </p>
                    <div className="flex space-x-2 mt-3 space-x-reverse">
                      <Button variant="outline" size="sm">
                        <Download className="h-4 w-4 mr-1" />
                        تصدير البيانات
                      </Button>
                      <Button variant="outline" size="sm" className="text-red-600 border-red-200 hover:bg-red-50">
                        <Trash2 className="h-4 w-4 mr-1" />
                        حذف الحساب
                      </Button>
                    </div>
                  </div>

                  <Button className="w-full">حفظ إعدادات الخصوصية</Button>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="appearance">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Palette className="h-5 w-5 mr-2" />
                  إعدادات المظهر
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-6">
                  <div>
                    <h3 className="font-medium mb-2">السمة</h3>
                    <div className="grid grid-cols-3 gap-4">
                      {['light', 'dark', 'auto'].map((theme) => (
                        <button
                          key={theme}
                          onClick={() => setAppearanceSettings(prev => ({ ...prev, theme }))}
                          className={`p-4 border rounded-lg text-center ${
                            appearanceSettings.theme === theme
                              ? 'border-blue-500 bg-blue-50'
                              : 'border-gray-200'
                          }`}
                        >
                          {theme === 'light' && 'فاتح'}
                          {theme === 'dark' && 'داكن'}
                          {theme === 'auto' && 'تلقائي'}
                        </button>
                      ))}
                    </div>
                  </div>

                  <div>
                    <h3 className="font-medium mb-2">حجم الخط</h3>
                    <select
                      value={appearanceSettings.fontSize}
                      onChange={(e) => setAppearanceSettings(prev => ({ ...prev, fontSize: e.target.value }))}
                      className="w-full p-2 border border-gray-300 rounded-md"
                    >
                      <option value="small">صغير</option>
                      <option value="medium">متوسط</option>
                      <option value="large">كبير</option>
                    </select>
                  </div>

                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="font-medium">التباين العالي</h3>
                      <p className="text-sm text-gray-600">لسهولة القراءة</p>
                    </div>
                    <Switch
                      checked={appearanceSettings.highContrast}
                      onCheckedChange={(checked) => 
                        setAppearanceSettings(prev => ({ ...prev, highContrast: checked }))
                      }
                    />
                  </div>

                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="font-medium">الحركات والانتقالات</h3>
                      <p className="text-sm text-gray-600">تفعيل التأثيرات المرئية</p>
                    </div>
                    <Switch
                      checked={appearanceSettings.animations}
                      onCheckedChange={(checked) => 
                        setAppearanceSettings(prev => ({ ...prev, animations: checked }))
                      }
                    />
                  </div>

                  <Button className="w-full">حفظ إعدادات المظهر</Button>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="data">
            <div className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Database className="h-5 w-5 mr-2" />
                    إدارة البيانات
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-6">
                    <div className="flex items-center justify-between">
                      <div>
                        <h3 className="font-medium">النسخ الاحتياطي التلقائي</h3>
                        <p className="text-sm text-gray-600">حفظ بياناتك تلقائياً</p>
                      </div>
                      <Switch
                        checked={dataSettings.autoBackup}
                        onCheckedChange={(checked) => 
                          setDataSettings(prev => ({ ...prev, autoBackup: checked }))
                        }
                      />
                    </div>

                    <div>
                      <h3 className="font-medium mb-2">تكرار النسخ الاحتياطي</h3>
                      <select
                        value={dataSettings.backupFrequency}
                        onChange={(e) => setDataSettings(prev => ({ ...prev, backupFrequency: e.target.value }))}
                        className="w-full p-2 border border-gray-300 rounded-md"
                        disabled={!dataSettings.autoBackup}
                      >
                        <option value="daily">يومياً</option>
                        <option value="weekly">أسبوعياً</option>
                        <option value="monthly">شهرياً</option>
                      </select>
                    </div>

                    <div>
                      <h3 className="font-medium mb-2">مدة الاحتفاظ بالبيانات</h3>
                      <select
                        value={dataSettings.dataRetention}
                        onChange={(e) => setDataSettings(prev => ({ ...prev, dataRetention: e.target.value }))}
                        className="w-full p-2 border border-gray-300 rounded-md"
                      >
                        <option value="6months">6 أشهر</option>
                        <option value="1year">سنة واحدة</option>
                        <option value="2years">سنتان</option>
                        <option value="forever">دائماً</option>
                      </select>
                    </div>

                    <div className="flex space-x-2 space-x-reverse">
                      <Button variant="outline" className="flex-1">
                        <Download className="h-4 w-4 mr-2" />
                        تصدير البيانات
                      </Button>
                      <Button variant="outline" className="flex-1">
                        <Upload className="h-4 w-4 mr-2" />
                        استيراد البيانات
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle className="text-red-600">منطقة الخطر</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="p-4 bg-red-50 rounded-lg">
                      <h3 className="font-medium text-red-800 mb-2">حذف الحساب</h3>
                      <p className="text-sm text-red-700 mb-4">
                        سيتم حذف جميع بياناتك نهائياً ولن يمكن استرجاعها
                      </p>
                      <Button variant="destructive">
                        <Trash2 className="h-4 w-4 mr-2" />
                        حذف الحساب نهائياً
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="devices">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <HardDriveDownload className="h-5 w-5 mr-2" />
                  الأجهزة المتصلة
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {connectedDevices.length > 0 ? (
                    connectedDevices.map(device => (
                      <div key={device.id} className="flex items-center justify-between p-4 border rounded-lg">
                        <div className="flex items-center space-x-4">
                          {device.icon}
                          <span className="font-medium">{device.name}</span>
                        </div>
                        <Button variant="destructive" onClick={() => setConnectedDevices(connectedDevices.filter(d => d.id !== device.id))}>
                          قطع الاتصال
                        </Button>
                      </div>
                    ))
                  ) : (
                    <p className="text-center text-gray-500">لا توجد أجهزة متصلة حالياً.</p>
                  )}
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

export default Settings;
