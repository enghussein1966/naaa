
import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { 
  Heart, 
  Utensils, 
  Activity, 
  Pill, 
  Calendar, 
  Users, 
  FileText,
  CheckCircle,
  Clock,
  AlertTriangle,
  MessageCircle
} from 'lucide-react';

interface Recommendation {
  id: string;
  category: 'lifestyle' | 'diet' | 'exercise' | 'medication' | 'followup';
  priority: 'low' | 'medium' | 'high' | 'urgent';
  title: string;
  description: string;
  timeline: string;
  completed: boolean;
  dueDate?: string;
}

interface Props {
  recommendations: Recommendation[];
  onMarkCompleted: (id: string) => void;
}

const MedicalRecommendations: React.FC<Props> = ({ recommendations, onMarkCompleted }) => {
  const [activeTab, setActiveTab] = useState('all');

  const getCategoryIcon = (category: string) => {
    switch (category) {
      case 'lifestyle':
        return <Heart className="h-4 w-4" />;
      case 'diet':
        return <Utensils className="h-4 w-4" />;
      case 'exercise':
        return <Activity className="h-4 w-4" />;
      case 'medication':
        return <Pill className="h-4 w-4" />;
      case 'followup':
        return <Calendar className="h-4 w-4" />;
      default:
        return <FileText className="h-4 w-4" />;
    }
  };

  const getCategoryLabel = (category: string) => {
    const labels = {
      lifestyle: 'نمط الحياة',
      diet: 'النظام الغذائي',
      exercise: 'التمارين',
      medication: 'الأدوية',
      followup: 'المتابعة'
    };
    return labels[category as keyof typeof labels];
  };

  const getPriorityBadge = (priority: string) => {
    const colors = {
      low: 'bg-blue-100 text-blue-800',
      medium: 'bg-amber-100 text-amber-800',
      high: 'bg-orange-100 text-orange-800',
      urgent: 'bg-red-100 text-red-800'
    };
    
    const labels = {
      low: 'عادي',
      medium: 'متوسط',
      high: 'مهم',
      urgent: 'عاجل'
    };

    return (
      <Badge className={colors[priority as keyof typeof colors]}>
        {labels[priority as keyof typeof labels]}
      </Badge>
    );
  };

  const filterRecommendations = (category: string) => {
    if (category === 'all') return recommendations;
    if (category === 'pending') return recommendations.filter(r => !r.completed);
    if (category === 'completed') return recommendations.filter(r => r.completed);
    return recommendations.filter(r => r.category === category);
  };

  const urgentRecommendations = recommendations.filter(r => r.priority === 'urgent' && !r.completed);

  return (
    <div className="space-y-6">
      {urgentRecommendations.length > 0 && (
        <Alert className="bg-red-50 border-red-200">
          <AlertTriangle className="h-4 w-4 text-red-600" />
          <AlertDescription className="text-red-800">
            <strong>تنبيه عاجل:</strong> لديك {urgentRecommendations.length} توصية عاجلة تحتاج انتباه فوري.
          </AlertDescription>
        </Alert>
      )}

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center justify-between text-medical-blue">
            <div className="flex items-center">
              <Users className="h-5 w-5 mr-2" />
              التوصيات الطبية الذكية
            </div>
            <Button variant="outline" size="sm" className="text-medical-blue border-medical-blue" asChild>
              <Link to="/ai-chat">
                <MessageCircle className="h-4 w-4 ml-1" />
                استشر الذكاء الاصطناعي
              </Link>
            </Button>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <Tabs value={activeTab} onValueChange={setActiveTab}>
            <TabsList className="grid grid-cols-4 mb-6">
              <TabsTrigger value="all">الكل ({recommendations.length})</TabsTrigger>
              <TabsTrigger value="pending">
                المعلقة ({recommendations.filter(r => !r.completed).length})
              </TabsTrigger>
              <TabsTrigger value="completed">
                المنجزة ({recommendations.filter(r => r.completed).length})
              </TabsTrigger>
              <TabsTrigger value="urgent">
                عاجل ({urgentRecommendations.length})
              </TabsTrigger>
            </TabsList>

            <TabsContent value={activeTab}>
              <div className="space-y-4">
                {filterRecommendations(activeTab).map((recommendation) => (
                  <div
                    key={recommendation.id}
                    className={`border rounded-lg p-4 transition-all hover:shadow-md ${
                      recommendation.completed ? 'bg-green-50 border-green-200' : ''
                    } ${
                      recommendation.priority === 'urgent' ? 'border-r-4 border-r-red-500' : ''
                    }`}
                  >
                    <div className="flex items-start justify-between mb-3">
                      <div className="flex items-center">
                        <div className={`p-2 rounded-full mr-3 ${
                          recommendation.completed ? 'bg-green-100' : 'bg-blue-100'
                        }`}>
                          {recommendation.completed ? (
                            <CheckCircle className="h-4 w-4 text-green-600" />
                          ) : (
                            getCategoryIcon(recommendation.category)
                          )}
                        </div>
                        <div>
                          <h3 className="font-bold text-lg">{recommendation.title}</h3>
                          <div className="flex items-center mt-1">
                            <Badge variant="outline" className="text-xs mr-2">
                              {getCategoryLabel(recommendation.category)}
                            </Badge>
                            {getPriorityBadge(recommendation.priority)}
                          </div>
                        </div>
                      </div>
                      
                      {!recommendation.completed && (
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => onMarkCompleted(recommendation.id)}
                          className="text-green-600 border-green-300 hover:bg-green-50"
                        >
                          تم الإنجاز
                        </Button>
                      )}
                    </div>
                    
                    <p className="text-gray-700 mb-3 mr-11">{recommendation.description}</p>
                    
                    <div className="flex items-center justify-between text-sm text-gray-500 mr-11">
                      <div className="flex items-center">
                        <Clock className="h-4 w-4 mr-1" />
                        <span>الإطار الزمني: {recommendation.timeline}</span>
                      </div>
                      {recommendation.dueDate && (
                        <div className="flex items-center">
                          <Calendar className="h-4 w-4 mr-1" />
                          <span>موعد الاستحقاق: {recommendation.dueDate}</span>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>
    </div>
  );
};

export default MedicalRecommendations;
