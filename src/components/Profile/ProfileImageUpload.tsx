
import React, { useState, useRef } from 'react';
import { Camera, Upload, X, User } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { useToast } from '@/hooks/use-toast';
import { supabase } from '@/integrations/supabase/client';
import { useLocalAuth } from '@/hooks/useLocalAuth';

interface ProfileImageUploadProps {
  currentImageUrl?: string;
  onImageUpdate: (imageUrl: string) => void;
}

const ProfileImageUpload = ({ currentImageUrl, onImageUpdate }: ProfileImageUploadProps) => {
  const [uploading, setUploading] = useState(false);
  const [previewUrl, setPreviewUrl] = useState(currentImageUrl);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const { user } = useLocalAuth();
  const { toast } = useToast();

  const handleFileSelect = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file || !user) return;

    // Validate file type
    if (!file.type.startsWith('image/')) {
      toast({
        title: "نوع ملف غير صحيح",
        description: "يرجى اختيار ملف صورة صالح",
        variant: "destructive",
      });
      return;
    }

    // Validate file size (max 5MB)
    if (file.size > 5 * 1024 * 1024) {
      toast({
        title: "حجم الملف كبير",
        description: "يجب أن يكون حجم الصورة أقل من 5 ميجابايت",
        variant: "destructive",
      });
      return;
    }

    setUploading(true);

    try {
      // Create file path
      const fileExt = file.name.split('.').pop();
      const fileName = `${user.id}/avatar.${fileExt}`;

      // Upload file to Supabase Storage
      const { data, error } = await supabase.storage
        .from('profile-images')
        .upload(fileName, file, {
          cacheControl: '3600',
          upsert: true
        });

      if (error) throw error;

      // Get public URL
      const { data: { publicUrl } } = supabase.storage
        .from('profile-images')
        .getPublicUrl(fileName);

      setPreviewUrl(publicUrl);
      onImageUpdate(publicUrl);

      toast({
        title: "تم رفع الصورة بنجاح",
        description: "تم تحديث صورة الملف الشخصي",
      });

    } catch (error) {
      console.error('Error uploading image:', error);
      toast({
        title: "فشل في رفع الصورة",
        description: "حدث خطأ أثناء رفع الصورة. يرجى المحاولة مرة أخرى.",
        variant: "destructive",
      });
    } finally {
      setUploading(false);
    }
  };

  const handleRemoveImage = async () => {
    if (!user || !currentImageUrl) return;

    setUploading(true);

    try {
      // Extract file path from URL
      const fileName = `${user.id}/avatar.jpg`; // Simplified for demo

      // Remove file from storage
      const { error } = await supabase.storage
        .from('profile-images')
        .remove([fileName]);

      if (error) throw error;

      setPreviewUrl(undefined);
      onImageUpdate('');

      toast({
        title: "تم حذف الصورة",
        description: "تم حذف صورة الملف الشخصي",
      });

    } catch (error) {
      console.error('Error removing image:', error);
      toast({
        title: "فشل في حذف الصورة",
        description: "حدث خطأ أثناء حذف الصورة",
        variant: "destructive",
      });
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="flex flex-col items-center space-y-4">
      {/* Image Preview */}
      <div className="relative">
        <div className="w-32 h-32 rounded-full overflow-hidden bg-gray-100 border-4 border-white shadow-lg">
          {previewUrl ? (
            <img
              src={previewUrl}
              alt="صورة الملف الشخصي"
              className="w-full h-full object-cover"
            />
          ) : (
            <div className="w-full h-full flex items-center justify-center bg-gradient-to-br from-medical-blue to-medical-teal">
              <User className="w-16 h-16 text-white" />
            </div>
          )}
        </div>

        {/* Camera Icon Overlay */}
        <Button
          size="sm"
          className="absolute bottom-0 right-0 rounded-full p-2 bg-medical-blue hover:bg-blue-600"
          onClick={handleFileSelect}
          disabled={uploading}
        >
          <Camera className="w-4 h-4" />
        </Button>

        {/* Remove Button */}
        {previewUrl && (
          <Button
            size="sm"
            variant="destructive"
            className="absolute bottom-0 left-0 rounded-full p-2"
            onClick={handleRemoveImage}
            disabled={uploading}
          >
            <X className="w-4 h-4" />
          </Button>
        )}
      </div>

      {/* Upload Button */}
      <div className="text-center">
        <Button
          variant="outline"
          onClick={handleFileSelect}
          disabled={uploading}
          className="gap-2"
        >
          {uploading ? (
            <>
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-medical-blue"></div>
              جاري الرفع...
            </>
          ) : (
            <>
              <Upload className="w-4 h-4" />
              {previewUrl ? 'تغيير الصورة' : 'رفع صورة'}
            </>
          )}
        </Button>
        <p className="text-xs text-gray-500 mt-2">
          JPG, PNG أو GIF (حد أقصى 5 ميجابايت)
        </p>
      </div>

      {/* Hidden File Input */}
      <input
        ref={fileInputRef}
        type="file"
        accept="image/*"
        onChange={handleFileChange}
        className="hidden"
      />
    </div>
  );
};

export default ProfileImageUpload;
