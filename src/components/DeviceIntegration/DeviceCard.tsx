import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';

interface DeviceCardProps {
  name: string;
  description: string;
  icon: React.ReactNode;
  onConnect: () => void;
  isConnected: boolean;
}

const DeviceCard: React.FC<DeviceCardProps> = ({ name, description, icon, onConnect, isConnected }) => {
  return (
    <Card className="flex flex-col">
      <CardHeader className="flex-grow">
        <div className="flex items-center space-x-4">
          <div className="text-3xl">{icon}</div>
          <CardTitle>{name}</CardTitle>
        </div>
      </CardHeader>
      <CardContent className="flex-grow">
        <p className="text-sm text-muted-foreground">{description}</p>
      </CardContent>
      <div className="p-6 pt-0">
        <Button 
          onClick={onConnect} 
          className="w-full" 
          disabled={isConnected}
        >
          {isConnected ? 'متصل' : 'ربط'}
        </Button>
      </div>
    </Card>
  );
};

export default DeviceCard;
