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
  Wrench,
  Info,
  ExternalLink
} from 'lucide-react';
import { 
  diagnoseDatabaseIssues, 
  autoFixDatabaseIssues, 
  generateDiagnosisReport,
  DiagnosisResult 
} from '@/utils/diagnoseDatabase';
import { 
  testBasicConnection, 
  testFullConnection, 
  testDatabaseSetup,
  testAndFixDatabase 
} from '@/utils/testDatabaseConnection';

const DatabaseDiagnosis = () => {
  const [isLoading, setIsLoading] = useState(false);
  const [diagnosisResults, setDiagnosisResults] = useState<DiagnosisResult[]>([]);
  const [testResults, setTestResults] = useState<any>(null);
  const [report, setReport] = useState('');

  const runDiagnosis = async () => {
    setIsLoading(true);
    try {
      console.log('🔍 بدء تشخيص قاعدة البيانات...');
      const results = await diagnoseDatabaseIssues();
      setDiagnosisResults(results);
      
      const reportText = generateDiagnosisReport(results);
      setReport(reportText);
      
      console.log('✅ تم التشخيص بنجاح');
    } catch (error) {
      console.error('❌ خطأ في التشخيص:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const runAutoFix = async () => {
    setIsLoading(true);
    try {
      console.log('🔧 بدء الإصلاح التلقائي...');
      const results = await autoFixDatabaseIssues();
      setDiagnosisResults(results);
      
      const reportText = generateDiagnosisReport(results);
      setReport(reportText);
      
      console.log('✅ تم الإصلاح التلقائي');
    } catch (error) {
      console.error('❌ خطأ في الإصلاح:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const runFullTest = async () => {
    setIsLoading(true);
    try {
      console.log('🚀 بدء الاختبار الشامل...');
      const result = await testAndFixDatabase();
      setTestResults(result);
      
      console.log('✅ تم الاختبار الشامل');
    } catch (error) {
      console.error('❌ خطأ في الاختبار:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const getStatusIcon = (success: boolean) => {
    return success ? (
      <CheckCircle className="h-5 w-5 text-green-500" />
    ) : (
      <XCircle className="h-5 w-5 text-red-500" />
    );
  };

  const getStatusBadge = (success: boolean) => {
    return success ? (
      <Badge variant="default" className="bg-green-100 text-green-800">
        نجح
      </Badge>
    ) : (
      <Badge variant="destructive" className="bg-red-100 text-red-800">
        فشل
      </Badge>
    );
  };

  return (
    <div className="container mx-auto px-4 py-8 space-y-6">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-800 mb-2">تشخيص قاعدة البيانات</h1>
        <p className="text-gray-600">فحص وإصلاح مشاكل قاعدة البيانات</p>
      </div>

      {/* Action Buttons */}
      <div className="flex flex-wrap gap-4 justify-center">
        <Button 
          onClick={runDiagnosis} 
          disabled={isLoading}
          className="bg-blue-600 hover:bg-blue-700"
        >
          <Database className="h-4 w-4 mr-2" />
          تشخيص المشاكل
        </Button>
        
        <Button 
          onClick={runAutoFix} 
          disabled={isLoading}
          variant="outline"
          className="border-orange-500 text-orange-600 hover:bg-orange-50"
        >
          <Wrench className="h-4 w-4 mr-2" />
          إصلاح تلقائي
        </Button>
        
        <Button 
          onClick={runFullTest} 
          disabled={isLoading}
          className="bg-green-600 hover:bg-green-700"
        >
          <RefreshCw className="h-4 w-4 mr-2" />
          اختبار شامل
        </Button>
      </div>

      {isLoading && (
        <div className="text-center py-8">
          <RefreshCw className="h-8 w-8 animate-spin mx-auto mb-4 text-blue-600" />
          <p className="text-gray-600">جاري التشخيص...</p>
        </div>
      )}

      {/* Test Results */}
      {testResults && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Database className="h-5 w-5" />
              نتائج الاختبار الشامل
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="flex items-center gap-2">
                {getStatusIcon(testResults.success)}
                <span className="font-medium">حالة الاتصال:</span>
                {getStatusBadge(testResults.success)}
              </div>
              
              <Alert className={testResults.success ? "border-green-200 bg-green-50" : "border-red-200 bg-red-50"}>
                <AlertTriangle className="h-4 w-4" />
                <AlertDescription>
                  {testResults.message}
                </AlertDescription>
              </Alert>

              {testResults.details && (
                <div className="bg-gray-50 p-4 rounded-lg">
                  <h4 className="font-medium mb-2">التفاصيل:</h4>
                  <pre className="text-sm text-gray-600 whitespace-pre-wrap">
                    {JSON.stringify(testResults.details, null, 2)}
                  </pre>
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Diagnosis Results */}
      {diagnosisResults.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Database className="h-5 w-5" />
              نتائج التشخيص
            </CardTitle>
            <CardDescription>
              تفاصيل فحص قاعدة البيانات
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {diagnosisResults.map((result, index) => (
                <div key={index} className="border rounded-lg p-4">
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-2">
                      {getStatusIcon(result.success)}
                      <span className="font-medium">{result.step}</span>
                    </div>
                    {getStatusBadge(result.success)}
                  </div>
                  
                  <p className="text-gray-600 mb-2">{result.message}</p>
                  
                  {result.suggestion && (
                    <div className="bg-blue-50 p-3 rounded-lg">
                      <div className="flex items-start gap-2">
                        <Info className="h-4 w-4 text-blue-600 mt-0.5 flex-shrink-0" />
                        <div>
                          <p className="text-sm font-medium text-blue-800">اقتراح:</p>
                          <p className="text-sm text-blue-700">{result.suggestion}</p>
                        </div>
                      </div>
                    </div>
                  )}
                  
                  {result.details && (
                    <details className="mt-2">
                      <summary className="cursor-pointer text-sm text-gray-500 hover:text-gray-700">
                        عرض التفاصيل
                      </summary>
                      <pre className="mt-2 text-xs bg-gray-100 p-2 rounded overflow-x-auto">
                        {JSON.stringify(result.details, null, 2)}
                      </pre>
                    </details>
                  )}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Report */}
      {report && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <FileText className="h-5 w-5" />
              التقرير المفصل
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="bg-gray-50 p-4 rounded-lg">
              <pre className="whitespace-pre-wrap text-sm text-gray-700">
                {report}
              </pre>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>إجراءات سريعة</CardTitle>
          <CardDescription>روابط مفيدة لإصلاح مشاكل قاعدة البيانات</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Button 
              variant="outline" 
              className="justify-start"
              onClick={() => window.open('https://supabase.com/dashboard', '_blank')}
            >
              <ExternalLink className="h-4 w-4 mr-2" />
              Supabase Dashboard
            </Button>
            
            <Button 
              variant="outline" 
              className="justify-start"
              onClick={() => window.open('https://supabase.com/docs/guides/database', '_blank')}
            >
              <ExternalLink className="h-4 w-4 mr-2" />
              دليل قاعدة البيانات
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default DatabaseDiagnosis;
