
import React, { useState, useEffect } from 'react';
import { User, Mail, Phone, Calendar, MapPin, Edit, Save, X } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import Footer from '@/components/Layout/Footer';
import ProfileImageUpload from '@/components/Profile/ProfileImageUpload';
import { useLocalAuth } from '@/hooks/useLocalAuth';
import { useToast } from '@/hooks/use-toast';

interface UserProfile {
  fullName: string;
  email: string;
  phone: string;
  dateOfBirth: string;
  gender: string;
  profileImageUrl: string;
}

const Profile = () => {
  const [isEditing, setIsEditing] = useState(false);
  const [profile, setProfile] = useState<UserProfile>({
    fullName: 'أحمد محمد علي',
    email: 'ahmed@example.com',
    phone: '+966501234567',
    dateOfBirth: '1990-01-15',
    gender: 'male',
    profileImageUrl: ''
  });
  const [editedProfile, setEditedProfile] = useState<UserProfile>(profile);
  const { user } = useLocalAuth();
  const { toast } = useToast();

  useEffect(() => {
    if (user?.email) {
      setProfile(prev => ({ ...prev, email: user.email! }));
      setEditedProfile(prev => ({ ...prev, email: user.email! }));
    }
  }, [user]);

  const handleEdit = () => {
    setIsEditing(true);
    setEditedProfile(profile);
  };

  const handleCancel = () => {
    setIsEditing(false);
    setEditedProfile(profile);
  };

  const handleSave = async () => {
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      setProfile(editedProfile);
      setIsEditing(false);
      
      toast({
        title: "تم حفظ التغييرات",
        description: "تم تحديث معلومات الملف الشخصي بنجاح",
      });
    } catch (error) {
      toast({
        title: "فشل في حفظ التغييرات",
        description: "حدث خطأ أثناء تحديث الملف الشخصي",
        variant: "destructive",
      });
    }
  };

  const handleInputChange = (field: keyof UserProfile) => (e: React.ChangeEvent<HTMLInputElement>) => {
    setEditedProfile(prev => ({ ...prev, [field]: e.target.value }));
  };

  const handleImageUpdate = (imageUrl: string) => {
    if (isEditing) {
      setEditedProfile(prev => ({ ...prev, profileImageUrl: imageUrl }));
    } else {
      setProfile(prev => ({ ...prev, profileImageUrl: imageUrl }));
    }
  };

  const currentProfile = isEditing ? editedProfile : profile;

  return (
    <div className="min-h-screen flex flex-col bg-gray-50">
      <main className="flex-grow">
        <div className="container mx-auto px-4 py-8">
          <div className="max-w-2xl mx-auto">
            {/* Header */}
            <div className="text-center mb-8">
              <h1 className="text-3xl font-bold mb-2">الملف الشخصي</h1>
              <p className="text-gray-600">إدارة معلوماتك الشخصية وإعدادات الحساب</p>
            </div>

            {/* Profile Image */}
            <Card className="mb-6">
              <CardHeader className="text-center">
                <CardTitle>صورة الملف الشخصي</CardTitle>
                <CardDescription>اختر صورة تمثلك في المنصة</CardDescription>
              </CardHeader>
              <CardContent className="flex justify-center">
                <ProfileImageUpload
                  currentImageUrl={currentProfile.profileImageUrl}
                  onImageUpdate={handleImageUpdate}
                />
              </CardContent>
            </Card>

            {/* Profile Information */}
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle>المعلومات الشخصية</CardTitle>
                    <CardDescription>تفاصيل حسابك ومعلوماتك الأساسية</CardDescription>
                  </div>
                  
                  {!isEditing ? (
                    <Button onClick={handleEdit} className="gap-2">
                      <Edit className="h-4 w-4" />
                      تعديل
                    </Button>
                  ) : (
                    <div className="flex gap-2">
                      <Button onClick={handleSave} className="gap-2 bg-medical-green hover:bg-green-600">
                        <Save className="h-4 w-4" />
                        حفظ
                      </Button>
                      <Button onClick={handleCancel} variant="outline" className="gap-2">
                        <X className="h-4 w-4" />
                        إلغاء
                      </Button>
                    </div>
                  )}
                </div>
              </CardHeader>
              
              <CardContent className="space-y-6">
                {/* Full Name */}
                <div className="space-y-2">
                  <Label htmlFor="fullName" className="flex items-center gap-2">
                    <User className="h-4 w-4" />
                    الاسم الكامل
                  </Label>
                  {isEditing ? (
                    <Input
                      id="fullName"
                      value={editedProfile.fullName}
                      onChange={handleInputChange('fullName')}
                      placeholder="أدخل اسمك الكامل"
                    />
                  ) : (
                    <p className="text-lg font-medium">{profile.fullName}</p>
                  )}
                </div>

                {/* Email */}
                <div className="space-y-2">
                  <Label className="flex items-center gap-2">
                    <Mail className="h-4 w-4" />
                    البريد الإلكتروني
                  </Label>
                  <p className="text-lg font-medium text-gray-600">{profile.email}</p>
                  <p className="text-xs text-gray-500">لا يمكن تغيير البريد الإلكتروني</p>
                </div>

                {/* Phone */}
                <div className="space-y-2">
                  <Label htmlFor="phone" className="flex items-center gap-2">
                    <Phone className="h-4 w-4" />
                    رقم الهاتف
                  </Label>
                  {isEditing ? (
                    <Input
                      id="phone"
                      value={editedProfile.phone}
                      onChange={handleInputChange('phone')}
                      placeholder="+966501234567"
                      dir="ltr"
                    />
                  ) : (
                    <p className="text-lg font-medium">{profile.phone}</p>
                  )}
                </div>

                {/* Date of Birth */}
                <div className="space-y-2">
                  <Label htmlFor="dateOfBirth" className="flex items-center gap-2">
                    <Calendar className="h-4 w-4" />
                    تاريخ الميلاد
                  </Label>
                  {isEditing ? (
                    <Input
                      id="dateOfBirth"
                      type="date"
                      value={editedProfile.dateOfBirth}
                      onChange={handleInputChange('dateOfBirth')}
                    />
                  ) : (
                    <p className="text-lg font-medium">
                      {new Date(profile.dateOfBirth).toLocaleDateString('ar-IQ')}
                    </p>
                  )}
                </div>

                {/* Gender */}
                <div className="space-y-2">
                  <Label className="flex items-center gap-2">
                    <User className="h-4 w-4" />
                    الجنس
                  </Label>
                  {isEditing ? (
                    <Select 
                      value={editedProfile.gender} 
                      onValueChange={(value) => setEditedProfile(prev => ({ ...prev, gender: value }))}
                    >
                      <SelectTrigger>
                        <SelectValue placeholder="اختر الجنس" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="male">ذكر</SelectItem>
                        <SelectItem value="female">أنثى</SelectItem>
                      </SelectContent>
                    </Select>
                  ) : (
                    <p className="text-lg font-medium">
                      {profile.gender === 'male' ? 'ذكر' : 'أنثى'}
                    </p>
                  )}
                </div>
              </CardContent>
            </Card>

            {/* Account Settings */}
            <Card className="mt-6">
              <CardHeader>
                <CardTitle>إعدادات الحساب</CardTitle>
                <CardDescription>إعدادات الأمان والخصوصية</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="font-medium">تغيير كلمة المرور</h4>
                    <p className="text-sm text-gray-600">قم بتحديث كلمة مرور حسابك</p>
                  </div>
                  <Button variant="outline">
                    تغيير كلمة المرور
                  </Button>
                </div>
                
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="font-medium">التحقق بخطوتين</h4>
                    <p className="text-sm text-gray-600">إضافة طبقة حماية إضافية لحسابك</p>
                  </div>
                  <Button variant="outline">
                    تفعيل
                  </Button>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>
      
      <Footer />
    </div>
  );
};

export default Profile;
