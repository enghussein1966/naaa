import React, { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { 
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from '@/components/ui/dialog';
import { 
  Copy,
  Share2,
  User,
  Mail,
  Info,
  Loader2,
  CheckCircle,
  AlertCircle
} from 'lucide-react';
import { createSharedChat, saveSharedChat, generateShareableLink } from '@/utils/chatSharing';

interface ShareChatDialogProps {
  isOpen: boolean;
  onClose: () => void;
  messages: any[];
  chatTitle: string;
}

const ShareChatDialog: React.FC<ShareChatDialogProps> = ({ 
  isOpen,
  onClose,
  messages,
  chatTitle
}) => {
  const [patientName, setPatientName] = useState('');
  const [patientId, setPatientId] = useState('');
  const [shareLink, setShareLink] = useState('');
  const [isCopied, setIsCopied] = useState(false);
  const [isSharing, setIsSharing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleShare = () => {
    if (!patientName.trim()) {
      setError('يرجى إدخال اسم المريض');
      return;
    }

    if (!patientId.trim()) {
      setError('يرجى إدخال معرف المريض');
      return;
    }

    setIsSharing(true);
    setError(null);

    try {
      // Create shared chat
      const sharedChat = createSharedChat(
        messages,
        patientName,
        patientId,
        chatTitle
      );

      // Save shared chat
      const saved = saveSharedChat(sharedChat);
      
      if (saved) {
        // Generate shareable link
        const link = generateShareableLink(sharedChat.id, sharedChat.shareToken);
        setShareLink(link);
      } else {
        throw new Error('فشل في حفظ المحادثة المشتركة');
      }
    } catch (err) {
      setError('حدث خطأ أثناء مشاركة المحادثة. يرجى المحاولة مرة أخرى.');
      console.error('Sharing error:', err);
    } finally {
      setIsSharing(false);
    }
  };

  const copyToClipboard = () => {
    if (shareLink) {
      navigator.clipboard.writeText(shareLink);
      setIsCopied(true);
      setTimeout(() => setIsCopied(false), 2000);
    }
  };

  const resetForm = () => {
    setPatientName('');
    setPatientId('');
    setShareLink('');
    setIsCopied(false);
    setError(null);
  };

  const handleClose = () => {
    resetForm();
    onClose();
  };

  return (
    <Dialog open={isOpen} onOpenChange={(open) => {
      if (!open) {
        handleClose();
      }
    }}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle className="flex items-center">
            <Share2 className="h-5 w-5 ml-2 text-blue-500" />
            مشاركة المحادثة مع الطبيب
          </DialogTitle>
          <DialogDescription>
            شارك محادثتك مع الذكاء الاصطناعي مع طبيبك للحصول على استشارة متخصصة
          </DialogDescription>
        </DialogHeader>

        {shareLink ? (
          // Success state - show shareable link
          <div className="space-y-4">
            <div className="p-4 bg-green-50 rounded-lg border border-green-200">
              <div className="flex items-center text-green-800 mb-2">
                <CheckCircle className="h-5 w-5 ml-2" />
                <span className="font-medium">تم إنشاء رابط المشاركة بنجاح!</span>
              </div>
              <p className="text-sm text-green-700">
                انسخ الرابط وأرسله إلى طبيبك لمشاركته المحادثة
              </p>
            </div>

            <div className="space-y-2">
              <Label htmlFor="share-link">رابط المشاركة</Label>
              <div className="flex gap-2">
                <Input
                  id="share-link"
                  value={shareLink}
                  readOnly
                  className="flex-1"
                />
                <Button
                  onClick={copyToClipboard}
                  variant="outline"
                  size="icon"
                >
                  {isCopied ? (
                    <CheckCircle className="h-4 w-4 text-green-500" />
                  ) : (
                    <Copy className="h-4 w-4" />
                  )}
                </Button>
              </div>
              {isCopied && (
                <p className="text-sm text-green-600">تم النسخ إلى الحافظة!</p>
              )}
            </div>

            <div className="text-xs text-gray-500 p-3 bg-gray-50 rounded-lg">
              <p className="font-medium mb-1">ملاحظات مهمة:</p>
              <ul className="list-disc mr-4 space-y-1">
                <li>صلاحية الرابط 7 أيام من الآن</li>
                <li>يمكن استخدام الرابط مرة واحدة فقط</li>
                <li>تأكد من إرسال الرابط بطريقة آمنة</li>
              </ul>
            </div>
          </div>
        ) : (
          // Form state - collect patient info
          <div className="space-y-4">
            <div className="grid gap-4">
              <div className="space-y-2">
                <Label htmlFor="patient-name" className="flex items-center">
                  <User className="h-4 w-4 ml-2" />
                  اسم المريض
                </Label>
                <Input
                  id="patient-name"
                  value={patientName}
                  onChange={(e) => setPatientName(e.target.value)}
                  placeholder="أدخل اسم المريض"
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="patient-id" className="flex items-center">
                  <Mail className="h-4 w-4 ml-2" />
                  معرف المريض (البريد الإلكتروني أو رقم الهاتف)
                </Label>
                <Input
                  id="patient-id"
                  value={patientId}
                  onChange={(e) => setPatientId(e.target.value)}
                  placeholder="أدخل البريد الإلكتروني أو رقم الهاتف"
                />
              </div>
            </div>

            {error && (
              <div className="p-3 bg-red-50 rounded-lg border border-red-200 flex items-center">
                <AlertCircle className="h-5 w-5 text-red-500 ml-2 flex-shrink-0" />
                <span className="text-sm text-red-700">{error}</span>
              </div>
            )}

            <div className="text-xs text-gray-500 p-3 bg-blue-50 rounded-lg">
              <p className="font-medium mb-1 flex items-center">
                <Info className="h-4 w-4 ml-1" />
                معلومات الخصوصية:
              </p>
              <ul className="list-disc mr-4 space-y-1">
                <li>يتم تشفير المحادثة المشتركة</li>
                <li>صلاحية الرابط 7 أيام فقط</li>
                <li>يمكن للطبيب الوصول للمحادثة مرة واحدة فقط</li>
              </ul>
            </div>

            <div className="flex justify-end gap-2">
              <Button variant="outline" onClick={handleClose}>
                إلغاء
              </Button>
              <Button onClick={handleShare} disabled={isSharing}>
                {isSharing ? (
                  <>
                    <Loader2 className="h-4 w-4 ml-2 animate-spin" />
                    جاري المعالجة...
                  </>
                ) : (
                  <>
                    <Share2 className="h-4 w-4 ml-2" />
                    مشاركة
                  </>
                )}
              </Button>
            </div>
          </div>
        )}
      </DialogContent>
    </Dialog>
  );
};

export default ShareChatDialog;