
import React, { useState, useEffect } from 'react';
import { CreditCard, Plus, Trash2, Check, Edit } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import Footer from '@/components/Layout/Footer';
import PaymentMethodForm from '@/components/Payment/PaymentMethodForm';
import { useLocalAuth } from '@/hooks/useLocalAuth';
import { useToast } from '@/hooks/use-toast';

interface PaymentMethod {
  id: string;
  cardType: string;
  lastFour: string;
  expiryMonth: number;
  expiryYear: number;
  cardholderName: string;
  isDefault: boolean;
}

const PaymentMethods = () => {
  const [paymentMethods, setPaymentMethods] = useState<PaymentMethod[]>([
    {
      id: '1',
      cardType: 'visa',
      lastFour: '4242',
      expiryMonth: 12,
      expiryYear: 2025,
      cardholderName: 'أحمد محمد',
      isDefault: true
    },
    {
      id: '2',
      cardType: 'mastercard',
      lastFour: '5555',
      expiryMonth: 8,
      expiryYear: 2026,
      cardholderName: 'أحمد محمد',
      isDefault: false
    }
  ]);
  const [showAddForm, setShowAddForm] = useState(false);
  const { user } = useLocalAuth();
  const { toast } = useToast();

  const getCardTypeIcon = (cardType: string) => {
    const icons = {
      visa: '💳',
      mastercard: '💳',
      amex: '💳',
      discover: '💳',
      troy: '💳',
      unionpay: '💳'
    };
    return icons[cardType as keyof typeof icons] || '💳';
  };

  const getCardTypeName = (cardType: string) => {
    const names = {
      visa: 'Visa',
      mastercard: 'MasterCard',
      amex: 'American Express',
      discover: 'Discover',
      troy: 'Troy',
      unionpay: 'UnionPay'
    };
    return names[cardType as keyof typeof names] || cardType;
  };

  const handleSetDefault = (methodId: string) => {
    setPaymentMethods(prev =>
      prev.map(method => ({
        ...method,
        isDefault: method.id === methodId
      }))
    );
    toast({
      title: "تم التحديث",
      description: "تم تعيين البطاقة كوسيلة دفع افتراضية",
    });
  };

  const handleDelete = (methodId: string) => {
    const method = paymentMethods.find(m => m.id === methodId);
    if (method?.isDefault && paymentMethods.length > 1) {
      toast({
        title: "لا يمكن الحذف",
        description: "لا يمكن حذف وسيلة الدفع الافتراضية. قم بتعيين بطاقة أخرى كافتراضية أولاً.",
        variant: "destructive",
      });
      return;
    }

    setPaymentMethods(prev => prev.filter(method => method.id !== methodId));
    toast({
      title: "تم الحذف",
      description: "تم حذف وسيلة الدفع بنجاح",
    });
  };

  const handleAddSuccess = () => {
    setShowAddForm(false);
    toast({
      title: "تم إضافة البطاقة",
      description: "تم إضافة وسيلة دفع جديدة بنجاح",
    });
  };

  return (
    <div className="min-h-screen flex flex-col bg-gray-50">
      <main className="flex-grow">
        <div className="container mx-auto px-4 py-8">
          <div className="max-w-4xl mx-auto">
            {/* Header */}
            <div className="mb-8">
              <h1 className="text-3xl font-bold mb-2">وسائل الدفع</h1>
              <p className="text-gray-600">إدارة بطاقاتك وطرق الدفع المختلفة</p>
            </div>

            {/* Payment Methods Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-6">
              {paymentMethods.map((method) => (
                <Card key={method.id} className="relative">
                  {method.isDefault && (
                    <Badge className="absolute -top-2 -right-2 bg-medical-green">
                      الافتراضية
                    </Badge>
                  )}
                  
                  <CardHeader className="pb-4">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <span className="text-2xl">{getCardTypeIcon(method.cardType)}</span>
                        <div>
                          <CardTitle className="text-lg">{getCardTypeName(method.cardType)}</CardTitle>
                          <CardDescription>•••• •••• •••• {method.lastFour}</CardDescription>
                        </div>
                      </div>
                    </div>
                  </CardHeader>
                  
                  <CardContent>
                    <div className="space-y-3">
                      <div>
                        <p className="text-sm text-gray-600">حامل البطاقة</p>
                        <p className="font-medium">{method.cardholderName}</p>
                      </div>
                      
                      <div>
                        <p className="text-sm text-gray-600">تاريخ الانتهاء</p>
                        <p className="font-medium">
                          {method.expiryMonth.toString().padStart(2, '0')}/{method.expiryYear}
                        </p>
                      </div>
                      
                      <div className="flex gap-2 pt-2">
                        {!method.isDefault && (
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => handleSetDefault(method.id)}
                            className="flex-1"
                          >
                            <Check className="h-4 w-4 ml-1" />
                            جعلها افتراضية
                          </Button>
                        )}
                        
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => handleDelete(method.id)}
                          className="text-red-600 hover:text-red-700 hover:bg-red-50"
                        >
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}

              {/* Add New Card */}
              <Card className="border-2 border-dashed border-gray-300 hover:border-medical-blue transition-colors cursor-pointer">
                <CardContent 
                  className="flex flex-col items-center justify-center h-full min-h-[200px] text-center"
                  onClick={() => setShowAddForm(true)}
                >
                  <div className="w-16 h-16 rounded-full bg-medical-blue/10 flex items-center justify-center mb-4">
                    <Plus className="h-8 w-8 text-medical-blue" />
                  </div>
                  <h3 className="font-semibold mb-2">إضافة بطاقة جديدة</h3>
                  <p className="text-sm text-gray-600">
                    أضف وسيلة دفع جديدة لحسابك
                  </p>
                </CardContent>
              </Card>
            </div>

            {/* Security Notice */}
            <Card className="bg-blue-50 border-blue-200">
              <CardContent className="pt-6">
                <div className="flex items-start gap-3">
                  <CreditCard className="h-5 w-5 text-blue-600 mt-0.5" />
                  <div>
                    <h3 className="font-semibold text-blue-900 mb-2">أمان معلوماتك مضمون</h3>
                    <p className="text-sm text-blue-800">
                      نحن نستخدم أحدث تقنيات التشفير لحماية معلومات بطاقاتك. 
                      لا نقوم بحفظ أرقام البطاقات الكاملة أو معلومات الأمان (CVV) على خوادمنا.
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>

        {/* Add Payment Method Modal */}
        {showAddForm && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
            <div className="bg-white rounded-lg max-w-md w-full max-h-[90vh] overflow-y-auto">
              <PaymentMethodForm
                selectedPlan={{
                  id: 'add-method',
                  name: 'إضافة وسيلة دفع',
                  price: 0,
                  currency: 'ريال',
                  period: ''
                }}
                onSuccess={handleAddSuccess}
                onCancel={() => setShowAddForm(false)}
              />
            </div>
          </div>
        )}
      </main>
      
      <Footer />
    </div>
  );
};

export default PaymentMethods;
