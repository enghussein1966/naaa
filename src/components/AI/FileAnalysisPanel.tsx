


import React, { useState, useEffect, useCallback } from 'react';
import { Button } from '@/components/ui/button';
import { ScrollArea } from '@/components/ui/scroll-area';
import { 
  X,
  FileText,
  Loader2,
  CheckCircle
} from 'lucide-react';

import { analyzeFile, FileAnalysisResult, formatFileSize } from '@/utils/fileAnalysis';
import FileAnalysisResults from '@/components/AI/FileAnalysisResults';

interface FileAnalysisPanelProps {
  isOpen: boolean;
  files: File[];
  onClose: () => void;
  onAskAI: (analysis: FileAnalysisResult) => void;
}

const FileAnalysisPanel: React.FC<FileAnalysisPanelProps> = ({
  isOpen,
  files,
  onClose,
  onAskAI
}) => {
  const [analysisResults, setAnalysisResults] = useState<FileAnalysisResult[]>([]);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [currentFileIndex, setCurrentFileIndex] = useState(0);

  // ------------------------------------------
  // إعادة التحليل + تحليل أول تشغيل
  // ------------------------------------------
  const startAnalysis = useCallback(async () => {
    if (!files.length) return;

    setIsAnalyzing(true);
    setAnalysisResults([]);
    setCurrentFileIndex(0);

    const results: FileAnalysisResult[] = [];

    for (let i = 0; i < files.length; i++) {
      setCurrentFileIndex(i);
      const result = await analyzeFile(files[i]);
      results.push(result);
    }

    setAnalysisResults(results);
    setIsAnalyzing(false);
  }, [files]);

  // ------------------------------------------
  // تشغيل التحليل عند فتح اللوحة لأول مرة فقط
  // ------------------------------------------
  useEffect(() => {
    if (isOpen && files.length > 0 && analysisResults.length === 0) {
      startAnalysis();
    }
  }, [isOpen, files, analysisResults.length, startAnalysis]);

  // ------------------------------------------
  // تنزيل تقرير التحليل
  // ------------------------------------------
  const handleDownloadReport = (analysis: FileAnalysisResult) => {
    const report = `
تقرير تحليل الملف الطبي
========================

اسم الملف: ${analysis.fileName}
نوع الملف: ${analysis.fileType}
حجم الملف: ${formatFileSize(analysis.fileSize)}
تاريخ التحليل: ${analysis.timestamp.toLocaleString('ar-IQ')}
دقة التحليل: ${analysis.confidence}%

ملخص التحليل:
${analysis.analysisSummary}

النتائج التفصيلية:
${analysis.detailedFindings.map((f, i) => `${i + 1}. ${f}`).join('\n')}

التوصيات الطبية:
${analysis.recommendations.map((r, i) => `${i + 1}. ${r}`).join('\n')}

*تحذير:* هذا التحليل هو أداة مساعدة فقط. يجب مراجعة طبيب مختص.
    `.trim();

    const blob = new Blob([report], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);

    const a = document.createElement('a');
    a.href = url;
    a.download = `تحليل_${analysis.fileName.replace(/\.[^/.]+$/, "")}.txt`;
    a.click();

    URL.revokeObjectURL(url);
  };

  // ------------------------------------------
  // إرسال التحليل للدردشة
  // ------------------------------------------
  const handleAskAI = (analysis: FileAnalysisResult) => {
    onAskAI(analysis);
    onClose();
  };

  // ------------------------------------------
  // إيقاف العرض إذا اللوحة مغلقة
  // ------------------------------------------
  if (!isOpen) return null;

  // ------------------------------------------
  // واجهة المستخدم
  // ------------------------------------------
  return (
    <div className="fixed inset-0 z-50 bg-black/50 flex">
      <div className="ml-auto h-full w-full max-w-2xl bg-white flex flex-col">

        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b">
          <h2 className="text-lg font-bold">تحليل الملفات الطبية</h2>
          <Button variant="ghost" size="icon" onClick={onClose}>
            <X className="h-5 w-5" />
          </Button>
        </div>

        {/* Content */}
        <ScrollArea className="flex-1 p-4">
          {isAnalyzing ? (
            <div className="flex flex-col items-center justify-center h-full py-12">
              <Loader2 className="h-12 w-12 animate-spin text-blue-500 mb-4" />
              <h3 className="text-lg font-medium mb-2">جارٍ تحليل الملفات...</h3>
              <p className="text-gray-600 mb-4">
                ملف {currentFileIndex + 1} من {files.length}
              </p>

              <div className="w-full max-w-xs bg-gray-200 rounded-full h-2">
                <div
                  className="bg-blue-500 h-2 rounded-full transition-all duration-300"
                  style={{ width: `${((currentFileIndex + 1) / files.length) * 100}%` }}
                ></div>
              </div>

              <p className="text-sm text-gray-500 mt-2">
                {files[currentFileIndex]?.name}
              </p>
            </div>
          ) : analysisResults.length > 0 ? (
            <div className="space-y-6">
              {analysisResults.map((analysis) => (
                <FileAnalysisResults
                  key={analysis.id}
                  analysis={analysis}
                  onDownloadReport={() => handleDownloadReport(analysis)}
                  onAskAI={() => handleAskAI(analysis)}
                />
              ))}
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center h-full py-12">
              <FileText className="h-16 w-16 text-gray-300 mb-4" />
              <h3 className="text-lg font-medium mb-2">لا توجد ملفات لتحليلها</h3>
              <p className="text-gray-600 text-center max-w-md">
                قم برفع ملفات طبية لتحليلها بالذكاء الاصطناعي وحصولك على نتائج فورية
              </p>
              <Button className="mt-6" onClick={onClose}>
                رفع ملفات
              </Button>
            </div>
          )}
        </ScrollArea>

        {/* Footer */}
        {!isAnalyzing && analysisResults.length > 0 && (
          <div className="p-4 border-t bg-gray-50">
            <div className="flex items-center justify-between text-sm">
              <div className="flex items-center text-green-600">
                <CheckCircle className="h-4 w-4 mr-1" />
                <span>تم تحليل {analysisResults.length} ملفات</span>
              </div>
              <Button variant="outline" size="sm" onClick={startAnalysis}>
                إعادة التحليل
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default FileAnalysisPanel;