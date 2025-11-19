import React, { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { MapPin, Plus, Edit, Trash2, Phone } from 'lucide-react';
import AddLabModal from '@/components/Laboratories/AddLabModal';
import EditLabModal from '@/components/Laboratories/EditLabModal';
import ConfirmationDialog from '@/components/DeviceIntegration/ConfirmationDialog'; // Reusing this component

const Laboratories = () => {
  const [labs, setLabs] = useState([
    { id: 1, name: 'مختبر الديوانية المركزي', location: 'العراق, الديوانية', phone: '+964 781 642 4887' },
    { id: 2, name: 'مختبر الشفاء الحديث', location: 'العراق, الديوانية', phone: '+964 780 123 4567' },
  ]);
  const [isAddModalOpen, setAddModalOpen] = useState(false);
  const [isDeleteModalOpen, setDeleteModalOpen] = useState(false);
  const [isEditModalOpen, setEditModalOpen] = useState(false);
  const [selectedLab, setSelectedLab] = useState<any>(null);

  const handleAddLab = (lab: { name: string; location: string; phone: string }) => {
    setLabs([...labs, { ...lab, id: Date.now() }]); // Use timestamp for unique ID
  };

  const handleDeleteClick = (lab: any) => {
    setSelectedLab(lab);
    setDeleteModalOpen(true);
  };

  const handleConfirmDelete = () => {
    if (selectedLab) {
      setLabs(labs.filter(lab => lab.id !== selectedLab.id));
    }
    setDeleteModalOpen(false);
    setSelectedLab(null);
  };

  const handleEditClick = (lab: any) => {
    setSelectedLab(lab);
    setEditModalOpen(true);
  };

  const handleUpdateLab = (updatedLab: { id: number; name: string; location: string; phone: string }) => {
    setLabs(labs.map(lab => lab.id === updatedLab.id ? updatedLab : lab));
  };

  return (
    <div className="flex-1 space-y-4 p-8 pt-6">
      <div className="flex items-center justify-between space-y-2">
        <h2 className="text-3xl font-bold tracking-tight">إدارة المختبرات</h2>
        <Button onClick={() => setAddModalOpen(true)}>
          <Plus className="ml-2 h-4 w-4" />
          إضافة مختبر جديد
        </Button>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {labs.map(lab => (
          <Card key={lab.id}>
            <CardHeader>
              <CardTitle>{lab.name}</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2 mb-4">
                <div className="flex items-center text-muted-foreground">
                  <MapPin className="ml-2 h-4 w-4" />
                  <span>{lab.location}</span>
                </div>
                <div className="flex items-center text-muted-foreground">
                  <Phone className="ml-2 h-4 w-4" />
                  <span>{lab.phone}</span>
                </div>
              </div>
              <div className="flex justify-end gap-2">
                <Button variant="ghost" size="icon" onClick={() => handleEditClick(lab)}>
                  <Edit className="h-4 w-4" />
                </Button>
                <Button variant="ghost" size="icon" onClick={() => handleDeleteClick(lab)}>
                  <Trash2 className="h-4 w-4 text-red-500" />
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <AddLabModal 
        isOpen={isAddModalOpen}
        onClose={() => setAddModalOpen(false)}
        onAddLab={handleAddLab}
      />

      <ConfirmationDialog 
        isOpen={isDeleteModalOpen}
        onClose={() => setDeleteModalOpen(false)}
        onConfirm={handleConfirmDelete}
        title={`حذف مختبر "${selectedLab?.name}"`}
        description="هل أنت متأكد أنك تريد حذف هذا المختبر؟ لا يمكن التراجع عن هذا الإجراء."
      />

      <EditLabModal 
        isOpen={isEditModalOpen}
        onClose={() => setEditModalOpen(false)}
        onUpdateLab={handleUpdateLab}
        lab={selectedLab}
      />
    </div>
  );
};

export default Laboratories;