import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  Users, 
  Activity, 
  FileText, 
  Bell, 
  CreditCard, 
  Download, 
  Upload, 
  Search,
  Filter,
  RefreshCw,
  Eye,
  Edit,
  Trash2,
  Plus,
  BarChart3,
  PieChart,
  TrendingUp,
  Shield,
  Database,
  Settings,
  AlertTriangle,
  CheckCircle,
  XCircle,
  Clock,
  Zap,
  Server,
  HardDrive,
  Cpu,
  MemoryStick,
  Network,
  Lock,
  Key,
  UserCheck,
  UserX,
  UserPlus,
  UserMinus
} from 'lucide-react';
import { supabase } from '@/integrations/supabase/client';
import { Tables } from '@/integrations/supabase/types';

interface DashboardStats {
  totalUsers: number;
  activeUsers: number;
  totalTests: number;
  completedTests: number;
  totalNotifications: number;
  unreadNotifications: number;
  totalSubscriptions: number;
  activeSubscriptions: number;
  systemHealth: 'healthy' | 'warning' | 'critical';
  lastBackup: string;
  pendingSecurityAlerts: number;
}

interface SecurityAlert {
  id: string;
  type: 'login' | 'data_access' | 'system' | 'suspicious_activity';
  severity: 'low' | 'medium' | 'high' | 'critical';
  message: string;
  timestamp: string;
  resolved: boolean;
  user?: string;
}

interface SystemMetric {
  name: string;
  value: number;
  unit: string;
  status: 'normal' | 'warning' | 'critical';
}

interface BackupStatus {
  id: string;
  name: string;
  status: 'completed' | 'running' | 'failed' | 'scheduled';
  size: string;
  timestamp: string;
  duration: string;
}

const SuperAdminDashboard = () => {
  const [stats, setStats] = useState<DashboardStats>({
    totalUsers: 0,
    activeUsers: 0,
    totalTests: 0,
    completedTests: 0,
    totalNotifications: 0,
    unreadNotifications: 0,
    totalSubscriptions: 0,
    activeSubscriptions: 0,
    systemHealth: 'healthy',
    lastBackup: '2025-11-02 14:30:00',
    pendingSecurityAlerts: 3
  });
  
  const [users, setUsers] = useState<Tables<'profiles'>[]>([]);
  const [securityAlerts, setSecurityAlerts] = useState<SecurityAlert[]>([
    {
      id: '1',
      type: 'login',
      severity: 'high',
      message: 'محاولات تسجيل دخول فاشلة متعددة من عنوان IP مشبوه',
      timestamp: '2025-11-03 09:15:00',
      resolved: false,
      user: 'dr.ali@example.com'
    },
    {
      id: '2',
      type: 'data_access',
      severity: 'medium',
      message: 'وصول غير عادي إلى بيانات المرضى',
      timestamp: '2025-11-02 16:45:00',
      resolved: false,
      user: 'nurse.sara@example.com'
    },
    {
      id: '3',
      type: 'suspicious_activity',
      severity: 'critical',
      message: 'تنزيل كميات كبيرة من البيانات خارج ساعات العمل',
      timestamp: '2025-11-02 02:30:00',
      resolved: false
    }
  ]);
  
  const [systemMetrics, setSystemMetrics] = useState<SystemMetric[]>([
    { name: 'استخدام CPU', value: 65, unit: '%', status: 'normal' },
    { name: 'استخدام الذاكرة', value: 42, unit: '%', status: 'normal' },
    { name: 'استخدام التخزين', value: 78, unit: '%', status: 'warning' },
    { name: 'أداء قاعدة البيانات', value: 92, unit: 'ms', status: 'normal' },
    { name: 'وقت التشغيل', value: 99.9, unit: '%', status: 'normal' },
    { name: 'عدد الاتصالات', value: 1247, unit: '', status: 'normal' }
  ]);
  
  const [backupStatus, setBackupStatus] = useState<BackupStatus[]>([
    { id: '1', name: 'النسخة الاحتياطية اليومية', status: 'completed', size: '2.4 GB', timestamp: '2025-11-03 02:00:00', duration: '15 دقيقة' },
    { id: '2', name: 'النسخة الاحتياطية الأسبوعية', status: 'running', size: '8.7 GB', timestamp: '2025-11-03 03:00:00', duration: 'جارٍ التنفيذ' },
    { id: '3', name: 'النسخة الاحتياطية الشهرية', status: 'completed', size: '24.1 GB', timestamp: '2025-10-31 04:00:00', duration: '42 دقيقة' },
    { id: '4', name: 'النسخة الاحتياطية الكاملة', status: 'scheduled', size: '0 GB', timestamp: '2025-11-10 01:00:00', duration: 'مجدولة' }
  ]);
  
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedTab, setSelectedTab] = useState('overview');

  // تحميل البيانات
  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    setLoading(true);
    try {
      // تحميل الإحصائيات
      await loadStats();
      
      // تحميل المستخدمين
      await loadUsers();
      
    } catch (error) {
      console.error('خطأ في تحميل البيانات:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadStats = async () => {
    try {
      // إجمالي المستخدمين
      const { count: totalUsers } = await supabase
        .from('profiles')
        .select('*', { count: 'exact', head: true });

      // المستخدمين النشطين (آخر 30 يوم)
      const thirtyDaysAgo = new Date();
      thirtyDaysAgo.setDate(thirtyDaysAgo.getDate() - 30);
      
      const { count: activeUsers } = await supabase
        .from('profiles')
        .select('*', { count: 'exact', head: true })
        .gte('updated_at', thirtyDaysAgo.toISOString());

      // إجمالي الفحوصات
      const { count: totalTests } = await supabase
        .from('medical_tests')
        .select('*', { count: 'exact', head: true });

      // الفحوصات المكتملة
      const { count: completedTests } = await supabase
        .from('medical_tests')
        .select('*', { count: 'exact', head: true })
        .eq('status', 'completed');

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

      setStats({
        totalUsers: totalUsers || 0,
        activeUsers: activeUsers || 0,
        totalTests: totalTests || 0,
        completedTests: completedTests || 0,
        totalNotifications: totalNotifications || 0,
        unreadNotifications: unreadNotifications || 0,
        totalSubscriptions: totalSubscriptions || 0,
        activeSubscriptions: activeSubscriptions || 0,
        systemHealth: 'warning',
        lastBackup: '2025-11-02 14:30:00',
        pendingSecurityAlerts: 3
      });
    } catch (error) {
      console.error('خطأ في تحميل الإحصائيات:', error);
    }
  };

  const loadUsers = async () => {
    try {
      const { data, error } = await supabase
        .from('profiles')
        .select('*')
        .order('created_at', { ascending: false });
      
      if (error) throw error;
      setUsers(data || []);
    } catch (error) {
      console.error('خطأ في تحميل المستخدمين:', error);
    }
  };

  const exportData = async (table: string) => {
    try {
      let data: any[] = [];
      
      switch (table) {
        case 'users':
          data = users;
          break;
        case 'alerts':
          data = securityAlerts;
          break;
        case 'metrics':
          data = systemMetrics;
          break;
        case 'backups':
          data = backupStatus;
          break;
      }

      const csvContent = convertToCSV(data);
      const blob = new Blob([csvContent], { type: 'text/csv' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${table}_export_${new Date().toISOString().split('T')[0]}.csv`;
      a.click();
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('خطأ في تصدير البيانات:', error);
    }
  };

  const convertToCSV = (data: any[]) => {
    if (data.length === 0) return '';
    
    const headers = Object.keys(data[0]);
    const csvRows = [headers.join(',')];
    
    for (const row of data) {
      const values = headers.map(header => {
        const value = row[header];
        return typeof value === 'string' ? `"${value}"` : value;
      });
      csvRows.push(values.join(','));
    }
    
    return csvRows.join('\n');
  };

  const resolveAlert = (alertId: string) => {
    setSecurityAlerts(alerts => 
      alerts.map(alert => 
        alert.id === alertId ? { ...alert, resolved: true } : alert
      )
    );
    
    // تحديث عدد التنبيهات المعلقة
    setStats(prev => ({
      ...prev,
      pendingSecurityAlerts: prev.pendingSecurityAlerts - 1
    }));
  };

  const filteredUsers = users.filter(user =>
    user.full_name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
    user.email?.toLowerCase().includes(searchTerm.toLowerCase())
  );

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <RefreshCw className="h-8 w-8 animate-spin mx-auto mb-4" />
          <p className="text-gray-600">جاري تحميل البيانات...</p>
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
            <h1 className="text-3xl font-bold text-gray-900">لوحة التحكم الشاملة</h1>
            <p className="text-gray-600">إدارة شاملة لجميع جوانب النظام</p>
          </div>
          <div className="flex space-x-2">
            <Button onClick={loadDashboardData} variant="outline">
              <RefreshCw className="h-4 w-4 mr-2" />
              تحديث البيانات
            </Button>
            <Button onClick={() => exportData('users')}>
              <Download className="h-4 w-4 mr-2" />
              تصدير البيانات
            </Button>
          </div>
        </div>

        {/* إحصائيات سريعة */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">إجمالي المستخدمين</CardTitle>
              <Users className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.totalUsers}</div>
              <p className="text-xs text-muted-foreground">
                {stats.activeUsers} نشط آخر 30 يوم
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">الفحوصات</CardTitle>
              <Activity className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.totalTests}</div>
              <p className="text-xs text-muted-foreground">
                {stats.completedTests} مكتمل
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">الإشعارات</CardTitle>
              <Bell className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.totalNotifications}</div>
              <p className="text-xs text-muted-foreground">
                {stats.unreadNotifications} غير مقروء
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">الاشتراكات</CardTitle>
              <CreditCard className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.totalSubscriptions}</div>
              <p className="text-xs text-muted-foreground">
                {stats.activeSubscriptions} نشط
              </p>
            </CardContent>
          </Card>

          <Card className={stats.systemHealth === 'healthy' ? 'bg-green-50 border-green-200' : 
                          stats.systemHealth === 'warning' ? 'bg-yellow-50 border-yellow-200' : 
                          'bg-red-50 border-red-200'}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">حالة النظام</CardTitle>
              {stats.systemHealth === 'healthy' ? 
                <CheckCircle className="h-4 w-4 text-green-600" /> :
                stats.systemHealth === 'warning' ? 
                <AlertTriangle className="h-4 w-4 text-yellow-600" /> :
                <XCircle className="h-4 w-4 text-red-600" />
              }
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {stats.systemHealth === 'healthy' ? 'صحي' : 
                 stats.systemHealth === 'warning' ? 'تحذير' : 'حرج'}
              </div>
              <p className="text-xs text-muted-foreground">
                آخر نسخة احتياطية: {new Date(stats.lastBackup).toLocaleDateString('ar-IQ')}
              </p>
            </CardContent>
          </Card>
        </div>

        {/* التبويبات الرئيسية */}
        <Tabs value={selectedTab} onValueChange={setSelectedTab}>
          <TabsList className="grid w-full grid-cols-5">
            <TabsTrigger value="overview">نظرة عامة</TabsTrigger>
            <TabsTrigger value="users">إدارة المستخدمين</TabsTrigger>
            <TabsTrigger value="security">التنبيهات الأمنية</TabsTrigger>
            <TabsTrigger value="system">مراقبة النظام</TabsTrigger>
            <TabsTrigger value="backup">النسخ الاحتياطي</TabsTrigger>
          </TabsList>

          {/* نظرة عامة */}
          <TabsContent value="overview" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              {/* أحدث التنبيهات الأمنية */}
              <Card className="lg:col-span-2">
                <CardHeader>
                  <CardTitle className="flex items-center justify-between">
                    <div className="flex items-center">
                      <Shield className="h-5 w-5 mr-2" />
                      أحدث التنبيهات الأمنية
                    </div>
                    <Badge variant="destructive">{stats.pendingSecurityAlerts} معلق</Badge>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {securityAlerts.slice(0, 3).map((alert) => (
                      <div key={alert.id} className={`p-4 rounded-lg border ${
                        alert.severity === 'critical' ? 'border-red-200 bg-red-50' :
                        alert.severity === 'high' ? 'border-orange-200 bg-orange-50' :
                        alert.severity === 'medium' ? 'border-yellow-200 bg-yellow-50' :
                        'border-blue-200 bg-blue-50'
                      }`}>
                        <div className="flex items-start justify-between">
                          <div className="flex-1">
                            <div className="flex items-center space-x-2">
                              {alert.severity === 'critical' ? 
                                <XCircle className="h-4 w-4 text-red-600" /> :
                                alert.severity === 'high' ? 
                                <AlertTriangle className="h-4 w-4 text-orange-600" /> :
                                alert.severity === 'medium' ? 
                                <AlertTriangle className="h-4 w-4 text-yellow-600" /> :
                                <AlertTriangle className="h-4 w-4 text-blue-600" />
                              }
                              <h4 className="font-medium text-gray-900">{alert.message}</h4>
                            </div>
                            {alert.user && (
                              <p className="text-sm text-gray-600 mt-1">المستخدم: {alert.user}</p>
                            )}
                            <div className="flex items-center mt-2 space-x-2">
                              <Badge variant={
                                alert.type === 'login' ? 'default' :
                                alert.type === 'data_access' ? 'secondary' :
                                alert.type === 'system' ? 'outline' :
                                'destructive'
                              }>
                                {alert.type === 'login' ? 'تسجيل دخول' :
                                 alert.type === 'data_access' ? 'وصول للبيانات' :
                                 alert.type === 'system' ? 'نظام' : 'نشاط مشبوه'}
                              </Badge>
                              <span className="text-xs text-gray-500">
                                {new Date(alert.timestamp).toLocaleString('ar-IQ')}
                              </span>
                            </div>
                          </div>
                          {!alert.resolved && (
                            <Button 
                              size="sm" 
                              variant="outline" 
                              onClick={() => resolveAlert(alert.id)}
                            >
                              حل
                            </Button>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>

              {/* أحدث المستخدمين */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Users className="h-5 w-5 mr-2" />
                    أحدث المستخدمين
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {users.slice(0, 5).map((user) => (
                      <div key={user.id} className="flex items-center justify-between">
                        <div>
                          <p className="font-medium">{user.full_name || 'بدون اسم'}</p>
                          <p className="text-sm text-gray-500">{user.email}</p>
                        </div>
                        <Badge variant="outline">
                          {new Date(user.created_at).toLocaleDateString('ar-IQ')}
                        </Badge>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          {/* إدارة المستخدمين */}
          <TabsContent value="users" className="space-y-6">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                <div className="relative">
                  <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                  <Input
                    placeholder="البحث في المستخدمين..."
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                    className="pl-10 w-64"
                  />
                </div>
                <Button variant="outline" onClick={() => exportData('users')}>
                  <Download className="h-4 w-4 mr-2" />
                  تصدير
                </Button>
              </div>
              <Button>
                <UserPlus className="h-4 w-4 mr-2" />
                إضافة مستخدم
              </Button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center">
                    <div className="p-2 bg-blue-100 rounded-lg">
                      <UserCheck className="h-6 w-6 text-blue-600" />
                    </div>
                    <div className="mr-3">
                      <p className="text-sm text-gray-500">المستخدمون النشطون</p>
                      <p className="text-xl font-bold">{stats.activeUsers}</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
              
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center">
                    <div className="p-2 bg-green-100 rounded-lg">
                      <UserPlus className="h-6 w-6 text-green-600" />
                    </div>
                    <div className="mr-3">
                      <p className="text-sm text-gray-500">المستخدمون الجدد</p>
                      <p className="text-xl font-bold">12</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
              
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center">
                    <div className="p-2 bg-yellow-100 rounded-lg">
                      <UserMinus className="h-6 w-6 text-yellow-600" />
                    </div>
                    <div className="mr-3">
                      <p className="text-sm text-gray-500">المستخدمون غير النشطين</p>
                      <p className="text-xl font-bold">{stats.totalUsers - stats.activeUsers}</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
              
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center">
                    <div className="p-2 bg-red-100 rounded-lg">
                      <UserX className="h-6 w-6 text-red-600" />
                    </div>
                    <div className="mr-3">
                      <p className="text-sm text-gray-500">الحسابات المحظورة</p>
                      <p className="text-xl font-bold">3</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>

            <Card>
              <CardContent className="p-0">
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">الاسم</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">البريد</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">الهاتف</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">الدور</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">تاريخ التسجيل</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">الإجراءات</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-200">
                      {filteredUsers.map((user) => (
                        <tr key={user.id}>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <div className="flex items-center">
                              <div className="h-10 w-10 rounded-full bg-gray-200 flex items-center justify-center">
                                {user.full_name?.charAt(0) || '?'}
                              </div>
                              <div className="mr-3">
                                <div className="text-sm font-medium text-gray-900">
                                  {user.full_name || 'بدون اسم'}
                                </div>
                                <div className="text-sm text-gray-500">
                                  {user.gender === 'male' ? 'ذكر' : user.gender === 'female' ? 'أنثى' : 'غير محدد'}
                                </div>
                              </div>
                            </div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                            {user.email}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                            {user.phone || 'غير محدد'}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <Badge variant="outline">
                              {user.role === 'admin' ? 'مدير' : 
                               user.role === 'doctor' ? 'طبيب' : 
                               user.role === 'patient' ? 'مريض' : 'مستخدم'}
                            </Badge>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            {new Date(user.created_at).toLocaleDateString('ar-IQ')}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                            <div className="flex space-x-2">
                              <Button size="sm" variant="outline">
                                <Eye className="h-4 w-4" />
                              </Button>
                              <Button size="sm" variant="outline">
                                <Edit className="h-4 w-4" />
                              </Button>
                              <Button size="sm" variant="outline">
                                <Lock className="h-4 w-4" />
                              </Button>
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* التنبيهات الأمنية */}
          <TabsContent value="security" className="space-y-6">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-lg font-medium">إدارة التنبيهات الأمنية</h3>
                <p className="text-sm text-gray-500">مراقبة وحل التنبيهات الأمنية للنظام</p>
              </div>
              <Button variant="outline" onClick={() => exportData('alerts')}>
                <Download className="h-4 w-4 mr-2" />
                تصدير التنبيهات
              </Button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center">
                    <div className="p-2 bg-red-100 rounded-lg">
                      <XCircle className="h-6 w-6 text-red-600" />
                    </div>
                    <div className="mr-3">
                      <p className="text-sm text-gray-500">تنبيهات حرجة</p>
                      <p className="text-xl font-bold">1</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
              
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center">
                    <div className="p-2 bg-orange-100 rounded-lg">
                      <AlertTriangle className="h-6 w-6 text-orange-600" />
                    </div>
                    <div className="mr-3">
                      <p className="text-sm text-gray-500">تنبيهات عالية</p>
                      <p className="text-xl font-bold">1</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
              
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center">
                    <div className="p-2 bg-yellow-100 rounded-lg">
                      <AlertTriangle className="h-6 w-6 text-yellow-600" />
                    </div>
                    <div className="mr-3">
                      <p className="text-sm text-gray-500">تنبيهات متوسطة</p>
                      <p className="text-xl font-bold">1</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>

            <Card>
              <CardContent className="p-0">
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">النوع</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">الخطورة</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">الرسالة</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">المستخدم</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">التاريخ</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">الحالة</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">الإجراءات</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-200">
                      {securityAlerts.map((alert) => (
                        <tr key={alert.id} className={alert.resolved ? 'bg-gray-50' : ''}>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <Badge variant={
                              alert.type === 'login' ? 'default' :
                              alert.type === 'data_access' ? 'secondary' :
                              alert.type === 'system' ? 'outline' :
                              'destructive'
                            }>
                              {alert.type === 'login' ? 'تسجيل دخول' :
                               alert.type === 'data_access' ? 'وصول للبيانات' :
                               alert.type === 'system' ? 'نظام' : 'نشاط مشبوه'}
                            </Badge>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <Badge variant={
                              alert.severity === 'critical' ? 'destructive' :
                              alert.severity === 'high' ? 'default' :
                              alert.severity === 'medium' ? 'secondary' : 'outline'
                            }>
                              {alert.severity === 'critical' ? 'حرج' :
                               alert.severity === 'high' ? 'عالي' :
                               alert.severity === 'medium' ? 'متوسط' : 'منخفض'}
                            </Badge>
                          </td>
                          <td className="px-6 py-4 text-sm text-gray-900 max-w-xs">
                            {alert.message}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                            {alert.user || 'N/A'}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            {new Date(alert.timestamp).toLocaleString('ar-IQ')}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <Badge variant={alert.resolved ? 'default' : 'secondary'}>
                              {alert.resolved ? 'محلول' : 'معلق'}
                            </Badge>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                            {!alert.resolved ? (
                              <Button 
                                size="sm" 
                                variant="outline" 
                                onClick={() => resolveAlert(alert.id)}
                              >
                                حل
                              </Button>
                            ) : (
                              <span className="text-sm text-gray-500">تم الحل</span>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* مراقبة النظام */}
          <TabsContent value="system" className="space-y-6">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-lg font-medium">مراقبة النظام</h3>
                <p className="text-sm text-gray-500">مراقبة أداء النظام وموارده</p>
              </div>
              <Button variant="outline" onClick={() => exportData('metrics')}>
                <Download className="h-4 w-4 mr-2" />
                تصدير المقاييس
              </Button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {systemMetrics.map((metric, index) => (
                <Card key={index}>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">{metric.name}</CardTitle>
                    {metric.status === 'critical' ? 
                      <XCircle className="h-4 w-4 text-red-600" /> :
                      metric.status === 'warning' ? 
                      <AlertTriangle className="h-4 w-4 text-yellow-600" /> :
                      <CheckCircle className="h-4 w-4 text-green-600" />
                    }
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">
                      {metric.value} {metric.unit}
                    </div>
                    <Badge 
                      variant={
                        metric.status === 'critical' ? 'destructive' :
                        metric.status === 'warning' ? 'secondary' : 'default'
                      }
                      className="mt-2"
                    >
                      {metric.status === 'critical' ? 'حرج' :
                       metric.status === 'warning' ? 'تحذير' : 'طبيعي'}
                    </Badge>
                  </CardContent>
                </Card>
              ))}
            </div>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Server className="h-5 w-5 mr-2" />
                  حالة الخوادم
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex items-center justify-between p-4 border rounded-lg">
                    <div className="flex items-center space-x-3">
                      <div className="p-2 bg-green-100 rounded-lg">
                        <Server className="h-5 w-5 text-green-600" />
                      </div>
                      <div>
                        <h4 className="font-medium">الخادم الأساسي</h4>
                        <p className="text-sm text-gray-500">192.168.1.100</p>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      <Badge variant="default">نشط</Badge>
                      <span className="text-sm text-gray-500">99.9% وقت التشغيل</span>
                    </div>
                  </div>
                  
                  <div className="flex items-center justify-between p-4 border rounded-lg">
                    <div className="flex items-center space-x-3">
                      <div className="p-2 bg-green-100 rounded-lg">
                        <Database className="h-5 w-5 text-green-600" />
                      </div>
                      <div>
                        <h4 className="font-medium">خادم قاعدة البيانات</h4>
                        <p className="text-sm text-gray-500">192.168.1.101</p>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      <Badge variant="default">نشط</Badge>
                      <span className="text-sm text-gray-500">99.8% وقت التشغيل</span>
                    </div>
                  </div>
                  
                  <div className="flex items-center justify-between p-4 border rounded-lg">
                    <div className="flex items-center space-x-3">
                      <div className="p-2 bg-yellow-100 rounded-lg">
                        <Network className="h-5 w-5 text-yellow-600" />
                      </div>
                      <div>
                        <h4 className="font-medium">خادم التخزين</h4>
                        <p className="text-sm text-gray-500">192.168.1.102</p>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      <Badge variant="secondary">تحذير</Badge>
                      <span className="text-sm text-gray-500">95.2% وقت التشغيل</span>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* النسخ الاحتياطي */}
          <TabsContent value="backup" className="space-y-6">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-lg font-medium">إدارة النسخ الاحتياطية</h3>
                <p className="text-sm text-gray-500">مراقبة وتحكم النسخ الاحتياطية للنظام</p>
              </div>
              <div className="space-x-2">
                <Button variant="outline" onClick={() => exportData('backups')}>
                  <Download className="h-4 w-4 mr-2" />
                  تصدير السجل
                </Button>
                <Button>
                  <Plus className="h-4 w-4 mr-2" />
                  نسخة احتياطية جديدة
                </Button>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center">
                    <div className="p-2 bg-green-100 rounded-lg">
                      <CheckCircle className="h-6 w-6 text-green-600" />
                    </div>
                    <div className="mr-3">
                      <p className="text-sm text-gray-500">النسخ المكتملة</p>
                      <p className="text-xl font-bold">2</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
              
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center">
                    <div className="p-2 bg-blue-100 rounded-lg">
                      <Clock className="h-6 w-6 text-blue-600" />
                    </div>
                    <div className="mr-3">
                      <p className="text-sm text-gray-500">النسخ الجارية</p>
                      <p className="text-xl font-bold">1</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
              
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center">
                    <div className="p-2 bg-yellow-100 rounded-lg">
                      <Clock className="h-6 w-6 text-yellow-600" />
                    </div>
                    <div className="mr-3">
                      <p className="text-sm text-gray-500">النسخ المجدولة</p>
                      <p className="text-xl font-bold">1</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
              
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center">
                    <div className="p-2 bg-red-100 rounded-lg">
                      <XCircle className="h-6 w-6 text-red-600" />
                    </div>
                    <div className="mr-3">
                      <p className="text-sm text-gray-500">النسخ الفاشلة</p>
                      <p className="text-xl font-bold">0</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>

            <Card>
              <CardContent className="p-0">
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">اسم النسخة</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">الحالة</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">الحجم</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">التاريخ</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">المدة</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">الإجراءات</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-200">
                      {backupStatus.map((backup) => (
                        <tr key={backup.id}>
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                            {backup.name}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <Badge variant={
                              backup.status === 'completed' ? 'default' :
                              backup.status === 'running' ? 'secondary' :
                              backup.status === 'failed' ? 'destructive' : 'outline'
                            }>
                              {backup.status === 'completed' ? 'مكتمل' :
                               backup.status === 'running' ? 'جاري التنفيذ' :
                               backup.status === 'failed' ? 'فشل' : 'مجدول'}
                            </Badge>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                            {backup.size}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            {new Date(backup.timestamp).toLocaleString('ar-IQ')}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                            {backup.duration}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                            <div className="flex space-x-2">
                              <Button size="sm" variant="outline">
                                <Download className="h-4 w-4" />
                              </Button>
                              <Button size="sm" variant="outline">
                                <Eye className="h-4 w-4" />
                              </Button>
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

export default SuperAdminDashboard;