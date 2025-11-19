
import React, { useState } from 'react';
import { CreditCard, Lock, Calendar, User, Building2 } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Badge } from '@/components/ui/badge';
import { useToast } from '@/hooks/use-toast';

interface PaymentMethodFormProps {
  selectedPlan: {
    id: string;
    name: string;
    price: number;
    currency: string;
    period: string;
  };
  onSuccess: () => void;
  onCancel: () => void;
}

// Card type detection based on card number
const detectCardType = (cardNumber: string): string => {
  const number = cardNumber.replace(/\s/g, '');
  
  if (/^4/.test(number)) return 'visa';
  if (/^5[1-5]/.test(number) || /^2[2-7]/.test(number)) return 'mastercard';
  if (/^3[47]/.test(number)) return 'amex';
  if (/^6(?:011|5)/.test(number)) return 'discover';
  if (/^9792/.test(number)) return 'troy'; // Troy card (Turkey/MENA)
  if (/^62/.test(number)) return 'unionpay';
  
  return 'unknown';
};

const getCardTypeIcon = (cardType: string) => {
  const icons = {
    visa: '💳',
    mastercard: '💳',
    amex: '💳',
    discover: '💳',
    troy: '💳',
    unionpay: '💳',
    unknown: '💳'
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
    unionpay: 'UnionPay',
    unknown: 'غير محدد'
  };
  return names[cardType as keyof typeof names] || 'غير محدد';
};

const PaymentMethodForm = ({ selectedPlan, onSuccess, onCancel }: PaymentMethodFormProps) => {
  const [formData, setFormData] = useState({
    cardNumber: '',
    cardName: '',
    expiryDate: '',
    cvv: '',
    billingAddress: {
      street: '',
      city: '',
      state: '',
      postalCode: '',
      country: 'IQ'
    }
  });
  const [isProcessing, setIsProcessing] = useState(false);
  const { toast } = useToast();

  const cardType = detectCardType(formData.cardNumber);

  const formatCardNumber = (value: string) => {
    const number = value.replace(/\s/g, '');
    const formatted = number.replace(/(.{4})/g, '$1 ');
    return formatted.trim().substring(0, 19);
  };

  const handleCardNumberChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const formatted = formatCardNumber(e.target.value);
    setFormData(prev => ({ ...prev, cardNumber: formatted }));
  };

  const handleInputChange = (field: string) => (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData(prev => ({ ...prev, [field]: e.target.value }));
  };

  const handleBillingChange = (field: string) => (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData(prev => ({
      ...prev,
      billingAddress: { ...prev.billingAddress, [field]: e.target.value }
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsProcessing(true);

    try {
      // Simulate payment processing
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      toast({
        title: "تم الدفع بنجاح",
        description: `تم تفعيل اشتراكك في ${selectedPlan.name}`,
      });
      
      onSuccess();
    } catch (error) {
      toast({
        title: "فشل في عملية الدفع",
        description: "حدث خطأ أثناء معالجة الدفع. يرجى المحاولة مرة أخرى.",
        variant: "destructive",
      });
    } finally {
      setIsProcessing(false);
    }
  };

  const currentYear = new Date().getFullYear();
  const years = Array.from({ length: 10 }, (_, i) => currentYear + i);
  const months = Array.from({ length: 12 }, (_, i) => i + 1);

  return (
    <Card className="w-full">
      <CardHeader className="text-center">
        <CardTitle className="flex items-center justify-center gap-2">
          <Lock className="h-5 w-5 text-medical-green" />
          دفع آمن ومحمي
        </CardTitle>
        <CardDescription>
          الاشتراك في {selectedPlan.name} - {selectedPlan.price} {selectedPlan.currency} {selectedPlan.period}
        </CardDescription>
      </CardHeader>

      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Card Information */}
          <div className="space-y-4">
            <h3 className="font-semibold flex items-center gap-2">
              <CreditCard className="h-4 w-4" />
              معلومات البطاقة
            </h3>
            
            {/* Card Number with Type Detection */}
            <div className="space-y-2">
              <Label htmlFor="cardNumber">رقم البطاقة</Label>
              <div className="relative">
                <Input
                  id="cardNumber"
                  value={formData.cardNumber}
                  onChange={handleCardNumberChange}
                  placeholder="1234 5678 9012 3456"
                  className="pr-20"
                  required
                />
                <div className="absolute left-3 top-1/2 transform -translate-y-1/2 flex items-center gap-2">
                  <span className="text-lg">{getCardTypeIcon(cardType)}</span>
                  {cardType !== 'unknown' && (
                    <Badge variant="secondary" className="text-xs">
                      {getCardTypeName(cardType)}
                    </Badge>
                  )}
                </div>
              </div>
            </div>

            {/* Cardholder Name */}
            <div className="space-y-2">
              <Label htmlFor="cardholderName">اسم حامل البطاقة</Label>
              <div className="relative">
                <Input
                  id="cardholderName"
                  value={formData.cardholderName}
                  onChange={handleInputChange('cardholderName')}
                  placeholder="الاسم كما هو مكتوب على البطاقة"
                  required
                />
                <User className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
              </div>
            </div>

            {/* Expiry and CVV */}
            <div className="grid grid-cols-3 gap-4">
              <div className="space-y-2">
                <Label>الشهر</Label>
                <Select value={formData.expiryMonth} onValueChange={(value) => setFormData(prev => ({ ...prev, expiryMonth: value }))}>
                  <SelectTrigger>
                    <SelectValue placeholder="الشهر" />
                  </SelectTrigger>
                  <SelectContent>
                    {months.map(month => (
                      <SelectItem key={month} value={month.toString().padStart(2, '0')}>
                        {month.toString().padStart(2, '0')}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              
              <div className="space-y-2">
                <Label>السنة</Label>
                <Select value={formData.expiryYear} onValueChange={(value) => setFormData(prev => ({ ...prev, expiryYear: value }))}>
                  <SelectTrigger>
                    <SelectValue placeholder="السنة" />
                  </SelectTrigger>
                  <SelectContent>
                    {years.map(year => (
                      <SelectItem key={year} value={year.toString()}>
                        {year}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              
              <div className="space-y-2">
                <Label htmlFor="cvv">CVV</Label>
                <Input
                  id="cvv"
                  value={formData.cvv}
                  onChange={handleInputChange('cvv')}
                  placeholder="123"
                  maxLength={4}
                  required
                />
              </div>
            </div>
          </div>

          {/* Billing Address */}
          <div className="space-y-4">
            <h3 className="font-semibold flex items-center gap-2">
              <Building2 className="h-4 w-4" />
              عنوان الفوترة
            </h3>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="street">الشارع</Label>
                <Input
                  id="street"
                  value={formData.billingAddress.street}
                  onChange={handleBillingChange('street')}
                  placeholder="رقم المبنى والشارع"
                  required
                />
              </div>
              
              <div className="space-y-2">
                <Label htmlFor="city">المدينة</Label>
                <Input
                  id="city"
                  value={formData.billingAddress.city}
                  onChange={handleBillingChange('city')}
                  placeholder="الديوانية"
                  required
                />
              </div>
              
              <div className="space-y-2">
                <Label htmlFor="state">المنطقة</Label>
                <Input
                  id="state"
                  value={formData.billingAddress.state}
                  onChange={handleBillingChange('state')}
                  placeholder="محافظة الديوانية"
                  required
                />
              </div>
              
              <div className="space-y-2">
                <Label htmlFor="postalCode">الرمز البريدي</Label>
                <Input
                  id="postalCode"
                  value={formData.billingAddress.postalCode}
                  onChange={handleBillingChange('postalCode')}
                  placeholder="31001"
                  required
                />
              </div>
            </div>
          </div>

          {/* Security Notice */}
          <div className="bg-green-50 border border-green-200 rounded-lg p-4">
            <div className="flex items-center gap-2 text-green-800">
              <Lock className="h-4 w-4" />
              <span className="text-sm font-medium">معلوماتك محمية بأعلى معايير الأمان</span>
            </div>
            <p className="text-xs text-green-600 mt-1">
              نستخدم تشفير SSL 256-bit لحماية معلومات بطاقتك الائتمانية
            </p>
          </div>

          {/* Action Buttons */}
          <div className="flex gap-3">
            <Button
              type="button"
              variant="outline"
              className="flex-1"
              onClick={onCancel}
              disabled={isProcessing}
            >
              إلغاء
            </Button>
            <Button
              type="submit"
              className="flex-1 bg-medical-green hover:bg-green-600"
              disabled={isProcessing}
            >
              {isProcessing ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white ml-2"></div>
                  جاري المعالجة...
                </>
              ) : (
                <>
                  <Lock className="h-4 w-4 ml-2" />
                  تأكيد الدفع - {selectedPlan.price} {selectedPlan.currency}
                </>
              )}
            </Button>
          </div>
        </form>
      </CardContent>
    </Card>
  );
};

export default PaymentMethodForm;
