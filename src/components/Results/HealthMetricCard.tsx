
import React from 'react';
import { Card, CardContent } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip';
import { Info } from 'lucide-react';

interface Range {
  min: number;
  max: number;
}

interface HealthMetricCardProps {
  name: string;
  value: number;
  unit: string;
  normalRange: Range;
  description: string;
  severity?: 'normal' | 'warning' | 'critical';
}

const HealthMetricCard: React.FC<HealthMetricCardProps> = ({
  name,
  value,
  unit,
  normalRange,
  description,
  severity = 'normal'
}) => {
  // Calculate percentage value within a reasonable range for visualization
  const calculateProgress = () => {
    const rangeWidth = normalRange.max - normalRange.min;
    const centerPoint = normalRange.min + rangeWidth / 2;
    const extendedMin = normalRange.min - rangeWidth / 2;
    const extendedMax = normalRange.max + rangeWidth / 2;
    
    if (value < extendedMin) return 0;
    if (value > extendedMax) return 100;
    
    return ((value - extendedMin) / (extendedMax - extendedMin)) * 100;
  };
  
  // Determine color based on severity
  const getColor = () => {
    switch (severity) {
      case 'critical':
        return 'text-medical-red';
      case 'warning':
        return 'text-medical-amber';
      default:
        return 'text-medical-green';
    }
  };
  
  // Determine progress color based on severity
  const getProgressColor = () => {
    switch (severity) {
      case 'critical':
        return 'bg-medical-red';
      case 'warning':
        return 'bg-medical-amber';
      default:
        return 'bg-medical-green';
    }
  };

  return (
    <Card className="overflow-hidden">
      <CardContent className="p-5">
        <div className="flex justify-between items-start mb-3">
          <div className="flex items-center">
            <h4 className="font-medium">{name}</h4>
            <TooltipProvider>
              <Tooltip>
                <TooltipTrigger asChild>
                  <button className="mr-1 text-gray-400 hover:text-gray-600">
                    <Info className="h-4 w-4" />
                  </button>
                </TooltipTrigger>
                <TooltipContent side="top">
                  <p className="max-w-xs text-sm">{description}</p>
                </TooltipContent>
              </Tooltip>
            </TooltipProvider>
          </div>
          <div className={`font-bold ${getColor()}`}>
            {value} {unit}
          </div>
        </div>
        
        <div className="mt-4 mb-2">
          <Progress value={calculateProgress()} className={`h-2 ${getProgressColor()}`} />
        </div>
        
        <div className="flex justify-between text-xs text-gray-500">
          <span>{normalRange.min} {unit}</span>
          <span>النطاق الطبيعي</span>
          <span>{normalRange.max} {unit}</span>
        </div>
      </CardContent>
    </Card>
  );
};

export default HealthMetricCard;
