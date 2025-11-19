import React, { useState, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { useDropzone } from 'react-dropzone';
import { 
  Card, CardContent, CardHeader, CardTitle, CardFooter 
} from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer 
} from 'recharts';
import { 
  UploadCloud, FileText, AlertTriangle, BrainCircuit, Activity, Zap, MessageCircle 
} from 'lucide-react';

const AiAnalysis = () => {
  const [file, setFile] = useState<File | null>(null);
  const [status, setStatus] = useState<'idle' | 'uploading' | 'analyzing' | 'complete' | 'error'>('idle');
  const [progress, setProgress] = useState(0);
  const [analysisResult, setAnalysisResult] = useState<any>(null);

  // التعامل مع رفع الملفات
  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      setFile(acceptedFiles[0]);
      setStatus('idle');
      setAnalysisResult(null);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { '*/*': [] },
    maxFiles: 1,
  });

  // بدء التحليل
  const handleAnalyze = () => {
    if (!file) return;

    setStatus('uploading');
    setProgress(0);

    // محاكاة رفع الملف
    const uploadInterval = setInterval(() => {
      setProgress(prev => {
        if (prev >= 100) {
          clearInterval(uploadInterval);
          setStatus('analyzing');

          // محاكاة تحليل البيانات
          setTimeout(() => {
            setAnalysisResult({
              summary: 'التقرير يشير إلى وجود ارتفاع طفيف في مستوى السكر في الدم (الجلوكوز) وانخفاض في فيتامين د. باقي المؤشرات ضمن النطاق الطبيعي. يُنصح بمتابعة النظام الغذائي وزيادة التعرض للشمس.',
              biomarkers: [
                { name: 'الجلوكوز', value: '115 mg/dL', range: '70-100', status: 'مرتفع' },
                { name: 'فيتامين د', value: '18 ng/mL', range: '30-100', status: 'منخفض' },
                { name: 'الكوليسترول', value: '190 mg/dL', range: '<200', status: 'طبيعي' },
                { name: 'الهيموجلوبين', value: '14.5 g/dL', range: '13.5-17.5', status: 'طبيعي' },
              ],
              chartData: [
                { name: 'الجلوكوز', value: 115, normal: 100 },
                { name: 'فيتامين د', value: 18, normal: 30 },
                { name: 'الكوليسترول', value: 190, normal: 200 },
                { name: 'الهيموجلوبين', value: 14.5, normal: 13.5 },
              ],
            });
            setStatus('complete');
          }, 3000);
          return 100;
        }
        return prev + 20;
      });
    }, 200);
  };

  // إعادة تعيين الحالة
  const handleReset = () => {
    setFile(null);
    setStatus('idle');
    setProgress(0);
    setAnalysisResult(null);
  };

  return (
    <div className="container mx-auto p-4 md:p-8">
      <Card className="max-w-4xl mx-auto shadow-lg">

        {/* رأس البطاقة */}
        <CardHeader className="text-center">
          <BrainCircuit className="mx-auto h-12 w-12 text-blue-500 mb-2" />
          <CardTitle className="text-2xl md:text-3xl font-bold">تحليل التقارير الطبية بالذكاء الاصطناعي</CardTitle>
          <p className="text-muted-foreground">ارفع تقريرك الطبي واحصل على تحليل فوري للمؤشرات الحيوية.</p>
        </CardHeader>

        {/* محتوى البطاقة */}
        <CardContent>

          {/* واجهة رفع الملفات */}
          {status === 'idle' && !file && (
            <div
              {...getRootProps()}
              className={`p-10 border-2 border-dashed rounded-lg text-center cursor-pointer transition-colors ${
                isDragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300 hover:border-gray-400'
              }`}
            >
              <input {...getInputProps()} />
              <UploadCloud className="mx-auto h-12 w-12 text-gray-400 mb-4" />
              <p className="font-semibold">اسحب وأفلت ملف التقرير هنا، أو انقر للاختيار</p>
              <p className="text-sm text-muted-foreground mt-1">يدعم جميع أنواع الملفات (PDF, JPG, PNG, DOC, وغيرها)</p>
            </div>
          )}

          {/* عرض الملف بعد رفعه */}
          {file && status !== 'uploading' && status !== 'analyzing' && (
            <div className="p-4 border rounded-lg bg-gray-50 flex items-center justify-between">
              <div className="flex items-center space-x-3 space-x-reverse">
                <FileText className="h-8 w-8 text-blue-500" />
                <div>
                  <p className="font-semibold">{file.name}</p>
                  <p className="text-sm text-muted-foreground">{(file.size / 1024).toFixed(2)} KB</p>
                </div>
              </div>
              <Button variant="destructive" size="sm" onClick={handleReset}>إزالة</Button>
            </div>
          )}

          {/* شريط التقدم أثناء الرفع أو التحليل */}
          {(status === 'uploading' || status === 'analyzing') && (
            <div className="text-center p-8">
              <div className="flex justify-center items-center space-x-2 space-x-reverse mb-4">
                <Zap className="h-8 w-8 text-blue-500 animate-pulse" />
                <p className="text-xl font-semibold">
                  {status === 'uploading' ? 'جاري رفع الملف...' : 'جاري تحليل البيانات...'}
                </p>
              </div>
              <Progress value={progress} className="w-full" />
              <p className="text-sm text-muted-foreground mt-2">
                {status === 'analyzing' && 'يقوم الذكاء الاصطناعي باستخلاص وقراءة المؤشرات الحيوية من تقريرك.'}
              </p>
            </div>
          )}

          {/* عرض النتائج بعد التحليل */}
          {status === 'complete' && analysisResult && (
            <div className="space-y-6">

              {/* ملخص التحليل */}
              <div>
                <h3 className="text-xl font-bold mb-2 flex items-center">
                  <Activity className="mr-2 h-6 w-6 text-green-500" /> ملخص التحليل
                </h3>
                <p className="bg-green-50 border-r-4 border-green-500 p-4 rounded-md text-green-800">
                  {analysisResult.summary}
                </p>
              </div>

              {/* جدول المؤشرات الحيوية */}
              <div>
                <h3 className="text-xl font-bold mb-2">المؤشرات الحيوية</h3>
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>المؤشر</TableHead>
                      <TableHead>النتيجة</TableHead>
                      <TableHead>النطاق الطبيعي</TableHead>
                      <TableHead>الحالة</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {analysisResult.biomarkers.map((marker: any) => (
                      <TableRow key={marker.name} className={marker.status !== 'طبيعي' ? 'bg-yellow-50' : ''}>
                        <TableCell className="font-medium">{marker.name}</TableCell>
                        <TableCell>{marker.value}</TableCell>
                        <TableCell>{marker.range}</TableCell>
                        <TableCell>
                          <span
                            className={`px-2 py-1 text-xs font-semibold rounded-full ${
                              marker.status === 'مرتفع' ? 'bg-red-100 text-red-800' :
                              marker.status === 'منخفض' ? 'bg-blue-100 text-blue-800' :
                              'bg-green-100 text-green-800'
                            }`}
                          >
                            {marker.status}
                          </span>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>

              {/* الرسم البياني */}
              <div>
                <h3 className="text-xl font-bold mb-2">مقارنة النتائج بالنطاق الطبيعي</h3>
                <div style={{ direction: 'ltr' }} className="h-80">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={analysisResult.chartData}
                      margin={{ top: 5, right: 20, left: 10, bottom: 5 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="name" />
                      <YAxis />
                      <Tooltip />
                      <Legend />
                      <Bar dataKey="value" fill="#3b82f6" name="نتيجتك" />
                      <Bar dataKey="normal" fill="#8884d8" name="النطاق الطبيعي" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

            </div>
          )}

        </CardContent>

        {/* تذييل البطاقة */}
        <CardFooter className="flex flex-col items-center space-y-4">
          {file && status !== 'uploading' && status !== 'analyzing' && (
            <div className="w-full space-y-2">
              <Button onClick={handleAnalyze} disabled={!file} className="w-full md:w-1/2">
                <BrainCircuit className="mr-2 h-4 w-4" />
                بدء التحليل
              </Button>
              <Button variant="outline" className="w-full md:w-1/2" asChild>
                <Link to="/ai-chat">
                  <MessageCircle className="mr-2 h-4 w-4" />
                  محادثة مع الذكاء الاصطناعي
                </Link>
              </Button>
            </div>
          )}

          {status === 'complete' && (
            <Button onClick={handleReset} className="w-full md:w-1/2">
              تحليل تقرير آخر
            </Button>
          )}

          <Alert variant="destructive" className="w-full">
            <AlertTriangle className="h-4 w-4" />
            <AlertTitle>إخلاء مسؤولية</AlertTitle>
            <AlertDescription>
              هذا التحليل يتم بواسطة الذكاء الاصطناعي وهو لأغراض إرشادية فقط. لا يعتبر بديلاً عن استشارة الطبيب المختص. يجب عليك دائمًا مراجعة طبيبك لتفسير النتائج بشكل دقيق.
            </AlertDescription>
          </Alert>
        </CardFooter>

      </Card>
    </div>
  );
};

export default AiAnalysis;
