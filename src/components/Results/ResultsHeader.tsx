import React from 'react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Download, Printer, Share2, ChevronDown, History } from 'lucide-react';

interface TestVersion {
  id: string;
  label: string;
  date: string;
}

interface ResultsHeaderProps {
  selectedVersion: string;
  setSelectedVersion: (id: string) => void;
  comparisonMode: boolean;
  setComparisonMode: (c: boolean) => void;
  showAIInsights: boolean;
  setShowAIInsights: (b: boolean) => void;
  mockVersions: TestVersion[];
}

const ResultsHeader: React.FC<ResultsHeaderProps> = ({
  selectedVersion, setSelectedVersion, comparisonMode, setComparisonMode,
  showAIInsights, setShowAIInsights, mockVersions
}) => (
  <div className="flex flex-col lg:flex-row justify-between items-start lg:items-center gap-4">
    <div>
      <div className="flex items-center">
        <h1 className="text-3xl font-bold">نتائج التحليل</h1>
        <Badge className="bg-medical-blue mr-3">تم التحقق</Badge>
      </div>
      <p className="text-gray-600 mt-1">
        رقم التحليل: TST123456 | المريض: أحمد محمد
      </p>
    </div>
    <div className="flex flex-wrap gap-3">
      <Dialog>
        <DialogTrigger asChild>
          <Button variant="outline" className="flex items-center">
            <History className="h-4 w-4 ml-2" />
            <span>سجل النتائج</span>
            <ChevronDown className="h-4 w-4 mr-2" />
          </Button>
        </DialogTrigger>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>سجل نتائج التحاليل</DialogTitle>
          </DialogHeader>
          <div className="space-y-3 mt-4">
            {mockVersions.map(version => (
              <div
                key={version.id}
                className={`p-3 border rounded-md cursor-pointer hover:bg-gray-50 transition-colors ${
                  selectedVersion === version.id ? 'border-medical-blue bg-blue-50' : ''
                }`}
                onClick={() => setSelectedVersion(version.id)}
              >
                <div className="flex justify-between">
                  <div>
                    <p className="font-medium">{version.label}</p>
                    <p className="text-sm text-gray-500">{version.date}</p>
                  </div>
                  {selectedVersion === version.id && (
                    <div className="h-5 w-5 bg-medical-blue rounded-full flex items-center justify-center">
                      <svg xmlns="http://www.w3.org/2000/svg" className="h-3 w-3 text-white" viewBox="0 0 20 20" fill="currentColor">
                        <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                      </svg>
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
          <div className="flex justify-end mt-4">
            <Button
              variant="outline"
              className="mr-2"
              onClick={() => setComparisonMode(!comparisonMode)}
            >
              {comparisonMode ? 'إلغاء المقارنة' : 'مقارنة النتائج'}
            </Button>
            <Button>عرض النتائج</Button>
          </div>
        </DialogContent>
      </Dialog>
      <Select defaultValue="ar">
        <SelectTrigger className="w-[140px]">
          <SelectValue placeholder="اللغة" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="ar">العربية</SelectItem>
          {/* Removed English and French options */}
        </SelectContent>
      </Select>
      <div className="flex gap-2">
        <Button variant="outline" className="flex items-center">
          <Printer className="h-4 w-4 ml-2" />
          <span>طباعة</span>
        </Button>
        <Button variant="outline" className="flex items-center">
          <Download className="h-4 w-4 ml-2" />
          <span>تحميل PDF</span>
        </Button>
        <Button variant="outline" className="flex items-center">
          <Share2 className="h-4 w-4 ml-2" />
          <span>مشاركة</span>
        </Button>
      </div>
    </div>
  </div>
);

export default ResultsHeader;