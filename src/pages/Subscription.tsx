
import React, { useState } from 'react';
import { Check, CreditCard, Star, Zap, Crown } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import Footer from '@/components/Layout/Footer';
import PaymentMethodForm from '@/components/Payment/PaymentMethodForm';
import { useLocalAuth } from '@/hooks/useLocalAuth';
import { useToast } from '@/hooks/use-toast';

const subscriptionPlans = [
  {
    id: 'basic',
    name: 'الخطة الأساسية',
    price: 750000 ,
    currency: ' دينار ',
    period: 'شهرياً',
    description: 'مثالية للاستخدام الشخصي والتحاليل الأساسية',
    icon: <Zap className="h-6 w-6" />,
    color: 'bg-medical-blue',
    features: [
      'تحليل الدم الأساسي',
      'تحليل البول',
      'تقرير شهري مبسط',
      'دعم عبر البريد الإلكتروني',
      'حفظ النتائج لمدة3 أشهر'
    ]
  },
  {
    id: 'premium',
    name: 'الخطة المتقدمة',
    price: 125000,
    currency: 'دينار',
    period: 'شهرياً',
    description: 'للمستخدمين المتقدمين مع ميزات إضافية',
    icon: <Star className="h-6 w-6" />,
    color: 'bg-medical-green',
    popular: true,
    features: [
      'جميع ميزات الخطة الأساسية',
      'تحليل الأنسجة المتقدم',
      'استشارة طبية شهرية',
      'تقارير مفصلة ومخصصة',
      'دعم هاتفي على مدار الساعة',
      'حفظ النتائج لمدة سنة كاملة',
      'تنبيهات ذكية للفحوصات'
    ]
  },
  {
    id: 'enterprise',
    name: 'خطة المؤسسات',
    price: 175000,
    currency: 'دينار',
    period: 'شهرياً',
    description: 'للمؤسسات والعيادات الطبية',
    icon: <Crown className="h-6 w-6" />,
    color: 'bg-medical-purple',
    features: [
      'جميع ميزات الخطة المتقدمة',
      'تحاليل غير محدودة',
      'تقارير للفرق الطبية',
      'واجهة برمجة التطبيقات API',
      'مدير حساب مخصص',
      'تدريب الفريق الطبي',
      'تكامل مع الأنظمة الطبية',
      'حفظ النتائج بشكل دائم'
    ]
  }
];

const Subscription = () => {
  const [selectedPlan, setSelectedPlan] = useState<string | null>(null);
  const [showPaymentForm, setShowPaymentForm] = useState(false);
  const { user } = useLocalAuth();
  const { toast } = useToast();

  const handleSelectPlan = (planId: string) => {
    if (!user) {
      toast({
        title: "يرجى تسجيل الدخول",
        description: "يجب تسجيل الدخول أولاً للاشتراك في الخطة",
        variant: "destructive",
      });
      return;
    }
    setSelectedPlan(planId);
    setShowPaymentForm(true);
  };

  const handlePaymentSuccess = () => {
    setShowPaymentForm(false);
    setSelectedPlan(null);
    toast({
      title: "تم الاشتراك بنجاح",
      description: "مرحباً بك في منصة صحتي شفاء!",
    });
  };

  return (
    <div className="min-h-screen flex flex-col bg-gray-50">
      <main className="flex-grow">
        {/* Hero Section */}
        <section className="bg-gradient-to-r from-medical-blue to-medical-teal py-16">
          <div className="container mx-auto px-4 text-center text-white">
            <h1 className="text-4xl md:text-5xl font-bold mb-4">
              اختر الخطة المناسبة لك
            </h1>
            <p className="text-xl opacity-90 max-w-2xl mx-auto">
              خطط اشتراك مرنة تناسب جميع احتياجاتك الطبية مع أفضل الأسعار
            </p>
          </div>
        </section>

        {/* Pricing Cards */}
        <section className="py-16">
          <div className="container mx-auto px-4">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 max-w-6xl mx-auto">
              {subscriptionPlans.map((plan) => (
                <Card 
                  key={plan.id} 
                  className={`relative ${plan.popular ? 'ring-2 ring-medical-green shadow-xl scale-105' : ''}`}
                >
                  {plan.popular && (
                    <Badge className="absolute -top-3 left-1/2 transform -translate-x-1/2 bg-medical-green">
                      الأكثر شعبية
                    </Badge>
                  )}
                  
                  <CardHeader className="text-center">
                    <div className={`w-16 h-16 ${plan.color} rounded-full flex items-center justify-center text-white mx-auto mb-4`}>
                      {plan.icon}
                    </div>
                    <CardTitle className="text-2xl">{plan.name}</CardTitle>
                    <CardDescription className="text-sm">{plan.description}</CardDescription>
                    <div className="mt-4">
                      <span className="text-4xl font-bold">{plan.price}</span>
                      <span className="text-gray-600 mr-2">{plan.currency}</span>
                      <span className="text-sm text-gray-500">/{plan.period}</span>
                    </div>
                  </CardHeader>
                  
                  <CardContent className="space-y-4">
                    <ul className="space-y-3">
                      {plan.features.map((feature, index) => (
                        <li key={index} className="flex items-center text-sm">
                          <Check className="h-4 w-4 text-medical-green ml-2 flex-shrink-0" />
                          <span>{feature}</span>
                        </li>
                      ))}
                    </ul>
                    
                    <Button 
                      className={`w-full ${plan.color} hover:opacity-90`}
                      onClick={() => handleSelectPlan(plan.id)}
                    >
                      <CreditCard className="h-4 w-4 ml-2" />
                      اختر هذه الخطة
                    </Button>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        </section>

        {/* Payment Form Modal */}
        {showPaymentForm && selectedPlan && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
            <div className="bg-white rounded-lg max-w-md w-full max-h-[90vh] overflow-y-auto">
              <PaymentMethodForm
                selectedPlan={subscriptionPlans.find(p => p.id === selectedPlan)!}
                onSuccess={handlePaymentSuccess}
                onCancel={() => setShowPaymentForm(false)}
              />
            </div>
          </div>
        )}
      </main>
      
      <Footer />
    </div>
  );
};

export default Subscription;
