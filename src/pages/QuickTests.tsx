
import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { 
  Zap, 
  Clock, 
  CheckCircle, 
  AlertCircle,
  FlaskConical,
  Timer,
  TrendingUp
} from 'lucide-react';

const QuickTests = () => {
  const [selectedTests, setSelectedTests] = useState<string[]>([]);

  const quickTestCategories = [
    {
      id: 'basic',
      title: 'التحاليل الأساسية',
      icon: FlaskConical,
      tests: [
        { id: 'glucose', name: 'فحص السكر', duration: '5 دقائق', price: '25 ريال' },
        { id: 'pressure', name: 'قياس الضغط', duration: '3 دقائق', price: '15 ريال' },
        { id: 'temperature', name: 'قياس الحرارة', duration: '1 دقيقة', price: '10 ريال' },
      ]
    },
    {
      id: 'urgent',
      title: 'الفحوصات العاجلة',
      icon: AlertCircle,
      tests: [
        { id: 'cardiac', name: 'فحص القلب السريع', duration: '10 دقائق', price: '50 ريال' },
        { id: 'oxygen', name: 'قياس الأكسجين', duration: '2 دقيقة', price: '20 ريال' },
        { id: 'pulse', name: 'فحص النبض', duration: '3 دقائق', price: '15 ريال' },
      ]
    },
    {
      id: 'trending',
      title: 'الأكثر طلباً',
      icon: TrendingUp,
      tests: [
        { id: 'covid', name: 'فحص كوفيد-19', duration: '15 دقيقة', price: '75 ريال' },
        { id: 'vitamin-d', name: 'فحص فيتامين د', duration: '10 دقائق', price: '40 ريال' },
        { id: 'cholesterol', name: 'فحص الكوليسترول', duration: '5 دقائق', price: '30 ريال' },
      ]
    }
  ];

  const toggleTest = (testId: string) => {
    setSelectedTests(prev => 
      prev.includes(testId) 
        ? prev.filter(id => id !== testId)
        : [...prev, testId]
    );
  };

  const getTotalPrice = () => {
    let total = 0;
    quickTestCategories.forEach(category => {
      category.tests.forEach(test => {
        if (selectedTests.includes(test.id)) {
          total += parseInt(test.price.replace(' دينار', ''));
        }
      });
    });
    return total;
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-6xl mx-auto">
        <div className="mb-8">
          <div className="flex items-center mb-4">
            <Zap className="h-8 w-8 text-yellow-500 mr-3" />
            <h1 className="text-3xl font-bold text-gray-900">التحاليل السريعة</h1>
          </div>
          <p className="text-gray-600">فحوصات سريعة ونتائج فورية لراحة البال</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2">
            <Tabs defaultValue="basic" className="space-y-6">
              <TabsList className="grid w-full grid-cols-3">
                <TabsTrigger value="basic">الأساسية</TabsTrigger>
                <TabsTrigger value="urgent">العاجلة</TabsTrigger>
                <TabsTrigger value="trending">الأكثر طلباً</TabsTrigger>
              </TabsList>

              {quickTestCategories.map((category) => (
                <TabsContent key={category.id} value={category.id}>
                  <Card>
                    <CardHeader>
                      <CardTitle className="flex items-center">
                        <category.icon className="h-5 w-5 mr-2" />
                        {category.title}
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        {category.tests.map((test) => (
                          <div 
                            key={test.id}
                            className={`p-4 border rounded-lg cursor-pointer transition-all ${
                              selectedTests.includes(test.id)
                                ? 'border-medical-blue bg-blue-50'
                                : 'border-gray-200 hover:border-gray-300'
                            }`}
                            onClick={() => toggleTest(test.id)}
                          >
                            <div className="flex items-center justify-between mb-2">
                              <h3 className="font-medium">{test.name}</h3>
                              {selectedTests.includes(test.id) && (
                                <CheckCircle className="h-5 w-5 text-medical-blue" />
                              )}
                            </div>
                            <div className="flex items-center justify-between text-sm text-gray-600">
                              <span className="flex items-center">
                                <Timer className="h-4 w-4 mr-1" />
                                {test.duration}
                              </span>
                              <span className="font-medium text-medical-blue">
                                {test.price}
                              </span>
                            </div>
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                </TabsContent>
              ))}
            </Tabs>
          </div>

          <div className="space-y-6">
            <Card className="sticky top-20">
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Clock className="h-5 w-5 mr-2" />
                  ملخص الطلب
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {selectedTests.length === 0 ? (
                    <p className="text-gray-500 text-center py-4">
                      لم تختر أي فحص بعد
                    </p>
                  ) : (
                    <>
                      <div className="space-y-2">
                        {quickTestCategories.map(category => 
                          category.tests
                            .filter(test => selectedTests.includes(test.id))
                            .map(test => (
                              <div key={test.id} className="flex justify-between text-sm">
                                <span>{test.name}</span>
                                <span>{test.price}</span>
                              </div>
                            ))
                        )}
                      </div>
                      
                      <div className="border-t pt-4">
                        <div className="flex justify-between font-medium text-lg">
                          <span>المجموع</span>
                          <span className="text-medical-blue">{getTotalPrice()} دينار</span>
                        </div>
                      </div>

                      <Button className="w-full" size="lg">
                        احجز الآن
                      </Button>
                    </>
                  )}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>مزايا التحاليل السريعة</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  <div className="flex items-center">
                    <CheckCircle className="h-4 w-4 text-green-500 mr-2" />
                    <span className="text-sm">نتائج فورية</span>
                  </div>
                  <div className="flex items-center">
                    <CheckCircle className="h-4 w-4 text-green-500 mr-2" />
                    <span className="text-sm">بدون موعد مسبق</span>
                  </div>
                  <div className="flex items-center">
                    <CheckCircle className="h-4 w-4 text-green-500 mr-2" />
                    <span className="text-sm">أسعار منافسة</span>
                  </div>
                  <div className="flex items-center">
                    <CheckCircle className="h-4 w-4 text-green-500 mr-2" />
                    <span className="text-sm">دقة عالية</span>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
};

export default QuickTests;
