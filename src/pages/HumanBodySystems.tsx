import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { 
  Search, 
  Brain, 
  Heart, 
  Wind, 
  Utensils, 
  Waves, 
  Dumbbell,
  Shield,
  Activity,
  ScanFace,
  Users,
  Microscope,
  ChevronRight,
  BookOpen,
  Eye
} from 'lucide-react';
import { humanBodySystems } from '@/data/humanBodySystems';
import { useLanguage } from '@/hooks/useLanguage';

const HumanBodySystems = () => {
  const { language } = useLanguage();
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedSystem, setSelectedSystem] = useState<string | null>(null);

  const getSystemIcon = (systemId: string) => {
    switch (systemId) {
      case 'nervous': return <Brain className="h-5 w-5" />;
      case 'cardiovascular': return <Heart className="h-5 w-5" />;
      case 'respiratory': return <Wind className="h-5 w-5" />;
      case 'digestive': return <Utensils className="h-5 w-5" />;
      case 'urinary': return <Waves className="h-5 w-5" />;
      case 'musculoskeletal': return <Dumbbell className="h-5 w-5" />;
      case 'lymphatic': return <Shield className="h-5 w-5" />;
      case 'endocrine': return <Activity className="h-5 w-5" />;
      case 'integumentary': return <ScanFace className="h-5 w-5" />;
      case 'hematologic': return <Microscope className="h-5 w-5" />;
      case 'sensory': return <Eye className="h-5 w-5" />;
      case 'reproductive': return <Users className="h-5 w-5" />;
      default: return <Activity className="h-5 w-5" />;
    }
  };

  const getTranslatedText = (text: { en: string; ar: string }) => {
    return language === 'ar' ? text.ar : text.en;
  };

  const getTranslatedArray = (array: { en: string[]; ar: string[] }) => {
    return language === 'ar' ? array.ar : array.en;
  };

  const filterSystems = () => {
    if (!searchTerm) return humanBodySystems;
    
    return humanBodySystems.filter(system => 
      getTranslatedText(system.name).toLowerCase().includes(searchTerm.toLowerCase()) ||
      getTranslatedText(system.definition).toLowerCase().includes(searchTerm.toLowerCase()) ||
      getTranslatedArray(system.mainOrgans).some(organ => organ.toLowerCase().includes(searchTerm.toLowerCase())) ||
      getTranslatedArray(system.commonDisorders).some(disorder => disorder.toLowerCase().includes(searchTerm.toLowerCase()))
    );
  };

  const renderSystemCard = (system: any) => (
    <Card 
      key={system.id} 
      className="mb-4 cursor-pointer hover:shadow-md transition-shadow"
      onClick={() => setSelectedSystem(system.id)}
    >
      <CardHeader>
        <CardTitle className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            {getSystemIcon(system.id)}
            <span>{getTranslatedText(system.name)}</span>
          </div>
          <ChevronRight className="h-5 w-5 text-muted-foreground" />
        </CardTitle>
      </CardHeader>
      <CardContent>
        <p className="text-sm text-muted-foreground mb-3">
          {getTranslatedText(system.definition)}
        </p>
        
        <div className="flex flex-wrap gap-2 mb-3">
          {getTranslatedArray(system.mainOrgans).slice(0, 3).map((organ: string, index: number) => (
            <Badge key={index} variant="secondary">{organ}</Badge>
          ))}
          {getTranslatedArray(system.mainOrgans).length > 3 && (
            <Badge variant="outline">+{getTranslatedArray(system.mainOrgans).length - 3} more</Badge>
          )}
        </div>
        
        <div className="flex flex-wrap gap-2">
          {getTranslatedArray(system.commonDisorders).slice(0, 2).map((disorder: string, index: number) => (
            <Badge key={index} variant="outline">{disorder}</Badge>
          ))}
        </div>
      </CardContent>
    </Card>
  );

  const renderSystemDetail = (system: any) => (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold flex items-center gap-3">
          {getSystemIcon(system.id)}
          {getTranslatedText(system.name)}
        </h1>
        <Button variant="outline" onClick={() => setSelectedSystem(null)}>
          {language === 'ar' ? 'العودة إلى القائمة' : 'Back to List'}
        </Button>
      </div>
      
      <Card>
        <CardHeader>
          <CardTitle>
            {language === 'ar' ? 'التعريف' : 'Definition'}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p>{getTranslatedText(system.definition)}</p>
        </CardContent>
      </Card>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>
              {language === 'ar' ? 'الأعضاء الرئيسية' : 'Main Organs'}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2">
              {getTranslatedArray(system.mainOrgans).map((organ: string, index: number) => (
                <li key={index} className="flex items-start">
                  <span className="mr-2">•</span>
                  <span>{organ}</span>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader>
            <CardTitle>
              {language === 'ar' ? 'الهيكل والوظيفة' : 'Structure and Function'}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p>{getTranslatedText(system.structureAndFunction)}</p>
          </CardContent>
        </Card>
      </div>
      
      <Card>
        <CardHeader>
          <CardTitle>
            {language === 'ar' ? 'الآليات/المسارات' : 'Mechanisms/Pathways'}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p>{getTranslatedText(system.mechanisms)}</p>
        </CardContent>
      </Card>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>
              {language === 'ar' ? 'القياسات الرئيسية' : 'Key Measurements'}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2">
              {getTranslatedArray(system.keyMeasurements).map((measurement: string, index: number) => (
                <li key={index} className="flex items-start">
                  <span className="mr-2">•</span>
                  <span>{measurement}</span>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader>
            <CardTitle>
              {language === 'ar' ? 'الاختبارات الشائعة' : 'Common Tests'}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2">
              {getTranslatedArray(system.commonTests).map((test: string, index: number) => (
                <li key={index} className="flex items-start">
                  <span className="mr-2">•</span>
                  <span>{test}</span>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>
              {language === 'ar' ? 'الاضطرابات الشائعة' : 'Common Disorders'}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2">
              {getTranslatedArray(system.commonDisorders).map((disorder: string, index: number) => (
                <li key={index} className="flex items-start">
                  <span className="mr-2">•</span>
                  <span>{disorder}</span>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader>
            <CardTitle>
              {language === 'ar' ? 'علامات الطوارئ' : 'Emergency Signs'}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2">
              {getTranslatedArray(system.emergencySigns).map((sign: string, index: number) => (
                <li key={index} className="flex items-start">
                  <span className="mr-2">•</span>
                  <span>{sign}</span>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      </div>
      
      <Card>
        <CardHeader>
          <CardTitle>
            {language === 'ar' ? 'طريقة الشرح في الفصل' : 'Classroom Explanation Method'}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p>{getTranslatedText(system.teachingMethod)}</p>
        </CardContent>
      </Card>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>
              {language === 'ar' ? 'تشبيه بسيط' : 'Simple Analogy'}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p>{getTranslatedText(system.analogy)}</p>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader>
            <CardTitle>
              {language === 'ar' ? 'أسئلة التقييم السريعة' : 'Quick Evaluation Questions'}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2">
              {getTranslatedArray(system.quickQuestions).map((question: string, index: number) => (
                <li key={index} className="flex items-start">
                  <span className="mr-2">{index + 1}.</span>
                  <span>{question}</span>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      </div>
    </div>
  );

  const selectedSystemData = humanBodySystems.find(sys => sys.id === selectedSystem);

  return (
    <div className="min-h-screen bg-gray-50 p-4 md:p-8">
      <div className="max-w-7xl mx-auto">
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-3 mb-4">
            <BookOpen className="h-10 w-10 text-blue-600" />
            <h1 className="text-4xl font-bold">
              {language === 'ar' ? 'أنظمة الجسم البشري' : 'Human Body Systems'}
            </h1>
          </div>
          <p className="text-muted-foreground max-w-2xl mx-auto">
            {language === 'ar' 
              ? 'دليل شامل لأنظمة الجسم البشري مع معلومات مفصلة عن كل نظام' 
              : 'Comprehensive guide to human body systems with detailed information on each system'}
          </p>
        </div>

        {!selectedSystem ? (
          <div className="space-y-6">
            {/* Search */}
            <div className="mb-6">
              <div className="relative max-w-md mx-auto">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                <Input
                  placeholder={language === 'ar' ? 'البحث في أنظمة الجسم...' : 'Search body systems...'}
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>

            <div className="space-y-4">
              {filterSystems().map(system => renderSystemCard(system))}
            </div>
          </div>
        ) : selectedSystemData ? (
          renderSystemDetail(selectedSystemData)
        ) : null}
      </div>
    </div>
  );
};

export default HumanBodySystems;