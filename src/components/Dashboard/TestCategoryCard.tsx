
import React from 'react';
import { Card, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Link } from 'react-router-dom';

interface TestCategoryCardProps {
  icon: React.ReactNode;
  title: string;
  description: string;
  color: string;
  link: string;
}

const TestCategoryCard: React.FC<TestCategoryCardProps> = ({
  icon,
  title,
  description,
  color,
  link
}) => {
  return (
    <Card className="overflow-hidden transition-all hover:shadow-md">
      <div className={`h-2 ${color}`}></div>
      <CardContent className="pt-6 pb-4">
        <div className="flex items-center justify-center mb-4">
          <div className={`p-3 rounded-full ${color.replace('bg-', 'bg-').replace('medical-', 'medical-').replace(')', '/10)')} text-${color.replace('bg-', '')}`}>
            {icon}
          </div>
        </div>
        <h3 className="text-lg font-bold text-center mb-2">{title}</h3>
        <p className="text-gray-500 text-sm text-center mb-4">{description}</p>
        <div className="flex justify-center">
          <Button asChild className={color.replace('bg-', '') + ' hover:opacity-90 w-full'}>
            <Link to={link}>اختيار هذا التحليل</Link>
          </Button>
        </div>
      </CardContent>
    </Card>
  );
};

export default TestCategoryCard;
