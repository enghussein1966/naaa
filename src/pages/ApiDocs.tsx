import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Input } from '@/components/ui/input';
import { 
  Globe, 
  Code, 
  Key, 
  FileText,
  Copy,
  Eye,
  EyeOff,
  CheckCircle,
  AlertCircle,
  Terminal,
  Download,
  RefreshCw,
  ShieldCheck,
  X,
  PlusCircle,
} from 'lucide-react';

const ApiDocs = () => {
  const [selectedEndpoint, setSelectedEndpoint] = useState('auth');
  const [apiKey, setApiKey] = useState('sk-live-abc123def456...');
  const [showApiKey, setShowApiKey] = useState(false);
  const [copySuccess, setCopySuccess] = useState('');
  const [testResponse, setTestResponse] = useState<any>(null);
  const [testLoading, setTestLoading] = useState(false);
  const [testError, setTestError] = useState<string | null>(null);

  // Mock data for testing
  const mockResponses = {
    auth: {
      success: {
        status: 200,
        data: {
          token: "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
          user: {
            id: "user_123",
            name: "محمد أحمد",
            email: "mohamed@example.com"
          }
        }
      },
      error: {
        status: 401,
        message: "البريد الإلكتروني أو كلمة المرور غير صحيحة"
      }
    },
    tests: {
      success: {
        status: 200,
        data: [
          { id: "test_1", name: "تحليل دم كامل", type: "blood", createdAt: "2025-11-15T10:30:00Z" },
          { id: "test_2", name: "تحليل البول", type: "urine", createdAt: "2025-11-14T09:15:00Z" }
        ]
      },
      error: {
        status: 403,
        message: "لا توجد صلاحية للوصول إلى هذه البيانات"
      }
    }
  };

  const endpoints = [
    {
      id: 'auth',
      title: 'المصادقة والتخويل',
      method: 'POST',
      endpoint: '/api/auth/login',
      description: 'تسجيل الدخول والحصول على رمز الوصول',
      params: [
        { name: 'email', type: 'string', required: true, description: 'البريد الإلكتروني' },
        { name: 'password', type: 'string', required: true, description: 'كلمة المرور' }
      ],
      exampleRequest: {
        body: `{ "email": "user@example.com", "password": "password123" }`
      }
    },
    {
      id: 'tests',
      title: 'إدارة التحاليل',
      method: 'GET',
      endpoint: '/api/tests',
      description: 'الحصول على قائمة التحاليل',
      params: [
        { name: 'page', type: 'number', required: false, description: 'رقم الصفحة' },
        { name: 'limit', type: 'number', required: false, description: 'عدد النتائج' }
      ]
    },
    {
      id: 'results',
      title: 'نتائج التحاليل',
      method: 'GET',
      endpoint: '/api/results/{id}',
      description: 'الحصول على نتائج تحليل معين',
      params: [
        { name: 'id', type: 'string', required: true, description: 'معرف التحليل' }
      ]
    },
    {
      id: 'upload',
      title: 'رفع الملفات',
      method: 'POST',
      endpoint: '/api/upload',
      description: 'رفع ملفات التحاليل',
      params: [
        { name: 'file', type: 'file', required: true, description: 'ملف التحليل' },
        { name: 'type', type: 'string', required: true, description: 'نوع التحليل' }
      ]
    }
  ];

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopySuccess('تم النسخ!');
    setTimeout(() => setCopySuccess(''), 2000);
  };

  const generateApiKey = () => {
    const newKey = 'sk-live-' + Math.random().toString(36).substring(2, 15) + Math.random().toString(36).substring(2, 15);
    setApiKey(newKey);
  };

  const testApiEndpoint = async () => {
    if (!apiKey) {
      setTestError("يرجى إدخال مفتاح API صالح");
      return;
    }

    setTestLoading(true);
    setTestError(null);
    setTestResponse(null);

    // Simulate API call with delay
    setTimeout(() => {
      const currentEndpoint = endpoints.find(e => e.id === selectedEndpoint);
      if (!currentEndpoint) {
        setTestError("نقطة نهاية غير موجودة");
        setTestLoading(false);
        return;
      }

      // Mock response based on endpoint
      const mockData = mockResponses[currentEndpoint.id];
      const isSuccess = Math.random() > 0.3; // 70% chance of success

      if (isSuccess) {
        setTestResponse(mockData.success);
      } else {
        setTestError(mockData.error.message);
      }

      setTestLoading(false);
    }, 1000);
  };

  const resetTest = () => {
    setTestResponse(null);
    setTestError(null);
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-6xl mx-auto">
        <div className="mb-8">
          <div className="flex items-center mb-4">
            <Globe className="h-8 w-8 text-blue-600 mr-3" />
            <h1 className="text-3xl font-bold text-gray-900">واجهة برمجة التطبيقات</h1>
          </div>
          <p className="text-gray-600">دليل شامل لاستخدام API منصة صحتي شفاء</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
          {/* Sidebar */}
          <div className="lg:col-span-1">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Key className="h-5 w-5 mr-2" />
                  مفتاح API
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex items-center space-x-2 space-x-reverse">
                    <Input
                      type={showApiKey ? 'text' : 'password'}
                      value={apiKey}
                      readOnly
                      className="flex-1"
                    />
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => setShowApiKey(!showApiKey)}
                    >
                      {showApiKey ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => copyToClipboard(apiKey)}
                    >
                      <Copy className="h-4 w-4" />
                    </Button>
                  </div>
                  {copySuccess && (
                    <div className="text-green-600 text-sm flex items-center">
                      <CheckCircle className="h-4 w-4 mr-1" />
                      {copySuccess}
                    </div>
                  )}
                  <Button onClick={generateApiKey} className="w-full">
                    إنشاء مفتاح جديد
                  </Button>
                </div>
              </CardContent>
            </Card>

            <Card className="mt-6">
              <CardHeader>
                <CardTitle>النقاط النهائية</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  {endpoints.map((endpoint) => (
                    <button
                      key={endpoint.id}
                      onClick={() => setSelectedEndpoint(endpoint.id)}
                      className={`w-full text-left p-3 rounded-lg transition-colors ${
                        selectedEndpoint === endpoint.id
                          ? 'bg-blue-50 border-blue-200 border'
                          : 'hover:bg-gray-50'
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-medium">{endpoint.title}</span>
                        <Badge variant={endpoint.method === 'GET' ? 'default' : 'secondary'}>
                          {endpoint.method}
                        </Badge>
                      </div>
                    </button>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Main Content */}
          <div className="lg:col-span-3">
            <Tabs defaultValue="documentation" className="space-y-6">
              <TabsList className="grid w-full grid-cols-3">
                <TabsTrigger value="documentation">التوثيق</TabsTrigger>
                <TabsTrigger value="examples">أمثلة</TabsTrigger>
                <TabsTrigger value="testing">اختبار</TabsTrigger>
              </TabsList>

              {/* Documentation Tab */}
              <TabsContent value="documentation">
                {endpoints
                  .filter(endpoint => endpoint.id === selectedEndpoint)
                  .map((endpoint) => (
                    <Card key={endpoint.id}>
                      <CardHeader>
                        <CardTitle className="flex items-center">
                          <Code className="h-5 w-5 mr-2" />
                          {endpoint.title}
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-6">
                          <div>
                            <h3 className="font-medium mb-2">النقطة النهائية</h3>
                            <div className="bg-gray-100 p-3 rounded-lg font-mono text-sm">
                              <Badge className="mr-2">{endpoint.method}</Badge>
                              {endpoint.endpoint}
                            </div>
                          </div>

                          <div>
                            <h3 className="font-medium mb-2">الوصف</h3>
                            <p className="text-gray-600">{endpoint.description}</p>
                          </div>

                          <div>
                            <h3 className="font-medium mb-2">المعاملات</h3>
                            <div className="overflow-x-auto">
                              <table className="w-full border border-gray-200 rounded-lg">
                                <thead className="bg-gray-50">
                                  <tr>
                                    <th className="p-3 text-right">الاسم</th>
                                    <th className="p-3 text-right">النوع</th>
                                    <th className="p-3 text-right">مطلوب</th>
                                    <th className="p-3 text-right">الوصف</th>
                                  </tr>
                                </thead>
                                <tbody>
                                  {endpoint.params.map((param, index) => (
                                    <tr key={index} className="border-t">
                                      <td className="p-3 font-mono text-sm">{param.name}</td>
                                      <td className="p-3">
                                        <Badge variant="outline">{param.type}</Badge>
                                      </td>
                                      <td className="p-3">
                                        {param.required ? (
                                          <Badge variant="destructive">مطلوب</Badge>
                                        ) : (
                                          <Badge variant="secondary">اختياري</Badge>
                                        )}
                                      </td>
                                      <td className="p-3 text-gray-600">{param.description}</td>
                                    </tr>
                                  ))}
                                </tbody>
                              </table>
                            </div>
                          </div>

                          {/* Example Request Body */}
                          {endpoint.exampleRequest?.body && (
                            <div>
                              <h3 className="font-medium mb-2">مثال على الطلب</h3>
                              <div className="bg-gray-900 p-4 rounded-lg overflow-x-auto">
                                <pre className="text-sm text-green-400">
                                  {endpoint.exampleRequest.body}
                                </pre>
                              </div>
                            </div>
                          )}
                        </div>
                      </CardContent>
                    </Card>
                  ))}
              </TabsContent>

              {/* Examples Tab */}
              <TabsContent value="examples">
                <Card>
                  <CardHeader>
                    <CardTitle>أمثلة الاستخدام</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-6">
                      <div>
                        <h3 className="font-medium mb-2">JavaScript/Node.js</h3>
                        <div className="bg-gray-900 text-green-400 p-4 rounded-lg overflow-x-auto">
                          <pre className="text-sm">
{`const fetch = require('node-fetch');

const response = await fetch('https://api.sehaty-shifa.com/api/tests', {
  method: 'GET',
  headers: {
    'Authorization': 'Bearer ${apiKey}',
    'Content-Type': 'application/json'
  }
});

const data = await response.json();
console.log(data);`}
                          </pre>
                        </div>
                      </div>

                      <div>
                        <h3 className="font-medium mb-2">Python</h3>
                        <div className="bg-gray-900 text-green-400 p-4 rounded-lg overflow-x-auto">
                          <pre className="text-sm">
{`import requests

headers = {
    'Authorization': f'Bearer {api_key}',
    'Content-Type': 'application/json'
}

response = requests.get('https://api.sehaty-shifa.com/api/tests', headers=headers)
data = response.json()
print(data)`}
                          </pre>
                        </div>
                      </div>

                      <div>
                        <h3 className="font-medium mb-2">cURL</h3>
                        <div className="bg-gray-900 text-green-400 p-4 rounded-lg overflow-x-auto">
                          <pre className="text-sm">
{`curl -X GET "https://api.sehaty-shifa.com/api/tests" \\
  -H "Authorization: Bearer YOUR_API_KEY" \\
  -H "Content-Type: application/json"`}
                          </pre>
                        </div>
                      </div>

                      {/* Auth Example */}
                      {selectedEndpoint === 'auth' && (
                        <div>
                          <h3 className="font-medium mb-2">مثال تسجيل دخول (Auth)</h3>
                          <div className="bg-gray-900 text-green-400 p-4 rounded-lg overflow-x-auto">
                            <pre className="text-sm">
{`// JavaScript
const login = async () => {
  const response = await fetch('https://api.sehaty-shifa.com/api/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      email: 'user@example.com',
      password: 'password123'
    })
  });

  const result = await response.json();
  console.log(result.token); // يُستخدم كـ Bearer Token
};`}
                            </pre>
                          </div>
                        </div>
                      )}
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              {/* Testing Tab */}
              <TabsContent value="testing">
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center">
                      <Terminal className="h-5 w-5 mr-2" />
                      اختبار API
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      <div className="bg-blue-50 p-4 rounded-lg">
                        <div className="flex items-center mb-2">
                          <AlertCircle className="h-5 w-5 text-blue-600 mr-2" />
                          <span className="font-medium">ملاحظة هامة</span>
                        </div>
                        <p className="text-sm text-blue-700">
                          يمكنك اختبار جميع النقاط النهائية مباشرة من هذه الواجهة
                        </p>
                      </div>

                      <Button 
                        onClick={testApiEndpoint} 
                        disabled={testLoading || !apiKey}
                        className="w-full"
                      >
                        {testLoading ? (
                          <>
                            <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                            جاري التحقق...
                          </>
                        ) : (
                          <>
                            <Terminal className="h-4 w-4 mr-2" />
                            تشغيل الاختبار
                          </>
                        )}
                      </Button>

                      {testError && (
                        <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
                          <div className="flex items-start">
                            <AlertCircle className="h-5 w-5 text-red-500 mr-2 mt-0.5" />
                            <div>
                              <p className="font-medium text-red-700">{testError}</p>
                            </div>
                          </div>
                        </div>
                      )}

                      {testResponse && (
                        <div className="bg-green-50 p-4 rounded-lg">
                          <div className="flex items-start">
                            <ShieldCheck className="h-5 w-5 text-green-500 mr-2 mt-0.5" />
                            <div>
                              <p className="font-medium text-green-700">الاستجابة ناجحة!</p>
                              <p className="text-sm text-green-600 mt-1">
                                الحالة: <strong>{testResponse.status}</strong>
                              </p>
                              <pre className="mt-2 text-xs text-green-800 overflow-x-auto p-2 bg-green-100 rounded">
                                {JSON.stringify(testResponse.data, null, 2)}
                              </pre>
                            </div>
                          </div>
                        </div>
                      )}

                      <Button 
                        variant="outline" 
                        onClick={resetTest}
                        className="w-full mt-2"
                      >
                        <X className="h-4 w-4 mr-2" />
                        إعادة تعيين
                      </Button>

                      <Button variant="outline" className="w-full mt-2">
                        <Download className="h-4 w-4 mr-2" />
                        تحميل مجموعة Postman
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>
            </Tabs>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ApiDocs;