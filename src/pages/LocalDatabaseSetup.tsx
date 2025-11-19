import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  Database, 
  CheckCircle, 
  XCircle, 
  AlertTriangle, 
  RefreshCw, 
  Download,
  Upload,
  Settings,
  Info,
  ExternalLink,
  HardDrive,
  Server
} from 'lucide-react';
import { indexedDBApi } from '../api/indexedDBApi';

const LocalDatabaseSetup = () => {
  const [isLoading, setIsLoading] = useState(false);
  const [databaseInfo, setDatabaseInfo] = useState<any>(null);
  const [stats, setStats] = useState<any>(null);
  const [status, setStatus] = useState<'checking' | 'ready' | 'error'>('checking');

  useEffect(() => {
    checkDatabaseStatus();
  }, []);

  const checkDatabaseStatus = async () => {
    setIsLoading(true);
    try {
      // التحقق من معلومات قاعدة البيانات
      const infoResponse = await indexedDBApi.getDatabaseInfo();
      if (infoResponse.success) {
        setDatabaseInfo(infoResponse.data);
        setStatus('ready');
      } else {
        setStatus('error');
      }

      // الحصول على الإحصائيات
      const statsResponse = await indexedDBApi.getStats();
      if (statsResponse.success) {
        setStats(statsResponse.data);
      }
    } catch (error) {
      console.error('خطأ في التحقق من قاعدة البيانات:', error);
      setStatus('error');
    } finally {
      setIsLoading(false);
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString('ar-IQ');
  };

  const getStatusIcon = () => {
    switch (status) {
      case 'checking':
        return <RefreshCw className="h-5 w-5 animate-spin text-blue-500" />;
      case 'ready':
        return <CheckCircle className="h-5 w-5 text-green-500" />;
      case 'error':
        return <XCircle className="h-5 w-5 text-red-500" />;
      default:
        return <AlertTriangle className="h-5 w-5 text-yellow-500" />;
    }
  };

  const getStatusBadge = () => {
    switch (status) {
      case 'checking':
        return <Badge variant="outline" className="bg-blue-50 text-blue-700">جاري الفحص</Badge>;
      case 'ready':
        return <Badge variant="default" className="bg-green-100 text-green-800">جاهز</Badge>;
      case 'error':
        return <Badge variant="destructive" className="bg-red-100 text-red-800">خطأ</Badge>;
      default:
        return <Badge variant="outline" className="bg-yellow-50 text-yellow-700">غير معروف</Badge>;
    }
  };

  const exportDatabase = () => {
    // في التطبيق الحقيقي، يمكن إضافة وظيفة تصدير قاعدة البيانات
    alert('وظيفة التصدير قيد التطوير');
  };

  const importDatabase = () => {
    // في التطبيق الحقيقي، يمكن إضافة وظيفة استيراد قاعدة البيانات
    alert('وظيفة الاستيراد قيد التطوير');
  };

  return (
    <div className="container mx-auto px-4 py-8 space-y-6">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-800 mb-2">إعداد قاعدة البيانات المحلية</h1>
        <p className="text-gray-600">إدارة قاعدة البيانات المحلية بدون الحاجة لـ Supabase</p>
      </div>

      {/* Database Status */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            {getStatusIcon()}
            حالة قاعدة البيانات
          </CardTitle>
          <CardDescription>
            معلومات عن قاعدة البيانات المحلية
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="font-medium">الحالة:</span>
              {getStatusBadge()}
            </div>
            
            {databaseInfo && (
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">مسار الملف:</span>
                  <span className="text-sm font-mono bg-gray-100 px-2 py-1 rounded">
                    {databaseInfo.path}
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">حجم الملف:</span>
                  <span className="text-sm font-medium">
                    {formatFileSize(databaseInfo.size)}
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">آخر تعديل:</span>
                  <span className="text-sm">
                    {formatDate(databaseInfo.lastModified)}
                  </span>
                </div>
              </div>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Database Statistics */}
      {stats && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Server className="h-5 w-5" />
              إحصائيات قاعدة البيانات
            </CardTitle>
            <CardDescription>
              عدد السجلات في كل جدول
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="text-center p-4 bg-blue-50 rounded-lg">
                <div className="text-2xl font-bold text-blue-600">{stats.users}</div>
                <div className="text-sm text-blue-800">المستخدمين</div>
              </div>
              <div className="text-center p-4 bg-green-50 rounded-lg">
                <div className="text-2xl font-bold text-green-600">{stats.tests}</div>
                <div className="text-sm text-green-800">الفحوصات</div>
              </div>
              <div className="text-center p-4 bg-purple-50 rounded-lg">
                <div className="text-2xl font-bold text-purple-600">{stats.results}</div>
                <div className="text-sm text-purple-800">النتائج</div>
              </div>
              <div className="text-center p-4 bg-orange-50 rounded-lg">
                <div className="text-2xl font-bold text-orange-600">{stats.notifications}</div>
                <div className="text-sm text-orange-800">الإشعارات</div>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Database Actions */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Settings className="h-5 w-5" />
            إجراءات قاعدة البيانات
          </CardTitle>
          <CardDescription>
            أدوات إدارة قاعدة البيانات المحلية
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Button 
              onClick={checkDatabaseStatus}
              disabled={isLoading}
              className="w-full"
            >
              <RefreshCw className="h-4 w-4 mr-2" />
              تحديث الحالة
            </Button>
            
            <Button 
              onClick={exportDatabase}
              variant="outline"
              className="w-full"
            >
              <Download className="h-4 w-4 mr-2" />
              تصدير قاعدة البيانات
            </Button>
            
            <Button 
              onClick={importDatabase}
              variant="outline"
              className="w-full"
            >
              <Upload className="h-4 w-4 mr-2" />
              استيراد قاعدة البيانات
            </Button>
            
            <Button 
              onClick={() => window.open('https://sqlitebrowser.org/', '_blank')}
              variant="outline"
              className="w-full"
            >
              <ExternalLink className="h-4 w-4 mr-2" />
              فتح في SQLite Browser
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Database Information */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Info className="h-5 w-5" />
            معلومات تقنية
          </CardTitle>
          <CardDescription>
            تفاصيل تقنية عن قاعدة البيانات المحلية
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <Alert>
              <HardDrive className="h-4 w-4" />
              <AlertDescription>
                <strong>نوع قاعدة البيانات:</strong> SQLite 3
                <br />
                <strong>الموقع:</strong> محلي (Local)
                <br />
                <strong>المزايا:</strong> سريع، خفيف، لا يحتاج خادم منفصل
                <br />
                <strong>القيود:</strong> مناسب للتطوير والاختبار، قد يحتاج ترقية للإنتاج
              </AlertDescription>
            </Alert>

            <div className="bg-gray-50 p-4 rounded-lg">
              <h4 className="font-medium mb-2">الجداول المتاحة:</h4>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-2 text-sm">
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                  <span>users</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                  <span>medical_tests</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 bg-purple-500 rounded-full"></div>
                  <span>test_results</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 bg-orange-500 rounded-full"></div>
                  <span>health_metrics</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 bg-red-500 rounded-full"></div>
                  <span>notifications</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 bg-yellow-500 rounded-full"></div>
                  <span>subscriptions</span>
                </div>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>إجراءات سريعة</CardTitle>
          <CardDescription>روابط مفيدة لإدارة قاعدة البيانات المحلية</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Button 
              variant="outline" 
              className="justify-start"
              onClick={() => window.open('https://sqlite.org/', '_blank')}
            >
              <ExternalLink className="h-4 w-4 mr-2" />
              SQLite Official Website
            </Button>
            
            <Button 
              variant="outline" 
              className="justify-start"
              onClick={() => window.open('https://sqlitebrowser.org/', '_blank')}
            >
              <ExternalLink className="h-4 w-4 mr-2" />
              DB Browser for SQLite
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default LocalDatabaseSetup;
