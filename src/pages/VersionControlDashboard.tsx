import React, { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  GitBranch,
  GitCommit,
  Clock,
  CheckCircle,
  AlertTriangle,
  XCircle,
  Download,
  Upload,
  RefreshCw,
  Search,
  Filter,
  Eye,
  Play,
  RotateCcw,
  Database,
  Code,
  FileText,
  Settings,
  Server
} from 'lucide-react';

interface Version {
  id: string;
  version: string;
  type: 'code' | 'data' | 'config';
  status: 'active' | 'rollback' | 'pending' | 'failed';
  deployedAt: string;
  deployedBy: string;
  changes: string[];
  size: string;
  rollbackAvailable: boolean;
}

interface Deployment {
  id: string;
  version: string;
  status: 'success' | 'failed' | 'in_progress' | 'pending';
  startedAt: string;
  completedAt: string;
  duration: string;
  deployedBy: string;
  environment: 'production' | 'staging' | 'development';
}

const VersionControlDashboard = () => {
  const [versions, setVersions] = useState<Version[]>([
    {
      id: '1',
      version: 'v2.1.5',
      type: 'code',
      status: 'active',
      deployedAt: '2025-11-03 10:30:00',
      deployedBy: 'admin@example.com',
      changes: [
        'تحسين أداء محرك الذكاء الاصطناعي',
        'إصلاح مشكلة في تحميل الصور',
        'تحديث واجهة المستخدم'
      ],
      size: '24.5 MB',
      rollbackAvailable: true
    },
    {
      id: '2',
      version: 'v2.1.4',
      type: 'data',
      status: 'rollback',
      deployedAt: '2025-11-01 14:15:00',
      deployedBy: 'admin@example.com',
      changes: [
        'تحديث قاعدة البيانات الطبية',
        'إضافة أنواع فحوصات جديدة'
      ],
      size: '18.2 MB',
      rollbackAvailable: false
    },
    {
      id: '3',
      version: 'v2.1.3',
      type: 'code',
      status: 'active',
      deployedAt: '2025-10-28 09:45:00',
      deployedBy: 'dev.team@example.com',
      changes: [
        'تحسين خوارزمية التحليل',
        'إضافة دعم للغة الفرنسية',
        'تحسين نظام الإشعارات'
      ],
      size: '32.1 MB',
      rollbackAvailable: true
    },
    {
      id: '4',
      version: 'v2.1.2',
      type: 'config',
      status: 'active',
      deployedAt: '2025-10-25 16:20:00',
      deployedBy: 'ops.team@example.com',
      changes: [
        'تحديث إعدادات الأمان',
        'تحسين أداء قاعدة البيانات'
      ],
      size: '2.3 MB',
      rollbackAvailable: true
    },
    {
      id: '5',
      version: 'v2.1.1',
      type: 'code',
      status: 'active',
      deployedAt: '2025-10-20 11:30:00',
      deployedBy: 'admin@example.com',
      changes: [
        'إصلاح مشكلة تسجيل الدخول',
        'تحسين نظام الدفع',
        'تحديث واجهة المشرف'
      ],
      size: '28.7 MB',
      rollbackAvailable: true
    }
  ]);

  const [deployments, setDeployments] = useState<Deployment[]>([
    {
      id: '1',
      version: 'v2.1.5',
      status: 'success',
      startedAt: '2025-11-03 10:00:00',
      completedAt: '2025-11-03 10:30:00',
      duration: '30 دقيقة',
      deployedBy: 'admin@example.com',
      environment: 'production'
    },
    {
      id: '2',
      version: 'v2.1.4',
      status: 'failed',
      startedAt: '2025-11-01 14:00:00',
      completedAt: '2025-11-01 14:15:00',
      duration: '15 دقيقة',
      deployedBy: 'admin@example.com',
      environment: 'production'
    },
    {
      id: '3',
      version: 'v2.1.3',
      status: 'success',
      startedAt: '2025-10-28 09:00:00',
      completedAt: '2025-10-28 09:45:00',
      duration: '45 دقيقة',
      deployedBy: 'dev.team@example.com',
      environment: 'production'
    },
    {
      id: '4',
      version: 'v2.1.2',
      status: 'success',
      startedAt: '2025-10-25 16:00:00',
      completedAt: '2025-10-25 16:20:00',
      duration: '20 دقيقة',
      deployedBy: 'ops.team@example.com',
      environment: 'production'
    },
    {
      id: '5',
      version: 'v2.1.1',
      status: 'success',
      startedAt: '2025-10-20 11:00:00',
      completedAt: '2025-10-20 11:30:00',
      duration: '30 دقيقة',
      deployedBy: 'admin@example.com',
      environment: 'production'
    }
  ]);

  const [selectedTab, setSelectedTab] = useState('versions');
  const [searchTerm, setSearchTerm] = useState('');

  const rollbackVersion = (versionId: string) => {
    // في تطبيق حقيقي، هذا سيتصل بواجهة برمجة التطبيقات لتنفيذ التراجع
    console.log(`Rolling back to version ${versionId}`);
    
    // تحديث حالة الإصدارات
    setVersions(versions.map(version => 
      version.id === versionId 
        ? { ...version, status: 'active' } 
        : version.status === 'active' 
          ? { ...version, status: 'rollback' } 
          : version
    ));
    
    // إضافة نشر جديد للسجل
    const versionToRollback = versions.find(v => v.id === versionId);
    if (versionToRollback) {
      const newDeployment: Deployment = {
        id: (deployments.length + 1).toString(),
        version: versionToRollback.version,
        status: 'success',
        startedAt: new Date().toISOString().replace('T', ' ').substring(0, 19),
        completedAt: new Date().toISOString().replace('T', ' ').substring(0, 19),
        duration: '25 دقيقة',
        deployedBy: 'admin@example.com',
        environment: 'production'
      };
      
      setDeployments([newDeployment, ...deployments]);
    }
  };

  const deployNewVersion = () => {
    // في تطبيق حقيقي، هذا سيتصل بواجهة برمجة التطبيقات لنشر إصدار جديد
    console.log('Deploying new version');
    
    // إضافة إصدار جديد
    const newVersion: Version = {
      id: (versions.length + 1).toString(),
      version: `v2.1.${versions.length + 1}`,
      type: 'code',
      status: 'active',
      deployedAt: new Date().toISOString().replace('T', ' ').substring(0, 19),
      deployedBy: 'admin@example.com',
      changes: [
        'تحسينات أداء جديدة',
        'إصلاحات أمنية',
        'تحديثات واجهة المستخدم'
      ],
      size: '35.2 MB',
      rollbackAvailable: true
    };
    
    setVersions([newVersion, ...versions]);
    
    // إضافة نشر جديد
    const newDeployment: Deployment = {
      id: (deployments.length + 1).toString(),
      version: newVersion.version,
      status: 'success',
      startedAt: new Date().toISOString().replace('T', ' ').substring(0, 19),
      completedAt: new Date().toISOString().replace('T', ' ').substring(0, 19),
      duration: '32 دقيقة',
      deployedBy: 'admin@example.com',
      environment: 'production'
    };
    
    setDeployments([newDeployment, ...deployments]);
  };

  const filteredVersions = versions.filter(version =>
    version.version.toLowerCase().includes(searchTerm.toLowerCase()) ||
    version.changes.some(change => change.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">نظام التحكم في الإصدارات</h1>
            <p className="text-gray-600">إدارة الإصدارات والتحكم في التراجع</p>
          </div>
          <div className="flex space-x-2">
            <Button onClick={deployNewVersion}>
              <Upload className="h-4 w-4 mr-2" />
              نشر إصدار جديد
            </Button>
            <Button variant="outline">
              <RefreshCw className="h-4 w-4 mr-2" />
              تحديث
            </Button>
          </div>
        </div>

        {/* إحصائيات سريعة */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">الإصدارات النشطة</CardTitle>
              <CheckCircle className="h-4 w-4 text-green-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {versions.filter(v => v.status === 'active').length}
              </div>
              <p className="text-xs text-muted-foreground">من أصل {versions.length} إصدار</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">الإصدارات المتاحة للتراجع</CardTitle>
              <RotateCcw className="h-4 w-4 text-blue-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {versions.filter(v => v.rollbackAvailable).length}
              </div>
              <p className="text-xs text-muted-foreground">يمكن التراجع إليها</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">النشر الناجح</CardTitle>
              <CheckCircle className="h-4 w-4 text-green-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {deployments.filter(d => d.status === 'success').length}
              </div>
              <p className="text-xs text-muted-foreground">من أصل {deployments.length} نشر</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">آخر تحديث</CardTitle>
              <Clock className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {new Date().toLocaleDateString('ar-IQ')}
              </div>
              <p className="text-xs text-muted-foreground">النسخة الحالية: v2.1.5</p>
            </CardContent>
          </Card>
        </div>

        {/* التبويبات الرئيسية */}
        <Tabs value={selectedTab} onValueChange={setSelectedTab}>
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="versions">الإصدارات</TabsTrigger>
            <TabsTrigger value="deployments">سجل النشر</TabsTrigger>
            <TabsTrigger value="settings">الإعدادات</TabsTrigger>
          </TabsList>

          {/* الإصدارات */}
          <TabsContent value="versions" className="space-y-6">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                <div className="relative">
                  <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                  <Input
                    placeholder="البحث في الإصدارات..."
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                    className="pl-10 w-64"
                  />
                </div>
                <Button variant="outline">
                  <Filter className="h-4 w-4 mr-2" />
                  تصفية
                </Button>
              </div>
            </div>

            <Card>
              <CardContent className="p-0">
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">الإصدار</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">النوع</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">الحالة</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">التاريخ</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">المطور</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">التغييرات</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">الإجراءات</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-200">
                      {filteredVersions.map((version) => (
                        <tr key={version.id} className={version.status === 'active' ? 'bg-green-50' : ''}>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <div className="flex items-center">
                              <GitBranch className="h-4 w-4 text-gray-500 mr-2" />
                              <div>
                                <div className="text-sm font-medium text-gray-900">
                                  {version.version}
                                </div>
                                <div className="text-sm text-gray-500">
                                  {version.size}
                                </div>
                              </div>
                            </div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <Badge variant={
                              version.type === 'code' ? 'default' :
                              version.type === 'data' ? 'secondary' :
                              'outline'
                            }>
                              {version.type === 'code' ? 'كود' :
                               version.type === 'data' ? 'بيانات' : 'إعدادات'}
                            </Badge>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <Badge variant={
                              version.status === 'active' ? 'default' :
                              version.status === 'rollback' ? 'destructive' :
                              version.status === 'pending' ? 'secondary' : 'outline'
                            }>
                              {version.status === 'active' ? 'نشط' :
                               version.status === 'rollback' ? 'تم التراجع' :
                               version.status === 'pending' ? 'معلق' : 'فشل'}
                            </Badge>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            {new Date(version.deployedAt).toLocaleString('ar-IQ')}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                            {version.deployedBy}
                          </td>
                          <td className="px-6 py-4 text-sm text-gray-900 max-w-xs">
                            <ul className="list-disc list-inside space-y-1">
                              {version.changes.slice(0, 2).map((change, index) => (
                                <li key={index}>{change}</li>
                              ))}
                              {version.changes.length > 2 && (
                                <li className="text-gray-500">+{version.changes.length - 2} تغييرات أخرى</li>
                              )}
                            </ul>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                            <div className="flex space-x-2">
                              <Button size="sm" variant="outline">
                                <Eye className="h-4 w-4" />
                              </Button>
                              {version.rollbackAvailable && version.status !== 'active' && (
                                <Button 
                                  size="sm" 
                                  variant="outline" 
                                  onClick={() => rollbackVersion(version.id)}
                                >
                                  <RotateCcw className="h-4 w-4" />
                                </Button>
                              )}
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

          {/* سجل النشر */}
          <TabsContent value="deployments" className="space-y-6">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-lg font-medium">سجل عمليات النشر</h3>
                <p className="text-sm text-gray-500">جميع عمليات النشر السابقة والنظامية</p>
              </div>
              <Button variant="outline">
                <Download className="h-4 w-4 mr-2" />
                تصدير السجل
              </Button>
            </div>

            <Card>
              <CardContent className="p-0">
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">الإصدار</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">الحالة</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">البيئة</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">تاريخ البدء</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">تاريخ الانتهاء</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">المدة</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">المطور</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-200">
                      {deployments.map((deployment) => (
                        <tr key={deployment.id}>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <div className="flex items-center">
                              <GitCommit className="h-4 w-4 text-gray-500 mr-2" />
                              <span className="text-sm font-medium text-gray-900">
                                {deployment.version}
                              </span>
                            </div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <Badge variant={
                              deployment.status === 'success' ? 'default' :
                              deployment.status === 'failed' ? 'destructive' :
                              deployment.status === 'in_progress' ? 'secondary' : 'outline'
                            }>
                              {deployment.status === 'success' ? 'ناجح' :
                               deployment.status === 'failed' ? 'فشل' :
                               deployment.status === 'in_progress' ? 'جاري التنفيذ' : 'معلق'}
                            </Badge>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <Badge variant={
                              deployment.environment === 'production' ? 'default' :
                              deployment.environment === 'staging' ? 'secondary' : 'outline'
                            }>
                              {deployment.environment === 'production' ? 'إنتاج' :
                               deployment.environment === 'staging' ? 'اختبار' : 'تطوير'}
                            </Badge>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            {new Date(deployment.startedAt).toLocaleString('ar-IQ')}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            {new Date(deployment.completedAt).toLocaleString('ar-IQ')}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                            {deployment.duration}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                            {deployment.deployedBy}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* الإعدادات */}
          <TabsContent value="settings" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>إعدادات التحكم في الإصدارات</CardTitle>
                <CardDescription>
                  تكوين سياسات النشر والتراجع
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div className="space-y-4">
                    <h3 className="text-lg font-medium">سياسات النشر</h3>
                    
                    <div className="space-y-4">
                      <div className="flex items-center justify-between">
                        <Label htmlFor="auto-rollback">التراجع التلقائي عند الفشل</Label>
                        <Button variant="outline" size="sm">تفعيل</Button>
                      </div>
                      
                      <div className="flex items-center justify-between">
                        <Label htmlFor="backup-before-deploy">نسخ احتياطي قبل النشر</Label>
                        <Button variant="default" size="sm">مفعل</Button>
                      </div>
                      
                      <div className="flex items-center justify-between">
                        <Label htmlFor="health-check">فحص الصحة بعد النشر</Label>
                        <Button variant="default" size="sm">مفعل</Button>
                      </div>
                    </div>
                  </div>
                  
                  <div className="space-y-4">
                    <h3 className="text-lg font-medium">إعدادات النسخ الاحتياطية</h3>
                    
                    <div className="space-y-4">
                      <div className="flex items-center justify-between">
                        <Label htmlFor="auto-backup">نسخ احتياطي تلقائي</Label>
                        <Button variant="default" size="sm">مفعل</Button>
                      </div>
                      
                      <div className="space-y-2">
                        <Label>تكرار النسخ الاحتياطية</Label>
                        <select className="w-full p-2 border rounded">
                          <option>يومي</option>
                          <option>أسبوعي</option>
                          <option>شهري</option>
                        </select>
                      </div>
                      
                      <div className="space-y-2">
                        <Label>الاحتفاظ بالنسخ الاحتياطية</Label>
                        <select className="w-full p-2 border rounded">
                          <option>30 يوم</option>
                          <option>90 يوم</option>
                          <option>180 يوم</option>
                          <option>للأبد</option>
                        </select>
                      </div>
                    </div>
                  </div>
                </div>
                
                <div className="border-t pt-6">
                  <h3 className="text-lg font-medium mb-4">إعدادات البيئة</h3>
                  
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <Card>
                      <CardHeader>
                        <CardTitle className="flex items-center">
                          <Server className="h-5 w-5 mr-2" />
                          بيئة الإنتاج
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-2">
                          <p className="text-sm">الخوادم: 3</p>
                          <p className="text-sm">الحالة: نشط</p>
                          <p className="text-sm">آخر تحديث: اليوم</p>
                        </div>
                      </CardContent>
                    </Card>
                    
                    <Card>
                      <CardHeader>
                        <CardTitle className="flex items-center">
                          <Server className="h-5 w-5 mr-2" />
                          بيئة الاختبار
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-2">
                          <p className="text-sm">الخوادم: 2</p>
                          <p className="text-sm">الحالة: نشط</p>
                          <p className="text-sm">آخر تحديث: أمس</p>
                        </div>
                      </CardContent>
                    </Card>
                    
                    <Card>
                      <CardHeader>
                        <CardTitle className="flex items-center">
                          <Server className="h-5 w-5 mr-2" />
                          بيئة التطوير
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-2">
                          <p className="text-sm">الخوادم: 1</p>
                          <p className="text-sm">الحالة: نشط</p>
                          <p className="text-sm">آخر تحديث: قبل 3 أيام</p>
                        </div>
                      </CardContent>
                    </Card>
                  </div>
                </div>
                
                <div className="flex justify-end space-x-2">
                  <Button variant="outline">إلغاء</Button>
                  <Button>حفظ الإعدادات</Button>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

export default VersionControlDashboard;