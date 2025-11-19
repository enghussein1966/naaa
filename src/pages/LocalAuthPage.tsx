import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Eye, EyeOff, Mail, Lock, User, ArrowRight } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { useToast } from '@/hooks/use-toast';
import { useLocalAuth } from '@/hooks/useLocalAuth';
import { validateEmailDomain } from '@/utils/emailDomainValidation';

const LocalAuthPage = () => {
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [activeTab, setActiveTab] = useState('login');
  const { user, login, register, loading } = useLocalAuth();
  const navigate = useNavigate();
  const { toast } = useToast();

  // Login form state
  const [loginData, setLoginData] = useState({
    email: '',
    password: ''
  });

  // Register form state
  const [registerData, setRegisterData] = useState({
    fullName: '',
    email: '',
    password: '',
    confirmPassword: ''
  });

  // Redirect if already authenticated
  useEffect(() => {
    if (user) {
      navigate('/');
    }
  }, [user, navigate]);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();

    try {
      console.log('محاولة تسجيل الدخول:', loginData.email);
      
      // التحقق من صحة البريد الإلكتروني
      const emailValidation = await validateEmailDomain(loginData.email);
      if (!emailValidation.isValid) {
        toast({
          title: "خطأ في البيانات",
          description: emailValidation.message,
          variant: "destructive",
        });
        return;
      }

      // تسجيل الدخول باستخدام النظام المحلي
      const response = await login(loginData.email, loginData.password);

      if (response.success) {
        toast({
          title: "تم تسجيل الدخول بنجاح",
          description: "مرحباً بك في منصة صحتي شفاء",
        });
        navigate('/');
      } else {
        toast({
          title: "خطأ في تسجيل الدخول",
          description: response.error || "حدث خطأ غير متوقع",
          variant: "destructive",
        });
      }
    } catch (error: any) {
      console.error('خطأ غير متوقع في تسجيل الدخول:', error);
      toast({
        title: "خطأ غير متوقع",
        description: "حدث خطأ غير متوقع، يرجى المحاولة مرة أخرى",
        variant: "destructive",
      });
    }
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();

    try {
      console.log('بدء عملية التسجيل...');
      
      // التحقق من صحة البريد الإلكتروني
      const emailValidation = await validateEmailDomain(registerData.email);
      if (!emailValidation.isValid) {
        toast({
          title: "خطأ في البيانات",
          description: emailValidation.message,
          variant: "destructive",
        });
        return;
      }

      // التحقق من تطابق كلمات المرور
      if (registerData.password !== registerData.confirmPassword) {
        toast({
          title: "خطأ في البيانات",
          description: "كلمتا المرور غير متطابقتان",
          variant: "destructive",
        });
        return;
      }

      // التحقق من طول كلمة المرور
      if (registerData.password.length < 6) {
        toast({
          title: "خطأ في البيانات",
          description: "كلمة المرور يجب أن تكون 6 أحرف على الأقل",
          variant: "destructive",
        });
        return;
      }

      // إنشاء الحساب باستخدام النظام المحلي
      const response = await register({
        email: registerData.email,
        password: registerData.password,
        fullName: registerData.fullName
      });

      if (response.success) {
        toast({
          title: "تم إنشاء الحساب بنجاح",
          description: "مرحباً بك في منصة صحتي شفاء",
        });
        
        // تنظيف النموذج
        setActiveTab('login');
        setRegisterData({
          fullName: '',
          email: '',
          password: '',
          confirmPassword: ''
        });
        
        navigate('/');
      } else {
        toast({
          title: "خطأ في إنشاء الحساب",
          description: response.error || "حدث خطأ غير متوقع",
          variant: "destructive",
        });
      }
    } catch (error: any) {
      console.error('خطأ غير متوقع في التسجيل:', error);
      toast({
        title: "خطأ غير متوقع",
        description: "حدث خطأ غير متوقع أثناء إنشاء الحساب. يرجى المحاولة مرة أخرى",
        variant: "destructive",
      });
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-medical-blue to-medical-teal flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        {/* Back to Home Link */}
        <div className="mb-6">
          <Link 
            to="/" 
            className="flex items-center text-white hover:text-blue-100 transition-colors"
          >
            <ArrowRight className="h-4 w-4 ml-2" />
            العودة للرئيسية
          </Link>
        </div>

        <Card className="shadow-xl border-0">
          <CardHeader className="text-center">
            <CardTitle className="text-2xl font-bold text-gray-800">منصة صحتي شفاء</CardTitle>
            <CardDescription>نظام محلي - لا يحتاج اتصال بالإنترنت</CardDescription>
          </CardHeader>

          <CardContent>
            <Tabs value={activeTab} onValueChange={setActiveTab}>
              <TabsList className="grid w-full grid-cols-2">
                <TabsTrigger value="login">تسجيل الدخول</TabsTrigger>
                <TabsTrigger value="register">حساب جديد</TabsTrigger>
              </TabsList>

              {/* Login Tab */}
              <TabsContent value="login">
                <form onSubmit={handleLogin} className="space-y-4">
                  <div className="space-y-2">
                    <Label htmlFor="email">البريد الإلكتروني</Label>
                    <div className="relative">
                      <Input
                        id="email"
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
                    <Label htmlFor="password">كلمة المرور</Label>
                    <div className="relative">
                      <Input
                        id="password"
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

                  <Button 
                    type="submit" 
                    className="w-full bg-medical-blue hover:bg-blue-600"
                    disabled={loading}
                  >
                    {loading ? "جاري التحقق..." : "تسجيل الدخول"}
                  </Button>
                </form>
              </TabsContent>

              {/* Register Tab */}
              <TabsContent value="register">
                <form onSubmit={handleRegister} className="space-y-4">
                  <div className="space-y-2">
                    <Label htmlFor="fullName">الاسم الكامل</Label>
                    <div className="relative">
                      <Input
                        id="fullName"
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
                    <Label htmlFor="registerEmail">البريد الإلكتروني</Label>
                    <div className="relative">
                      <Input
                        id="registerEmail"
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
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="registerPassword">كلمة المرور</Label>
                    <div className="relative">
                      <Input
                        id="registerPassword"
                        type={showPassword ? "text" : "password"}
                        value={registerData.password}
                        onChange={(e) => setRegisterData({...registerData, password: e.target.value})}
                        placeholder="أدخل كلمة المرور (6 أحرف على الأقل)"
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

                  <div className="space-y-2">
                    <Label htmlFor="confirmPassword">تأكيد كلمة المرور</Label>
                    <div className="relative">
                      <Input
                        id="confirmPassword"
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
            </Tabs>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default LocalAuthPage;
