
import React from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import Footer from '@/components/Layout/Footer';
import TestCategoryCard from '@/components/Dashboard/TestCategoryCard';
import StatisticsCard from '@/components/Dashboard/StatisticsCard';
import { Card, CardContent } from '@/components/ui/card';
import { 
  FlaskConical, 
  Droplet, 
  Microscope, 
  Activity, 
  ClipboardCheck,
  Users,
  BarChartBig,
  Check
} from 'lucide-react';

const Index = () => {
  return (
    <div className="min-h-screen flex flex-col bg-gray-50">
      <main className="flex-grow">
        {/* Hero Section */}
        <section className="bg-gradient-to-r from-medical-blue to-medical-teal py-16 md:py-24">
          <div className="container mx-auto px-4">
            <div className="flex flex-col md:flex-row items-center">
              <div className="md:w-1/2 text-white">
                <h1 className="text-4xl md:text-5xl font-bold mb-4">منصة صحتي شفاء للتحليلات الطبية المتقدمة</h1>
                <p className="text-xl opacity-90 mb-8">
                  حلول تشخيصية ذكية تستخدم التكنولوجيا المتقدمة لتحليل العينات البيولوجية وتقديم نتائج دقيقة وتوصيات مخصصة
                </p>
                <div className="flex flex-wrap gap-4">
                  <Button asChild size="lg" className="bg-white text-medical-blue hover:bg-gray-100">
                    <Link to="/submit-test">إرسال تحليل جديد</Link>
                  </Button>
                  <Button asChild size="lg" variant="outline" className="bg-transparent text-white border-white hover:bg-white/10">
                    <Link to="/results">عرض نتائج سابقة</Link>
                  </Button>
                </div>
              </div>
              
              <div className="md:w-1/2 mt-10 md:mt-0 flex justify-center">
                <div className="relative">
                  <div className="absolute inset-0 bg-white/10 rounded-full animate-pulse-gentle"></div>
                  <img 
                    src="https://images.unsplash.com/photo-1579154204601-01588f351e67?ixlib=rb-1.2.1&auto=format&fit=crop&w=500&q=60" 
                    alt="تحليلات طبية" 
                    className="relative z-10 rounded-lg shadow-xl max-w-md"
                  />
                </div>
              </div>
            </div>
          </div>
        </section>
        
        {/* Stats Section */}
        <section className="py-10">
          <div className="container mx-auto px-4">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <StatisticsCard
                icon={<FlaskConical className="h-6 w-6 text-white" />}
                title="تحاليل منجزة"
                value="24,500+"
                trend={{ value: 12.5, isPositive: true }}
                color="bg-medical-blue"
              />
              
              <StatisticsCard
                icon={<Users className="h-6 w-6 text-white" />}
                title="مرضى استفادوا"
                value="15,200+"
                trend={{ value: 8.3, isPositive: true }}
                color="bg-medical-green"
              />
              
              <StatisticsCard
                icon={<BarChartBig className="h-6 w-6 text-white" />}
                title="دقة التشخيص"
                value="99.2%"
                trend={{ value: 1.4, isPositive: true }}
                color="bg-medical-purple"
              />
              
              <StatisticsCard
                icon={<Check className="h-6 w-6 text-white" />}
                title="وقت الاستجابة"
                value="12 ساعة"
                trend={{ value: 18, isPositive: false }}
                color="bg-medical-teal"
              />
            </div>
          </div>
        </section>
        
        {/* Categories Section */}
        <section className="py-10">
          <div className="container mx-auto px-4">
            <div className="text-center mb-10">
              <h2 className="text-3xl font-bold mb-3">أنواع التحاليل المتاحة</h2>
              <p className="text-gray-600 max-w-2xl mx-auto">
                تقدم منصة صحتي شفاء مجموعة متنوعة من التحاليل الطبية المتقدمة لمختلف الاحتياجات التشخيصية
              </p>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <TestCategoryCard 
                icon={<FlaskConical className="h-6 w-6" />}
                title="تحليل الدم الشامل"
                description="تحليل شامل للمؤشرات الدموية الأساسية والعناصر الحيوية"
                color="bg-medical-blue"
                link="/submit-test?type=blood"
              />
              
              <TestCategoryCard 
                icon={<Droplet className="h-6 w-6" />}
                title="تحليل البول"
                description="الكشف عن أمراض الكلى والمسالك البولية والتهابات المثانة"
                color="bg-medical-green"
                link="/submit-test?type=urine"
              />
              
              <TestCategoryCard 
                icon={<Microscope className="h-6 w-6" />}
                title="تحليل الأنسجة"
                description="تحليل متقدم للخزعات النسيجية للكشف عن الأمراض المختلفة"
                color="bg-medical-purple"
                link="/submit-test?type=tissue"
              />
              
              <TestCategoryCard 
                icon={<Activity className="h-6 w-6" />}
                title="تحليل وظائف الأعضاء"
                description="تقييم شامل لوظائف الكبد والكلى والقلب والغدد"
                color="bg-medical-teal"
                link="/submit-test?type=function"
              />
            </div>
          </div>
        </section>
        
        {/* Features Section */}
        <section className="py-16 bg-gray-100">
          <div className="container mx-auto px-4">
            <div className="text-center mb-10">
              <h2 className="text-3xl font-bold mb-3">مميزات منصة صحتي شفاء</h2>
              <p className="text-gray-600 max-w-2xl mx-auto">
                تجمع منصتنا بين التكنولوجيا المتقدمة والخبرة الطبية لتقديم تجربة تحليلية فريدة
              </p>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <Card>
                <CardContent className="pt-6">
                  <div className="flex flex-col items-center text-center">
                    <div className="p-3 rounded-full bg-blue-100 text-medical-blue mb-4">
                      <BarChartBig className="h-8 w-8" />
                    </div>
                    <h3 className="text-lg font-bold mb-2">دقة تشخيصية عالية</h3>
                    <p className="text-gray-600">
                      خوارزميات متقدمة وتقنيات معالجة البيانات تضمن دقة تصل إلى 99.2% في النتائج التحليلية
                    </p>
                  </div>
                </CardContent>
              </Card>
              
              <Card>
                <CardContent className="pt-6">
                  <div className="flex flex-col items-center text-center">
                    <div className="p-3 rounded-full bg-green-100 text-medical-green mb-4">
                      <ClipboardCheck className="h-8 w-8" />
                    </div>
                    <h3 className="text-lg font-bold mb-2">تقارير مفصلة وشاملة</h3>
                    <p className="text-gray-600">
                      تحصل على تقرير مفصل بنتائج التحليل والتشخيص المحتمل والتوصيات العلاجية
                    </p>
                  </div>
                </CardContent>
              </Card>
              
              <Card>
                <CardContent className="pt-6">
                  <div className="flex flex-col items-center text-center">
                    <div className="p-3 rounded-full bg-purple-100 text-medical-purple mb-4">
                      <Activity className="h-8 w-8" />
                    </div>
                    <h3 className="text-lg font-bold mb-2">متابعة صحية مستمرة</h3>
                    <p className="text-gray-600">
                      تتبع مؤشراتك الصحية عبر الوقت ومقارنتها للحصول على رؤى أفضل لحالتك الصحية
                    </p>
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>
        </section>
        
        {/* CTA Section */}
        <section className="py-16 bg-gradient-to-r from-medical-purple to-medical-blue text-white">
          <div className="container mx-auto px-4 text-center">
            <h2 className="text-3xl font-bold mb-4">ابدأ رحلتك نحو صحة أفضل اليوم</h2>
            <p className="text-xl opacity-90 mb-8 max-w-2xl mx-auto">
              انضم إلى آلاف المستخدمين الذين يثقون بمنصة صحتي شفاء للحصول على تحليلات دقيقة ورؤى صحية متعمقة
            </p>
            <Button asChild size="lg" className="bg-white text-medical-purple hover:bg-gray-100">
              <Link to="/submit-test">طلب تحليل الآن</Link>
            </Button>
          </div>
        </section>
      </main>
      
      <Footer />
    </div>
  );
};

export default Index;
