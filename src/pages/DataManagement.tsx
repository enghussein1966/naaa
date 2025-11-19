import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Badge } from '@/components/ui/badge';
import { 
  Database, 
  Download, 
  Upload, 
  Trash2, 
  RefreshCw, 
  Search,
  Filter,
  FileText,
  BarChart3,
  Settings,
  Shield,
  Archive,
  AlertTriangle,
  CheckCircle,
  XCircle
} from 'lucide-react';
import { supabase } from '@/integrations/supabase/client';
import { Tables } from '@/integrations/supabase/types';

interface DataBackup {
  id: string;
  name: string;
  size: string;
  createdAt: string;
  type: 'full' | 'incremental' | 'custom';
}

interface DataExport {
  tables: string[];
  format: 'csv' | 'json' | 'sql';
  includeMetadata: boolean;
}

const DataManagement = () => {
  const [backups, setBackups] = useState<DataBackup[]>([]);
  const [exportConfig, setExportConfig] = useState<DataExport>({
    tables: [],
    format: 'csv',
    includeMetadata: true
  });
  const [loading, setLoading] = useState(false);
  const [selectedTables, setSelectedTables] = useState<string[]>([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [activeTab, setActiveTab] = useState('overview');

  const availableTables = [
    { id: 'profiles', name: 'الملفات الشخصية', count: 0 },
    { id: 'medical_tests', name: 'الفحوصات الطبية', count: 0 },
    { id: 'test_results', name: 'نتائج الفحوصات', count: 0 },
    { id: 'health_metrics', name: 'المؤشرات الصحية', count: 0 },
    { id: 'notifications', name: 'الإشعارات', count: 0 },
    { id: 'subscriptions', name: 'الاشتراكات', count: 0 }
  ];

  useEffect(() => {
    loadTableCounts();
    loadBackups();
  }, []);

  const loadTableCounts = async () => {
    try {
      const counts = await Promise.all(
        availableTables.map(async (table) => {
          const { count } = await supabase
            .from(table.id as any)
            .select('*', { count: 'exact', head: true });
          return { ...table, count: count || 0 };
        })
      );
      // Update availableTables with counts
    } catch (error) {
      console.error('خطأ في تحميل عدد السجلات:', error);
    }
  };

  const loadBackups = async () => {
    // محاكاة بيانات النسخ الاحتياطية
    setBackups([
      {
        id: '1',
        name: 'نسخة احتياطية كاملة - 2024-01-15',
        size: '2.5 MB',
        createdAt: '2024-01-15T10:30:00Z',
        type: 'full'
      },
      {
        id: '2',
        name: 'نسخة احتياطية تزايدية - 2024-01-16',
        size: '150 KB',
        createdAt: '2024-01-16T14:20:00Z',
        type: 'incremental'
      }
    ]);
  };

  const exportData = async () => {
    setLoading(true);
    try {
      const selectedTableIds = selectedTables.length > 0 ? selectedTables : availableTables.map(t => t.id);
      
      for (const tableId of selectedTableIds) {
        const { data, error } = await supabase
          .from(tableId as any)
          .select('*');

        if (error) throw error;

        let content = '';
        const filename = `${tableId}_export_${new Date().toISOString().split('T')[0]}`;

        if (exportConfig.format === 'csv') {
          content = convertToCSV(data || []);
        } else if (exportConfig.format === 'json') {
          content = JSON.stringify(data, null, 2);
        } else if (exportConfig.format === 'sql') {
          content = convertToSQL(data || [], tableId);
        }

        const blob = new Blob([content], { 
          type: exportConfig.format === 'json' ? 'application/json' : 'text/plain' 
        });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${filename}.${exportConfig.format}`;
        a.click();
        window.URL.revokeObjectURL(url);
      }
    } catch (error) {
      console.error('خطأ في تصدير البيانات:', error);
    } finally {
      setLoading(false);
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

  const convertToSQL = (data: any[], tableName: string) => {
    if (data.length === 0) return `-- No data in ${tableName}\n`;
    
    const headers = Object.keys(data[0]);
    let sql = `-- Export for table: ${tableName}\n`;
    sql += `-- Generated on: ${new Date().toISOString()}\n\n`;
    
    for (const row of data) {
      const values = headers.map(header => {
        const value = row[header];
        if (value === null) return 'NULL';
        if (typeof value === 'string') return `'${value.replace(/'/g, "''")}'`;
        return value;
      });
      
      sql += `INSERT INTO ${tableName} (${headers.join(', ')}) VALUES (${values.join(', ')});\n`;
    }
    
    return sql;
  };

  const createBackup = async () => {
    setLoading(true);
    try {
      // محاكاة إنشاء نسخة احتياطية
      const backupName = `نسخة احتياطية - ${new Date().toLocaleString('ar-IQ')}`;
      const newBackup: DataBackup = {
        id: Date.now().toString(),
        name: backupName,
        size: '1.2 MB',
        createdAt: new Date().toISOString(),
        type: 'full'
      };
      
      setBackups(prev => [newBackup, ...prev]);
    } catch (error) {
      console.error('خطأ في إنشاء النسخة الاحتياطية:', error);
    } finally {
      setLoading(false);
    }
  };

  const deleteBackup = async (backupId: string) => {
    setBackups(prev => prev.filter(backup => backup.id !== backupId));
  };

  const restoreBackup = async (backupId: string) => {
    setLoading(true);
    try {
      // محاكاة استعادة النسخة الاحتياطية
      console.log('استعادة النسخة الاحتياطية:', backupId);
    } catch (error) {
      console.error('خطأ في استعادة النسخة الاحتياطية:', error);
    } finally {
      setLoading(false);
    }
  };

  const clearTable = async (tableName: string) => {
    if (!confirm(`هل أنت متأكد من حذف جميع البيانات من جدول ${tableName}؟`)) {
      return;
    }

    setLoading(true);
    try {
      const { error } = await supabase
        .from(tableName as any)
        .delete()
        .neq('id', '00000000-0000-0000-0000-000000000000'); // حذف جميع السجلات

      if (error) throw error;
      
      await loadTableCounts();
    } catch (error) {
      console.error('خطأ في حذف البيانات:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">إدارة البيانات</h1>
            <p className="text-gray-600">إدارة شاملة لقاعدة البيانات والنسخ الاحتياطية</p>
          </div>
          <div className="flex space-x-2">
            <Button onClick={loadTableCounts} variant="outline">
              <RefreshCw className="h-4 w-4 mr-2" />
              تحديث
            </Button>
            <Button onClick={createBackup} disabled={loading}>
              <Archive className="h-4 w-4 mr-2" />
              إنشاء نسخة احتياطية
            </Button>
          </div>
        </div>

        {/* التبويبات */}
        <Tabs value={activeTab} onValueChange={setActiveTab}>
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="overview">نظرة عامة</TabsTrigger>
            <TabsTrigger value="export">تصدير البيانات</TabsTrigger>
            <TabsTrigger value="backup">النسخ الاحتياطية</TabsTrigger>
            <TabsTrigger value="maintenance">الصيانة</TabsTrigger>
          </TabsList>

          {/* نظرة عامة */}
          <TabsContent value="overview" className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {availableTables.map((table) => (
                <Card key={table.id}>
                  <CardHeader>
                    <CardTitle className="flex items-center justify-between">
                      <span className="text-lg">{table.name}</span>
                      <Badge variant="outline">{table.count} سجل</Badge>
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="flex space-x-2">
                      <Button size="sm" variant="outline" onClick={() => exportData()}>
                        <Download className="h-4 w-4 mr-1" />
                        تصدير
                      </Button>
                      <Button 
                        size="sm" 
                        variant="destructive" 
                        onClick={() => clearTable(table.id)}
                        disabled={loading}
                      >
                        <Trash2 className="h-4 w-4 mr-1" />
                        حذف
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          {/* تصدير البيانات */}
          <TabsContent value="export" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>إعدادات التصدير</CardTitle>
                <CardDescription>
                  اختر الجداول والصيغة المطلوبة لتصدير البيانات
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                {/* اختيار الجداول */}
                <div>
                  <Label className="text-base font-medium">الجداول المطلوبة</Label>
                  <div className="mt-2 grid grid-cols-2 md:grid-cols-3 gap-4">
                    {availableTables.map((table) => (
                      <div key={table.id} className="flex items-center space-x-2">
                        <input
                          type="checkbox"
                          id={table.id}
                          checked={selectedTables.includes(table.id)}
                          onChange={(e) => {
                            if (e.target.checked) {
                              setSelectedTables([...selectedTables, table.id]);
                            } else {
                              setSelectedTables(selectedTables.filter(id => id !== table.id));
                            }
                          }}
                          className="rounded"
                        />
                        <Label htmlFor={table.id} className="text-sm">
                          {table.name} ({table.count})
                        </Label>
                      </div>
                    ))}
                  </div>
                </div>

                {/* صيغة التصدير */}
                <div>
                  <Label className="text-base font-medium">صيغة التصدير</Label>
                  <Select 
                    value={exportConfig.format} 
                    onValueChange={(value: 'csv' | 'json' | 'sql') => 
                      setExportConfig({...exportConfig, format: value})
                    }
                  >
                    <SelectTrigger className="w-48">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="csv">CSV</SelectItem>
                      <SelectItem value="json">JSON</SelectItem>
                      <SelectItem value="sql">SQL</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                {/* خيارات إضافية */}
                <div className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    id="includeMetadata"
                    checked={exportConfig.includeMetadata}
                    onChange={(e) => 
                      setExportConfig({...exportConfig, includeMetadata: e.target.checked})
                    }
                    className="rounded"
                  />
                  <Label htmlFor="includeMetadata">تضمين البيانات الوصفية</Label>
                </div>

                <Button onClick={exportData} disabled={loading} className="w-full">
                  {loading ? (
                    <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                  ) : (
                    <Download className="h-4 w-4 mr-2" />
                  )}
                  تصدير البيانات
                </Button>
              </CardContent>
            </Card>
          </TabsContent>

          {/* النسخ الاحتياطية */}
          <TabsContent value="backup" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* قائمة النسخ الاحتياطية */}
              <Card>
                <CardHeader>
                  <CardTitle>النسخ الاحتياطية المتاحة</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {backups.map((backup) => (
                      <div key={backup.id} className="flex items-center justify-between p-4 border rounded-lg">
                        <div className="flex-1">
                          <h4 className="font-medium">{backup.name}</h4>
                          <div className="flex items-center space-x-4 text-sm text-gray-500">
                            <span>{backup.size}</span>
                            <span>{new Date(backup.createdAt).toLocaleDateString('ar-IQ')}</span>
                            <Badge variant="outline">
                              {backup.type === 'full' ? 'كاملة' : 
                               backup.type === 'incremental' ? 'تزايدية' : 'مخصصة'}
                            </Badge>
                          </div>
                        </div>
                        <div className="flex space-x-2">
                          <Button size="sm" variant="outline" onClick={() => restoreBackup(backup.id)}>
                            استعادة
                          </Button>
                          <Button 
                            size="sm" 
                            variant="destructive" 
                            onClick={() => deleteBackup(backup.id)}
                          >
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>

              {/* إعدادات النسخ الاحتياطية */}
              <Card>
                <CardHeader>
                  <CardTitle>إعدادات النسخ الاحتياطية</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div>
                    <Label>نوع النسخة الاحتياطية</Label>
                    <Select defaultValue="full">
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="full">نسخة كاملة</SelectItem>
                        <SelectItem value="incremental">نسخة تزايدية</SelectItem>
                        <SelectItem value="custom">نسخة مخصصة</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>

                  <div>
                    <Label>تضمين البيانات</Label>
                    <div className="mt-2 space-y-2">
                      {availableTables.map((table) => (
                        <div key={table.id} className="flex items-center space-x-2">
                          <input type="checkbox" id={`backup-${table.id}`} defaultChecked className="rounded" />
                          <Label htmlFor={`backup-${table.id}`} className="text-sm">
                            {table.name}
                          </Label>
                        </div>
                      ))}
                    </div>
                  </div>

                  <Button onClick={createBackup} disabled={loading} className="w-full">
                    <Archive className="h-4 w-4 mr-2" />
                    إنشاء نسخة احتياطية
                  </Button>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          {/* الصيانة */}
          <TabsContent value="maintenance" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* تنظيف البيانات */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Trash2 className="h-5 w-5 mr-2" />
                    تنظيف البيانات
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <Alert>
                    <AlertTriangle className="h-4 w-4" />
                    <AlertDescription>
                      احذر: هذه العمليات لا يمكن التراجع عنها
                    </AlertDescription>
                  </Alert>

                  <div className="space-y-2">
                    <Button 
                      variant="destructive" 
                      className="w-full"
                      onClick={() => clearTable('notifications')}
                    >
                      حذف الإشعارات القديمة
                    </Button>
                    <Button 
                      variant="destructive" 
                      className="w-full"
                      onClick={() => clearTable('health_metrics')}
                    >
                      حذف المؤشرات القديمة
                    </Button>
                    <Button 
                      variant="destructive" 
                      className="w-full"
                      onClick={() => {
                        if (confirm('هل أنت متأكد من حذف جميع البيانات؟')) {
                          // حذف جميع البيانات
                        }
                      }}
                    >
                      حذف جميع البيانات
                    </Button>
                  </div>
                </CardContent>
              </Card>

              {/* إحصائيات النظام */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <BarChart3 className="h-5 w-5 mr-2" />
                    إحصائيات النظام
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {availableTables.map((table) => (
                      <div key={table.id} className="flex items-center justify-between">
                        <span className="text-sm">{table.name}</span>
                        <Badge variant="outline">{table.count} سجل</Badge>
                      </div>
                    ))}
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

export default DataManagement;
