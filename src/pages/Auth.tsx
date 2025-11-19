import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Eye, EyeOff, Mail, Lock, User, ArrowRight, CheckCircle, AlertTriangle } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { useToast } from '@/hooks/use-toast';
import { useLocalAuth } from '@/hooks/useLocalAuth';
import ProfileImageUpload from '@/components/Profile/ProfileImageUpload';
import { validateEmailDomain } from '@/utils/emailDomainValidation';
import AllowedDomainsInfo from '@/components/Auth/AllowedDomainsInfo';

// --- تعريف نوع المستخدم ---
interface User {
  id: string;
  fullName: string;
  email: string;
  password: string;
  avatarUrl?: string;
  role: 'admin' | 'doctor' | 'patient';
  isVerified: boolean;
  createdAt: string;
}

// --- قائمة المجالات المسموح بها ---
const ALLOWED_DOMAINS = ['gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com', 'edu.sa', 'med.sa', 'iq.com'];

// --- قاعدة بيانات مستخدمين مؤقتة (للتطوير فقط) ---
const TEMP_USER_DB: User[] = [
  {
    id: 'user-1',
    fullName: 'Dr. Ahmed Khalid',
    email: 'ahmed.khalid@med.sa',
    password: 'SecurePass123!',
    role: 'doctor',
    isVerified: true,
    avatarUrl: '/avatars/doctor.jpg',
    createdAt: new Date().toISOString()
  },
  {
    id: 'user-2',
    fullName: 'Sarah Al-Farsi',
    email: 'sarah.farsi@gmail.com',
    password: 'MyPassword456!',
    role: 'patient',
    isVerified: true,
    avatarUrl: '/avatars/patient.jpg',
    createdAt: new Date().toISOString()
  }
];

// --- فئة التحقق من كلمة المرور ---
function isStrongPassword(password: string): { isValid: boolean; message?: string } {
  if (!password) return { isValid: false, message: 'كلمة المرور مطلوبة' };
  if (password.length < 8) return { isValid: false, message: 'كلمة المرور يجب أن تكون 8 أحرف على الأقل' };
  if (!/[A-Z]/.test(password)) return { isValid: false, message: 'يجب أن تحتوي كلمة المرور على حرف كبير' };
  if (!/[a-z]/.test(password)) return { isValid: false, message: 'يجب أن تحتوي كلمة المرور على حرف صغير' };
  if (!/[0-9]/.test(password)) return { isValid: false, message: 'يجب أن تحتوي كلمة المرور على رقم' };
  if (!/[!@#$%^&*(),.?":{}|<>]/.test(password)) return { isValid: false, message: 'يجب أن تحتوي كلمة المرور على رمز خاص' };

  return { isValid: true };
}

const Auth = () => {
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [activeTab, setActiveTab] = useState('login');
  const [profileImage, setProfileImage] = useState('');
  const [rememberMe, setRememberMe] = useState(false);
  const [emailSuggestions, setEmailSuggestions] = useState<string[]>([]);
  const [isVerifyingEmail, setIsVerifyingEmail] = useState(false);

  const { user, login, register, loading, logout } = useLocalAuth();
  const navigate = useNavigate();
  const { toast } = useToast();

  // Login form state
  const [loginData, setLoginData] = useState({
    email: '',
    password: '',
    rememberMe: false
  });

  // Register form state
  const [registerData, setRegisterData] = useState({
    fullName: '',
    email: '',
    password: '',
    confirmPassword: '',
    role: 'patient' as 'admin' | 'doctor' | 'patient'
  });

  // Reset password state
  const [resetEmail, setResetEmail] = useState('');

  // التحقق من وجود المستخدم المسجل مسبقًا
  useEffect(() => {
    if (user) {
      navigate('/');
    }
  }, [user, navigate]);

  // عرض اقتراحات بريد إلكتروني حسب المجالات المسموح بها
  useEffect(() => {
    if (registerData.email) {
      const domain = registerData.email.split('@')[1];
      if (domain) {
        const suggestions = ALLOWED_DOMAINS.map(d => `${registerData.email.split('@')[0]}@${d}`);
        setEmailSuggestions(suggestions.filter(s => s !== registerData.email));
      } else {
        setEmailSuggestions([]);
      }
    } else {
      setEmailSuggestions([]);
    }
  }, [registerData.email]);

  // التحقق من صحة البريد الإلكتروني (المجال)
  const validateEmail = async (email: string): Promise<{ isValid: boolean; message?: string }> => {
    try {
      const result = await validateEmailDomain(email);
      if (!result.isValid) return result;

      // التحقق من أن البريد ينتهي بمجال مسموح به
      const domain = email.split('@')[1];
      if (!ALLOWED_DOMAINS.includes(domain)) {
        return { isValid: false, message: `البريد الإلكتروني يجب أن يكون من أحد المجالات المسموح بها: ${ALLOWED_DOMAINS.join(', ')}` };
      }

      return { isValid: true };
    } catch (error) {
      return { isValid: false, message: 'خطأ في التحقق من البريد الإلكتروني' };
    }
  };

  // تسجيل الدخول
  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();

    // التحقق من صحة البيانات
    if (!loginData.email || !loginData.password) {
      toast({
        title: "بيانات غير كاملة",
        description: "يرجى إدخال البريد الإلكتروني وكلمة المرور",
        variant: "destructive",
      });
      return;
    }

    try {
      const emailValidation = await validateEmail(loginData.email);
      if (!emailValidation.isValid) {
        toast({
          title: "خطأ في البريد الإلكتروني",
          description: emailValidation.message,
          variant: "destructive",
        });
        return;
      }

      const response = await login(loginData.email, loginData.password, loginData.rememberMe);

      if (response.success) {
        toast({
          title: "تم تسجيل الدخول بنجاح",
          description: `مرحباً بك، ${response.user?.fullName || 'مستخدم'} في منصة صحتي شفاء`,
        });
        navigate('/');
      } else {
        toast({
          title: "فشل تسجيل الدخول",
          description: response.error || "اسم المستخدم أو كلمة المرور غير صحيحة",
          variant: "destructive",
        });
      }
    } catch (error: any) {
      console.error('خطأ في تسجيل الدخول:', error);
      toast({
        title: "خطأ غير متوقع",
        description: "حدث خطأ أثناء محاولة تسجيل الدخول، يرجى المحاولة مرة أخرى",
        variant: "destructive",
      });
    }
  };

  // التسجيل
  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();

    // التحقق من صحة البيانات
    if (!registerData.fullName || !registerData.email || !registerData.password || !registerData.confirmPassword) {
      toast({
        title: "بيانات غير كاملة",
        description: "يرجى إدخال جميع الحقول المطلوبة",
        variant: "destructive",
      });
      return;
    }

    if (registerData.password !== registerData.confirmPassword) {
      toast({
        title: "كلمات المرور غير متطابقة",
        description: "تأكد من تطابق كلمة المرور مع تأكيد كلمة المرور",
        variant: "destructive",
      });
      return;
    }

    const passwordCheck = isStrongPassword(registerData.password);
    if (!passwordCheck.isValid) {
      toast({
        title: "كلمة المرور ضعيفة",
        description: passwordCheck.message,
        variant: "destructive",
      });
      return;
    }

    const emailValidation = await validateEmail(registerData.email);
    if (!emailValidation.isValid) {
      toast({
        title: "بريد إلكتروني غير صالح",
        description: emailValidation.message,
        variant: "destructive",
      });
      return;
    }

    try {
      const response = await register({
        email: registerData.email,
        password: registerData.password,
        fullName: registerData.fullName,
        avatarUrl: profileImage,
        role: registerData.role
      });

      if (response.success) {
        toast({
          title: "تم إنشاء الحساب بنجاح",
          description: `مرحباً بك، ${response.user?.fullName}! تم إنشاء حسابك بنجاح.`,
        });

        // تحديث الحالة
        setActiveTab('login');
        setRegisterData({
          fullName: '',
          email: '',
          password: '',
          confirmPassword: '',
          role: 'patient'
        });
        setProfileImage('');

        // تحويل المستخدم إلى صفحة الرئيسية
        navigate('/');
      } else {
        toast({
          title: "فشل إنشاء الحساب",
          description: response.error || "حدث خطأ أثناء إنشاء الحساب",
          variant: "destructive",
        });
      }
    } catch (error: any) {
      console.error('خطأ في التسجيل:', error);
      toast({
        title: "خطأ غير متوقع",
        description: "حدث خطأ أثناء إنشاء الحساب، يرجى المحاولة مرة أخرى",
        variant: "destructive",
      });
    }
  };

  // إعادة تعيين كلمة المرور
  const handleResetPassword = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!resetEmail) {
      toast({
        title: "بريد إلكتروني مطلوب",
        description: "يرجى إدخال البريد الإلكتروني",
        variant: "destructive",
      });
      return;
    }

    try {
      const emailValidation = await validateEmail(resetEmail);
      if (!emailValidation.isValid) {
        toast({
          title: "بريد إلكتروني غير صالح",
          description: emailValidation.message,
          variant: "destructive",
        });
        return;
      }

      // في الإصدار النهائي، سيتم إرسال رابط إعادة تعيين عبر البريد
      // هنا نقوم بعرض رسالة توضيحية
      toast({
        title: "تم إرسال رابط إعادة التعيين",
        description: "تم إرسال رابط إعادة تعيين كلمة المرور إلى بريدك الإلكتروني.",
        variant: "default",
      });

      // تنظيف الحقل
      setResetEmail('');
    } catch (error: any) {
      toast({
        title: "خطأ في إرسال الرابط",
        description: "حدث خطأ أثناء محاولة إرسال رابط إعادة التعيين",
        variant: "destructive",
      });
    }
  };

  // التحقق من البريد الإلكتروني (مهم لتأكيد الحساب)
  const verifyEmail = async (email: string) => {
    setIsVerifyingEmail(true);
    try {
      // في الإصدار النهائي، يتم إرسال رمز تحقق عبر البريد
      // هنا نفترض أن التحقق ناجح
      setTimeout(() => {
        toast({
          title: "تم التحقق من البريد الإلكتروني",
          description: "تم التحقق من بريدك الإلكتروني بنجاح!",
          variant: "success",
        });
        setIsVerifyingEmail(false);
      }, 1500);
    } catch (error) {
      toast({
        title: "فشل التحقق من البريد الإلكتروني",
        description: "لم يتم التحقق من البريد الإلكتروني، يرجى المحاولة مرة أخرى",
        variant: "destructive",
      });
      setIsVerifyingEmail(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-medical-blue to-medical-teal flex items-center justify-center p-4">
      {/* Back to Home */}
      <div className="mb-6">
        <Link 
          to="/" 
          className="flex items-center text-white hover:text-blue-100 transition-colors"
        >
          <ArrowRight className="h-4 w-4 ml-2" />
          العودة للرئيسية
        </Link>
      </div>

      <Card className="w-full max-w-md shadow-xl border-0">
        <CardHeader className="text-center">
          <CardTitle className="text-2xl font-bold text-gray-800">منصة صحتي شفاء</CardTitle>
          <CardDescription>منصة التحليلات الطبية المتقدمة</CardDescription>
        </CardHeader>

        <CardContent>
          <Tabs value={activeTab} onValueChange={setActiveTab}>
            <TabsList className="grid w-full grid-cols-3 mb-6">
              <TabsTrigger value="login" className="data-[state=active]:bg-medical-blue data-[state=active]:text-white">تسجيل الدخول</TabsTrigger>
              <TabsTrigger value="register" className="data-[state=active]:bg-medical-green data-[state=active]:text-white">حساب جديد</TabsTrigger>
              <TabsTrigger value="reset" className="data-[state=active]:bg-medical-purple data-[state=active]:text-white">نسيت كلمة المرور</TabsTrigger>
            </TabsList>

            {/* Tab: Login */}
            <TabsContent value="login">
              <form onSubmit={handleLogin} className="space-y-4">
                <div className="space-y-2">
                  <Label htmlFor="email-login">البريد الإلكتروني</Label>
                  <div className="relative">
                    <Input
                      id="email-login"
                      type="email"
                      value={loginData.email}
                      onChange={(e) => setLoginData({...loginData, email: e.target.value})}
                      placeholder="أدخل بريدك الإلكتروني"
                      className="pr-10"
                      required
                      disabled={loading}
                    />
                    <Mail className="absolute right-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                  </div>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="password-login">كلمة المرور</Label>
                  <div className="relative">
                    <Input
                      id="password-login"
                      type={showPassword ? "text" : "password"}
                      value={loginData.password}
                      onChange={(e) => setLoginData({...loginData, password: e.target.value})}
                      placeholder="أدخل كلمة المرور"
                      className="pr-10 pl-10"
                      required
                      disabled={loading}
                    />
                    <Lock className="absolute right-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                    <button
                      type="button"
                      onClick={() => setShowPassword(!showPassword)}
                      className="absolute left-3 top-1/2 transform -translate-y-1/2"
                      disabled={loading}
                    >
                      {showPassword ? <EyeOff className="h-4 w-4 text-gray-400" /> : <Eye className="h-4 w-4 text-gray-400" />}
                    </button>
                  </div>
                </div>

                <div className="flex items-center space-x-2">
                  <input
                    id="remember-me"
                    type="checkbox"
                    checked={loginData.rememberMe}
                    onChange={(e) => setLoginData({...loginData, rememberMe: e.target.checked})}
                    className="h-4 w-4 text-medical-blue border-gray-300 rounded focus:ring-medical-blue"
                  />
                  <Label htmlFor="remember-me" className="text-sm text-gray-600">
                    تذكرني
                  </Label>
                </div>

                <Button 
                  type="submit" 
                  className="w-full bg-medical-blue hover:bg-blue-600"
                  disabled={loading}
                >
                  {loading ? "جاري التحقق..." : "تسجيل الدخول"}
                </Button>
              </form>
            </TabsContent>

            {/* Tab: Register */}
            <TabsContent value="register">
              <form onSubmit={handleRegister} className="space-y-4">
                {/* Allowed Domains Info */}
                <AllowedDomainsInfo />

                {/* Profile Image Upload */}
                <div className="text-center">
                  <Label className="text-sm font-medium">صورة الملف الشخصي (اختيارية)</Label>
                  <div className="mt-2">
                    <ProfileImageUpload
                      currentImageUrl={profileImage}
                      onImageUpdate={setProfileImage}
                    />
                  </div>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="fullName-register">الاسم الكامل</Label>
                  <div className="relative">
                    <Input
                      id="fullName-register"
                      type="text"
                      value={registerData.fullName}
                      onChange={(e) => setRegisterData({...registerData, fullName: e.target.value})}
                      placeholder="أدخل اسمك الكامل"
                      className="pr-10"
                      required
                      disabled={loading}
                    />
                    <User className="absolute right-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                  </div>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="email-register">البريد الإلكتروني</Label>
                  <div className="relative">
                    <Input
                      id="email-register"
                      type="email"
                      value={registerData.email}
                      onChange={(e) => setRegisterData({...registerData, email: e.target.value})}
                      placeholder="أدخل بريدك الإلكتروني"
                      className="pr-10"
                      required
                      disabled={loading}
                    />
                    <Mail className="absolute right-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                  </div>
                  {/* Email Suggestions */}
                  {emailSuggestions.length > 0 && (
                    <div className="mt-2 space-y-1">
                      <p className="text-xs text-gray-500">اقتراحات:</p>
                      {emailSuggestions.map((suggestion, index) => (
                        <button
                          key={index}
                          type="button"
                          onClick={() => setRegisterData({...registerData, email: suggestion})}
                          className="text-sm text-blue-600 hover:underline"
                        >
                          {suggestion}
                        </button>
                      ))}
                    </div>
                  )}
                </div>

                <div className="space-y-2">
                  <Label htmlFor="role-register">الدور</Label>
                  <select
                    id="role-register"
                    value={registerData.role}
                    onChange={(e) => setRegisterData({...registerData, role: e.target.value as 'admin' | 'doctor' | 'patient'})}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-medical-blue"
                    disabled={loading}
                  >
                    <option value="patient">مريض</option>
                    <option value="doctor">طبيب</option>
                    <option value="admin">مدير</option>
                  </select>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="password-register">كلمة المرور</Label>
                  <div className="relative">
                    <Input
                      id="password-register"
                      type={showPassword ? "text" : "password"}
                      value={registerData.password}
                      onChange={(e) => setRegisterData({...registerData, password: e.target.value})}
                      placeholder="أدخل كلمة المرور (8 أحرف على الأقل)"
                      className="pr-10 pl-10"
                      required
                      disabled={loading}
                    />
                    <Lock className="absolute right-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                    <button
                      type="button"
                      onClick={() => setShowPassword(!showPassword)}
                      className="absolute left-3 top-1/2 transform -translate-y-1/2"
                      disabled={loading}
                    >
                      {showPassword ? <EyeOff className="h-4 w-4 text-gray-400" /> : <Eye className="h-4 w-4 text-gray-400" />}
                    </button>
                  </div>
                  {/* Password Strength Indicator */}
                  <div className="flex items-center mt-1 space-x-1 text-xs">
                    <span className={`inline-block w-2 h-2 rounded-full ${isStrongPassword(registerData.password).isValid ? 'bg-green-500' : 'bg-red-500'}`} />
                    <span className={isStrongPassword(registerData.password).isValid ? 'text-green-600' : 'text-red-600'}>
                      {isStrongPassword(registerData.password).isValid ? 'قوية' : 'ضعيفة'}
                    </span>
                  </div>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="confirm-password-register">تأكيد كلمة المرور</Label>
                  <div className="relative">
                    <Input
                      id="confirm-password-register"
                      type={showConfirmPassword ? "text" : "password"}
                      value={registerData.confirmPassword}
                      onChange={(e) => setRegisterData({...registerData, confirmPassword: e.target.value})}
                      placeholder="أعد إدخال كلمة المرور"
                      className="pr-10 pl-10"
                      required
                      disabled={loading}
                    />
                    <Lock className="absolute right-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                    <button
                      type="button"
                      onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                      className="absolute left-3 top-1/2 transform -translate-y-1/2"
                      disabled={loading}
                    >
                      {showConfirmPassword ? <EyeOff className="h-4 w-4 text-gray-400" /> : <Eye className="h-4 w-4 text-gray-400" />}
                    </button>
                  </div>
                </div>

                <Button 
                  type="submit" 
                  className="w-full bg-medical-green hover:bg-green-600"
                  disabled={loading}
                >
                  {loading ? "جاري إنشاء الحساب..." : "إنشاء حساب جديد"}
                </Button>
              </form>
            </TabsContent>

            {/* Tab: Reset Password */}
            <TabsContent value="reset">
              <form onSubmit={handleResetPassword} className="space-y-4">
                <div className="space-y-2">
                  <Label htmlFor="reset-email">البريد الإلكتروني</Label>
                  <div className="relative">
                    <Input
                      id="reset-email"
                      type="email"
                      value={resetEmail}
                      onChange={(e) => setResetEmail(e.target.value)}
                      placeholder="أدخل بريدك الإلكتروني"
                      className="pr-10"
                      required
                      disabled={loading}
                    />
                    <Mail className="absolute right-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                  </div>
                </div>

                <p className="text-sm text-gray-600">
                  سنرسل لك رابط إعادة تعيين كلمة المرور على بريدك الإلكتروني.
                  <br />
                  <span className="font-medium">ملاحظة: هذه الميزة متاحة فقط للمستخدمين المسجلين.</span>
                </p>

                <Button 
                  type="submit" 
                  className="w-full bg-medical-purple hover:bg-purple-600"
                  disabled={loading}
                >
                  {loading ? "جاري الإرسال..." : "إرسال رابط إعادة التعيين"}
                </Button>
              </form>
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>
    </div>
  );
};

export default Auth;