import React, { useState } from 'react';
import { Button } from '@/components/ui/button';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';

interface AddLabModalProps {
  isOpen: boolean;
  onClose: () => void;
  onAddLab: (lab: { name: string; location: string; phone: string }) => void;
}

const AddLabModal: React.FC<AddLabModalProps> = ({ isOpen, onClose, onAddLab }) => {
  const [name, setName] = useState('');
  const [location, setLocation] = useState('');
  const [phone, setPhone] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = () => {
    if (!name || !location || !phone) {
      setError('يرجى ملء جميع الحقول.');
      return;
    }
    onAddLab({ name, location, phone });
    setName('');
    setLocation('');
    setPhone('');
    setError('');
    onClose();
  };

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="sm:max-w-[425px]">
        <DialogHeader>
          <DialogTitle>إضافة مختبر جديد</DialogTitle>
          <DialogDescription>
            أدخل تفاصيل المختبر الجديد هنا. انقر على "إضافة" عند الانتهاء.
          </DialogDescription>
          {error && <p className="text-red-500 text-sm mt-2">{error}</p>}
        </DialogHeader>
        <div className="grid gap-4 py-4">
          <div className="grid grid-cols-4 items-center gap-4">
            <Label htmlFor="name" className="text-right">
              الاسم
            </Label>
            <Input id="name" value={name} onChange={(e) => setName(e.target.value)} className="col-span-3" />
          </div>
          <div className="grid grid-cols-4 items-center gap-4">
            <Label htmlFor="location" className="text-right">
              الموقع
            </Label>
            <Input id="location" value={location} onChange={(e) => setLocation(e.target.value)} className="col-span-3" />
          </div>
          <div className="grid grid-cols-4 items-center gap-4">
            <Label htmlFor="phone" className="text-right">
              رقم الهاتف
            </Label>
            <Input id="phone" value={phone} onChange={(e) => setPhone(e.target.value)} className="col-span-3" />
          </div>
        </div>
        <DialogFooter>
          <Button type="submit" onClick={handleSubmit}>إضافة</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
};

export default AddLabModal;
