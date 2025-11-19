import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { 
  BarChart3, 
  PieChart, 
  TrendingUp, 
  Download, 
  Calendar,
  Users,
  Activity,
  FileText,
  Bell,
  CreditCard,
  RefreshCw,
  Filter,
  Search
} from 'lucide-react';
import { supabase } from '@/integrations/supabase/client';

interface ReportData {
  totalUsers: number;
  newUsers: number;
  activeUsers: number;
  totalTests: number;
  completedTests: number;
  pendingTests: number;
  totalNotifications: number;
  unreadNotifications: number;
  totalSubscriptions: number;
  activeSubscriptions: number;
  revenue: number;
}

interface UserGrowth {
  date: string;
  users: number;
}

interface TestStats {
  category: string;
  count: number;
  percentage: number;
}

const Reports = () => {
  const [reportData, setReportData] = useState<ReportData>({
    totalUsers: 0,
    newUsers: 0,
    activeUsers: 0,
    totalTests: 0,
    completedTests: 0,
    pendingTests: 0,
    totalNotifications: 0,
    unreadNotifications: 0,
    totalSubscriptions: 0,
    activeSubscriptions: 0,
    revenue: 0
  });
  
  const [userGrowth, setUserGrowth] = useState<UserGrowth[]>([]);
  const [testStats, setTestStats] = useState<TestStats[]>([]);
  const [loading, setLoading] = useState(true);
  const [dateRange, setDateRange] = useState('30');
  const [reportType, setReportType] = useState('overview');
  const [activeTab, setActiveTab] = useState('overview');

  useEffect(() => {
    loadReportData();
  }, [dateRange]);

  const loadReportData = async () => {
    setLoading(true);
    try {
      // حساب التواريخ
      const endDate = new Date();
      const startDate = new Date();
      startDate.setDate(startDate.getDate() - parseInt(dateRange));

      // إجمالي المستخدمين
      const { count: totalUsers } = await supabase
        .from('profiles')
        .select('*', { count: 'exact', head: true });

      // المستخدمين الجدد
      const { count: newUsers } = await supabase
        .from('profiles')
        .select('*', { count: 'exact', head: true })
        .gte('created_at', startDate.toISOString());

      // المستخدمين النشطين
      const { count: activeUsers } = await supabase
        .from('profiles')
        .select('*', { count: 'exact', head: true })
        .gte('updated_at', startDate.toISOString());

      // إجمالي الفحوصات
      const { count: totalTests } = await supabase
        .from('medical_tests')
        .select('*', { count: 'exact', head: true });

      // الفحوصات المكتملة
      const { count: completedTests } = await supabase
        .from('medical_tests')
        .select('*', { count: 'exact', head: true })
        .eq('status', 'completed');

      // الفحوصات المعلقة
      const { count: pendingTests } = await supabase
        .from('medical_tests')
        .select('*', { count: 'exact', head: true })
        .eq('status', 'pending');

      // إجمالي الإشعارات
      const { count: totalNotifications } = await supabase
        .from('notifications')
        .select('*', { count: 'exact', head: true });

      // الإشعارات غير المقروءة
      const { count: unreadNotifications } = await supabase
        .from('notifications')
        .select('*', { count: 'exact', head: true })
        .eq('is_read', false);

      // إجمالي الاشتراكات
      const { count: totalSubscriptions } = await supabase
        .from('subscriptions')
        .select('*', { count: 'exact', head: true });

      // الاشتراكات النشطة
      const { count: activeSubscriptions } = await supabase
        .from('subscriptions')
        .select('*', { count: 'exact', head: true })
        .eq('status', 'active');

      // حساب الإيرادات
      const { data: subscriptions } = await supabase
        .from('subscriptions')
        .select('price')
        .eq('status', 'active');

      const revenue = subscriptions?.reduce((sum, sub) => sum + (sub.price || 0), 0) || 0;

      setReportData({
        totalUsers: totalUsers || 0,
        newUsers: newUsers || 0,
        activeUsers: activeUsers || 0,
        totalTests: totalTests || 0,
        completedTests: completedTests || 0,
        pendingTests: pendingTests || 0,
        totalNotifications: totalNotifications || 0,
        unreadNotifications: unreadNotifications || 0,
        totalSubscriptions: totalSubscriptions || 0,
        activeSubscriptions: activeSubscriptions || 0,
        revenue: revenue
      });

      // تحميل بيانات نمو المستخدمين
      await loadUserGrowth(startDate, endDate);
      
      // تحميل إحصائيات الفحوصات
      await loadTestStats();

    } catch (error) {
      console.error('خطأ في تحميل بيانات التقرير:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadUserGrowth = async (startDate: Date, endDate: Date) => {
    try {
      const { data } = await supabase
        .from('profiles')
        .select('created_at')
        .gte('created_at', startDate.toISOString())
        .lte('created_at', endDate.toISOString())
        .order('created_at', { ascending: true });

      // تجميع البيانات حسب التاريخ
      const growthMap = new Map<string, number>();
      
      data?.forEach(user => {
        const date = new Date(user.created_at).toISOString().split('T')[0];
        growthMap.set(date, (growthMap.get(date) || 0) + 1);
      });

      const growthData = Array.from(growthMap.entries()).map(([date, users]) => ({
        date,
        users
      }));

      setUserGrowth(growthData);
    } catch (error) {
      console.error('خطأ في تحميل بيانات نمو المستخدمين:', error);
    }
  };

  const loadTestStats = async () => {
    try {
      const { data } = await supabase
        .from('medical_tests')
        .select('test_category');

      const categoryMap = new Map<string, number>();
      const total = data?.length || 0;

      data?.forEach(test => {
        const category = test.test_category || 'غير محدد';
        categoryMap.set(category, (categoryMap.get(category) || 0) + 1);
      });

      const stats = Array.from(categoryMap.entries()).map(([category, count]) => ({
        category,
        count,
        percentage: total > 0 ? Math.round((count / total) * 100) : 0
      }));

      setTestStats(stats);
    } catch (error) {
      console.error('خطأ في تحميل إحصائيات الفحوصات:', error);
    }
  };

  const exportReport = async (type: string) => {
    try {
      let content = '';
      let filename = '';

      switch (type) {
        case 'users':
          content = generateUserReport();
          filename = `user_report_${new Date().toISOString().split('T')[0]}.csv`;
          break;
        case 'tests':
          content = generateTestReport();
          filename = `test_report_${new Date().toISOString().split('T')[0]}.csv`;
          break;
        case 'overview':
          content = generateOverviewReport();
          filename = `overview_report_${new Date().toISOString().split('T')[0]}.csv`;
          break;
      }

      const blob = new Blob([content], { type: 'text/csv' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      a.click();
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('خطأ في تصدير التقرير:', error);
    }
  };

  const generateUserReport = () => {
    const headers = ['المؤشر', 'القيمة', 'النسبة المئوية'];
    const rows = [
      ['إجمالي المستخدمين', reportData.totalUsers, '100%'],
      ['المستخدمين الجدد', reportData.newUsers, `${Math.round((reportData.newUsers / reportData.totalUsers) * 100)}%`],
      ['المستخدمين النشطين', reportData.activeUsers, `${Math.round((reportData.activeUsers / reportData.totalUsers) * 100)}%`]
    ];
    
    return [headers, ...rows].map(row => row.join(',')).join('\n');
  };

  const generateTestReport = () => {
    const headers = ['نوع الفحص', 'العدد', 'النسبة المئوية'];
    const rows = testStats.map(stat => [stat.category, stat.count, `${stat.percentage}%`]);
    
    return [headers, ...rows].map(row => row.join(',')).join('\n');
  };

  const generateOverviewReport = () => {
    const headers = ['المؤشر', 'القيمة'];
    const rows = [
      ['إجمالي المستخدمين', reportData.totalUsers],
      ['المستخدمين الجدد', reportData.newUsers],
      ['المستخدمين النشطين', reportData.activeUsers],
      ['إجمالي الفحوصات', reportData.totalTests],
      ['الفحوصات المكتملة', reportData.completedTests],
      ['الفحوصات المعلقة', reportData.pendingTests],
      ['إجمالي الإشعارات', reportData.totalNotifications],
      ['الإشعارات غير المقروءة', reportData.unreadNotifications],
      ['إجمالي الاشتراكات', reportData.totalSubscriptions],
      ['الاشتراكات النشطة', reportData.activeSubscriptions],
      ['الإيرادات', reportData.revenue]
    ];
    
    return [headers, ...rows].map(row => row.join(',')).join('\n');
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <RefreshCw className="h-8 w-8 animate-spin mx-auto mb-4" />
          <p className="text-gray-600">جاري تحميل التقارير...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">التقارير والإحصائيات</h1>
            <p className="text-gray-600">تقارير مفصلة عن أداء المنصة</p>
          </div>
          <div className="flex space-x-2">
            <Select value={dateRange} onValueChange={setDateRange}>
              <SelectTrigger className="w-32">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="7">آخر 7 أيام</SelectItem>
                <SelectItem value="30">آخر 30 يوم</SelectItem>
                <SelectItem value="90">آخر 90 يوم</SelectItem>
                <SelectItem value="365">آخر سنة</SelectItem>
              </SelectContent>
            </Select>
            <Button onClick={loadReportData} variant="outline">
              <RefreshCw className="h-4 w-4 mr-2" />
              تحديث
            </Button>
          </div>
        </div>

        {/* التبويبات */}
        <Tabs value={activeTab} onValueChange={setActiveTab}>
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="overview">نظرة عامة</TabsTrigger>
            <TabsTrigger value="users">المستخدمين</TabsTrigger>
            <TabsTrigger value="tests">الفحوصات</TabsTrigger>
            <TabsTrigger value="analytics">التحليلات</TabsTrigger>
          </TabsList>

          {/* نظرة عامة */}
          <TabsContent value="overview" className="space-y-6">
            {/* إحصائيات سريعة */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">إجمالي المستخدمين</CardTitle>
                  <Users className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{reportData.totalUsers}</div>
                  <p className="text-xs text-muted-foreground">
                    +{reportData.newUsers} جديد آخر {dateRange} يوم
                  </p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">الفحوصات</CardTitle>
                  <Activity className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{reportData.totalTests}</div>
                  <p className="text-xs text-muted-foreground">
                    {reportData.completedTests} مكتمل
                  </p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">الاشتراكات</CardTitle>
                  <CreditCard className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{reportData.activeSubscriptions}</div>
                  <p className="text-xs text-muted-foreground">
                    من أصل {reportData.totalSubscriptions}
                  </p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">الإيرادات</CardTitle>
                  <TrendingUp className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{reportData.revenue} ريال</div>
                  <p className="text-xs text-muted-foreground">
                    آخر {dateRange} يوم
                  </p>
                </CardContent>
              </Card>
            </div>

            {/* أزرار التصدير */}
            <Card>
              <CardHeader>
                <CardTitle>تصدير التقارير</CardTitle>
                <CardDescription>
                  تصدير التقارير بصيغ مختلفة للتحليل والمراجعة
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <Button onClick={() => exportReport('overview')} className="w-full">
                    <Download className="h-4 w-4 mr-2" />
                    تقرير شامل
                  </Button>
                  <Button onClick={() => exportReport('users')} variant="outline" className="w-full">
                    <Download className="h-4 w-4 mr-2" />
                    تقرير المستخدمين
                  </Button>
                  <Button onClick={() => exportReport('tests')} variant="outline" className="w-full">
                    <Download className="h-4 w-4 mr-2" />
                    تقرير الفحوصات
                  </Button>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* المستخدمين */}
          <TabsContent value="users" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <Card>
                <CardHeader>
                  <CardTitle>إحصائيات المستخدمين</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="flex justify-between">
                      <span>إجمالي المستخدمين</span>
                      <Badge variant="outline">{reportData.totalUsers}</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span>المستخدمين الجدد</span>
                      <Badge variant="default">{reportData.newUsers}</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span>المستخدمين النشطين</span>
                      <Badge variant="secondary">{reportData.activeUsers}</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span>معدل النمو</span>
                      <Badge variant="outline">
                        {Math.round((reportData.newUsers / reportData.totalUsers) * 100)}%
                      </Badge>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>نمو المستخدمين</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    {userGrowth.slice(-7).map((growth, index) => (
                      <div key={index} className="flex justify-between items-center">
                        <span className="text-sm">{new Date(growth.date).toLocaleDateString('ar-IQ')}</span>
                        <div className="flex items-center space-x-2">
                          <div className="w-20 bg-gray-200 rounded-full h-2">
                            <div 
                              className="bg-blue-600 h-2 rounded-full" 
                              style={{ width: `${(growth.users / Math.max(...userGrowth.map(g => g.users))) * 100}%` }}
                            ></div>
                          </div>
                          <span className="text-sm font-medium">{growth.users}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          {/* الفحوصات */}
          <TabsContent value="tests" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <Card>
                <CardHeader>
                  <CardTitle>إحصائيات الفحوصات</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="flex justify-between">
                      <span>إجمالي الفحوصات</span>
                      <Badge variant="outline">{reportData.totalTests}</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span>الفحوصات المكتملة</span>
                      <Badge variant="default">{reportData.completedTests}</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span>الفحوصات المعلقة</span>
                      <Badge variant="secondary">{reportData.pendingTests}</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span>معدل الإكمال</span>
                      <Badge variant="outline">
                        {Math.round((reportData.completedTests / reportData.totalTests) * 100)}%
                      </Badge>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>أنواع الفحوصات</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {testStats.map((stat, index) => (
                      <div key={index} className="flex justify-between items-center">
                        <span className="text-sm">{stat.category}</span>
                        <div className="flex items-center space-x-2">
                          <div className="w-20 bg-gray-200 rounded-full h-2">
                            <div 
                              className="bg-green-600 h-2 rounded-full" 
                              style={{ width: `${stat.percentage}%` }}
                            ></div>
                          </div>
                          <span className="text-sm font-medium">{stat.count}</span>
                          <span className="text-xs text-gray-500">({stat.percentage}%)</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          {/* التحليلات */}
          <TabsContent value="analytics" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <Card>
                <CardHeader>
                  <CardTitle>مؤشرات الأداء</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    <div className="flex justify-between">
                      <span className="text-sm">نشاط المستخدمين</span>
                      <Badge variant="default">
                        {Math.round((reportData.activeUsers / reportData.totalUsers) * 100)}%
                      </Badge>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-sm">معدل الإشعارات</span>
                      <Badge variant="secondary">
                        {Math.round(reportData.totalNotifications / reportData.totalUsers)}
                      </Badge>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-sm">متوسط الفحوصات</span>
                      <Badge variant="outline">
                        {Math.round(reportData.totalTests / reportData.totalUsers)}
                      </Badge>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>الإشعارات</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    <div className="flex justify-between">
                      <span className="text-sm">إجمالي الإشعارات</span>
                      <Badge variant="outline">{reportData.totalNotifications}</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-sm">غير مقروء</span>
                      <Badge variant="destructive">{reportData.unreadNotifications}</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-sm">معدل القراءة</span>
                      <Badge variant="default">
                        {Math.round(((reportData.totalNotifications - reportData.unreadNotifications) / reportData.totalNotifications) * 100)}%
                      </Badge>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>الاشتراكات</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    <div className="flex justify-between">
                      <span className="text-sm">إجمالي الاشتراكات</span>
                      <Badge variant="outline">{reportData.totalSubscriptions}</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-sm">نشط</span>
                      <Badge variant="default">{reportData.activeSubscriptions}</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-sm">معدل النشاط</span>
                      <Badge variant="secondary">
                        {Math.round((reportData.activeSubscriptions / reportData.totalSubscriptions) * 100)}%
                      </Badge>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

export default Reports;
