import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger, DialogFooter } from '@/components/ui/dialog';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Bell, Plus, Clock, Pill, Trash2, Edit } from 'lucide-react';

const initialMedications = [
  {
    id: 1,
    name: 'ميتفورمين',
    dosage: '500',
    dosageUnit: 'مجم',
    frequency: 'daily',
    times: ['08:00', '20:00'],
    inventory: 50,
  },
  {
    id: 2,
    name: 'ليسينوبريل',
    dosage: '10',
    dosageUnit: 'مجم',
    frequency: 'daily',
    times: ['09:00'],
    inventory: 25,
  },
  {
    id: 3,
    name: 'فيتامين د',
    dosage: '1000',
    dosageUnit: 'وحدة',
    frequency: 'weekly',
    times: ['10:00'], // Assuming on a specific day, simplified here
    inventory: 10,
  },
];

const MedicationReminders = () => {
  const [medications, setMedications] = useState(initialMedications);
  const [isDialogOpen, setIsDialogOpen] = useState(false);

  const AddMedicationDialog = () => (
    <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
      <DialogTrigger asChild>
        <Button>
          <Plus className="mr-2 h-4 w-4" /> إضافة دواء جديد
        </Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>إضافة دواء جديد</DialogTitle>
        </DialogHeader>
        {/* Form would go here */}
        <div className="grid gap-4 py-4">
          <Input placeholder="اسم الدواء" />
          <div className="grid grid-cols-2 gap-4">
            <Input type="number" placeholder="الجرعة" />
            <Input placeholder="الوحدة (مجم, مل)" />
          </div>
          <Select>
            <SelectTrigger><SelectValue placeholder="التكرار" /></SelectTrigger>
            <SelectContent>
              <SelectItem value="daily">يوميًا</SelectItem>
              <SelectItem value="weekly">أسبوعيًا</SelectItem>
              <SelectItem value="monthly">شهريًا</SelectItem>
            </SelectContent>
          </Select>
          <Input type="number" placeholder="المخزون الحالي" />
        </div>
        <DialogFooter>
          <Button type="submit" onClick={() => setIsDialogOpen(false)}>حفظ الدواء</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );

  return (
    <div className="container mx-auto p-4 md:p-8">
      <div className="flex justify-between items-center mb-8">
        <div className="text-center md:text-right">
          <Bell className="mx-auto md:mx-0 h-10 w-10 text-blue-500 mb-2" />
          <h1 className="text-3xl font-bold">تذكيرات الأدوية</h1>
          <p className="text-muted-foreground">لا تفوّت جرعة أخرى أبدًا.</p>
        </div>
        <AddMedicationDialog />
      </div>

      {/* Today's Schedule */}
      <Card className="mb-8">
        <CardHeader>
          <CardTitle>جدول اليوم</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {['08:00', '09:00', '10:00', '20:00'].map(time => (
              <div key={time} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div className="flex items-center space-x-3 space-x-reverse">
                  <Clock className="h-5 w-5 text-gray-500" />
                  <span className="font-mono text-lg">{time}</span>
                  <span className="font-semibold">
                    {medications.find(m => m.times.includes(time))?.name || 'لا يوجد دواء'}
                  </span>
                </div>
                <Button size="sm" variant={time < '12:00' ? 'default' : 'outline'} className={time < '12:00' ? 'bg-green-500' : ''}>
                  {time < '12:00' ? 'تم التناول' : 'تأكيد التناول'}
                </Button>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Medication List */}
      <Card>
        <CardHeader>
          <CardTitle>خزانة الأدوية</CardTitle>
        </CardHeader>
        <CardContent className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {medications.map(med => (
            <Card key={med.id} className="flex flex-col">
              <CardHeader>
                <div className="flex justify-between items-start">
                    <div>
                        <Pill className={`h-8 w-8 text-blue-500 mb-2`} />
                        <CardTitle>{med.name}</CardTitle>
                    </div>
                    <Badge variant={med.inventory < 15 ? 'destructive' : 'secondary'}>
                        المخزون: {med.inventory}
                    </Badge>
                </div>
              </CardHeader>
              <CardContent className="flex-grow">
                <p className="text-muted-foreground">الجرعة: {med.dosage} {med.dosageUnit}</p>
                <p className="text-muted-foreground">التكرار: {med.times.join(', ')}</p>
              </CardContent>
              <CardFooter className="flex justify-end space-x-2 space-x-reverse">
                <Button variant="outline" size="icon">
                  <Edit className="h-4 w-4" />
                </Button>
                <Button variant="destructive" size="icon">
                  <Trash2 className="h-4 w-4" />
                </Button>
              </CardFooter>
            </Card>
          ))}
        </CardContent>
      </Card>
    </div>
  );
};

export default MedicationReminders;
