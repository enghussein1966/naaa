import React from 'react';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Upload } from 'lucide-react';

interface Props {
  selectedFile: File | null;
  handleFileChange: (e: React.ChangeEvent<HTMLInputElement>) => void;
}

const FileUploadInput: React.FC<Props> = ({ selectedFile, handleFileChange }) => (
  <div className="space-y-2">
    <Label className="flex items-center justify-between">
      <span>رفع ملفات إضافية (جميع الصيغ مدعومة)</span>
      <span className="text-xs text-gray-500">اختياري</span>
    </Label>
    <div className="flex items-center gap-2">
      <Input
        type="file"
        id="fileUpload"
        className="hidden"
        onChange={handleFileChange}
        // Accept all file types
        accept="*/*"
      />
      <Label 
        htmlFor="fileUpload" 
        className="flex-1 cursor-pointer py-2 px-4 border border-dashed border-gray-300 rounded-md text-center hover:bg-gray-50 transition-colors flex items-center justify-center"
      >
        <Upload className="h-4 w-4 mr-2" />
        {selectedFile ? selectedFile.name : "اضغط لرفع أي ملف (صورة، فيديو، نص، صوت، مستند)"}
      </Label>
    </div>
    <p className="text-xs text-gray-500">يمكنك رفع أي نوع من الملفات بجميع الصيغ</p>
  </div>
);

export default FileUploadInput;