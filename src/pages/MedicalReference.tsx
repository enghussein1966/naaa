import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { 
  Brain, 
  Heart, 
  Wind, 
  Utensils, 
  Dumbbell, 
  Bone, 
  Waves, 
  Users, 
  Shield, 
  Activity, 
  ScanFace,
  ChevronDown,
  ChevronRight,
  Search,
  BookOpen,
  Microscope,
  Stethoscope,
  Database,
  Bot
} from 'lucide-react';
import { medicalReferenceData } from '@/data/medicalReference';
import { Input } from '@/components/ui/input';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';

const MedicalReference = () => {
  const [expandedSections, setExpandedSections] = useState<Record<string, boolean>>({
    bodySystems: true,
    medicalAI: true
  });
  const [searchTerm, setSearchTerm] = useState('');
  const [activeTab, setActiveTab] = useState('bodySystems');

  const toggleSection = (section: string) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }));
  };

  const getSystemIcon = (systemId: string) => {
    switch (systemId) {
      case 'nervous': return <Brain className="h-5 w-5" />;
      case 'cardiovascular': return <Heart className="h-5 w-5" />;
      case 'respiratory': return <Wind className="h-5 w-5" />;
      case 'digestive': return <Utensils className="h-5 w-5" />;
      case 'muscular': return <Dumbbell className="h-5 w-5" />;
      case 'skeletal': return <Bone className="h-5 w-5" />;
      case 'urinary': return <Waves className="h-5 w-5" />;
      case 'reproductive': return <Users className="h-5 w-5" />;
      case 'lymphatic': return <Shield className="h-5 w-5" />;
      case 'endocrine': return <Activity className="h-5 w-5" />;
      case 'integumentary': return <ScanFace className="h-5 w-5" />;
      default: return <Activity className="h-5 w-5" />;
    }
  };

  const filterBodySystems = () => {
    if (!searchTerm) return medicalReferenceData.bodySystems;
    
    return medicalReferenceData.bodySystems.filter(system => 
      system.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      system.description.toLowerCase().includes(searchTerm.toLowerCase()) ||
      system.keyDiseases.some(disease => disease.toLowerCase().includes(searchTerm.toLowerCase())) ||
      system.functions.some(func => func.toLowerCase().includes(searchTerm.toLowerCase()))
    );
  };

  const renderBodySystem = (system: any) => (
    <Card key={system.id} className="mb-4">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          {getSystemIcon(system.id)}
          <span>{system.name}</span>
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <h4 className="font-semibold mb-2">Description</h4>
            <p className="text-sm text-muted-foreground">{system.description}</p>
            
            {system.mass && (
              <div className="mt-2">
                <h4 className="font-semibold">Mass</h4>
                <p className="text-sm">{system.mass}</p>
              </div>
            )}
            
            {system.includes && (
              <div className="mt-2">
                <h4 className="font-semibold">Includes</h4>
                <p className="text-sm">{system.includes.join(', ')}</p>
              </div>
            )}
            
            {system.bloodVolume && (
              <div className="mt-2">
                <h4 className="font-semibold">Blood Volume</h4>
                <p className="text-sm">{system.bloodVolume}</p>
              </div>
            )}
          </div>
          
          <div>
            <h4 className="font-semibold mb-2">Main Organs</h4>
            <ul className="space-y-1">
              {system.mainOrgans?.map((organ: any, index: number) => (
                <li key={index} className="text-sm">
                  <span className="font-medium">{organ.name}</span>
                  {organ.weight && <span className="text-muted-foreground"> ({organ.weight})</span>}
                  {organ.percentage && <span className="text-muted-foreground"> {organ.percentage}</span>}
                </li>
              ))}
              {system.maleOrgans && (
                <div className="mt-2">
                  <h5 className="font-medium">Male</h5>
                  {system.maleOrgans.map((organ: any, index: number) => (
                    <li key={`male-${index}`} className="text-sm ml-2">
                      <span className="font-medium">{organ.name}</span>
                      {organ.weight && <span className="text-muted-foreground"> ({organ.weight})</span>}
                    </li>
                  ))}
                </div>
              )}
              {system.femaleOrgans && (
                <div className="mt-2">
                  <h5 className="font-medium">Female</h5>
                  {system.femaleOrgans.map((organ: any, index: number) => (
                    <li key={`female-${index}`} className="text-sm ml-2">
                      <span className="font-medium">{organ.name}</span>
                      {organ.weight && <span className="text-muted-foreground"> ({organ.weight})</span>}
                    </li>
                  ))}
                </div>
              )}
            </ul>
          </div>
        </div>
        
        {system.systemDistribution && (
          <div className="mt-3">
            <h4 className="font-semibold">System Distribution</h4>
            <p className="text-sm">{system.systemDistribution}</p>
          </div>
        )}
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-3">
          <div>
            <h4 className="font-semibold mb-2">Functions</h4>
            <ul className="space-y-1">
              {system.functions?.map((func: string, index: number) => (
                <li key={index} className="text-sm flex items-start">
                  <span className="mr-2">•</span>
                  <span>{func}</span>
                </li>
              ))}
            </ul>
          </div>
          
          <div>
            <h4 className="font-semibold mb-2">Common Tests</h4>
            <ul className="space-y-1">
              {system.commonTests?.map((test: string, index: number) => (
                <li key={index} className="text-sm flex items-start">
                  <span className="mr-2">•</span>
                  <span>{test}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
        
        <div className="mt-3">
          <h4 className="font-semibold mb-2">Key Diseases</h4>
          <div className="flex flex-wrap gap-2">
            {system.keyDiseases?.map((disease: string, index: number) => (
              <Badge key={index} variant="secondary">{disease}</Badge>
            ))}
          </div>
        </div>
      </CardContent>
    </Card>
  );

  const renderAISection = (section: any, title: string, level = 0) => {
    if (typeof section === 'string') {
      return <p className="text-sm">{section}</p>;
    }
    
    if (Array.isArray(section)) {
      return (
        <ul className={`space-y-${level === 0 ? '2' : '1'}`}>
          {section.map((item: any, index: number) => (
            <li key={index} className={`text-sm flex items-start ${level === 0 ? '' : 'ml-4'}`}>
              <span className="mr-2">•</span>
              {typeof item === 'string' ? item : renderAISection(item, '', level + 1)}
            </li>
          ))}
        </ul>
      );
    }
    
    if (typeof section === 'object') {
      return (
        <div className="space-y-3">
          {Object.entries(section).map(([key, value]) => {
            // Skip subtitle for main sections
            if (key === 'subtitle') return null;
            
            return (
              <div key={key} className={level > 0 ? 'ml-4' : ''}>
                <h4 className={`font-${level === 0 ? 'semibold' : 'medium'} mb-1 capitalize`}>
                  {key.replace(/([A-Z])/g, ' $1').trim()}
                </h4>
                {renderAISection(value, '', level + 1)}
              </div>
            );
          })}
        </div>
      );
    }
    
    return <p className="text-sm">{String(section)}</p>;
  };

  const renderAIPipeline = (pipeline: any) => (
    <Card key={pipeline.name} className="mb-4">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Database className="h-5 w-5" />
          {pipeline.name}
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-2">
          {pipeline.steps.map((step: string, index: number) => (
            <div key={index} className="flex items-start">
              <div className="flex-shrink-0 h-6 w-6 rounded-full bg-primary flex items-center justify-center text-primary-foreground text-xs mr-3 mt-0.5">
                {index + 1}
              </div>
              <p className="text-sm">{step}</p>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );

  return (
    <div className="min-h-screen bg-gray-50 p-4 md:p-8">
      <div className="max-w-7xl mx-auto">
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-3 mb-4">
            <BookOpen className="h-10 w-10 text-blue-600" />
            <h1 className="text-4xl font-bold">Medical Reference Guide</h1>
          </div>
          <p className="text-muted-foreground max-w-2xl mx-auto">
            Comprehensive overview of body systems and medical AI analysis algorithms
          </p>
        </div>

        <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="bodySystems" className="flex items-center gap-2">
              <Stethoscope className="h-4 w-4" />
              Body Systems
            </TabsTrigger>
            <TabsTrigger value="medicalAI" className="flex items-center gap-2">
              <Bot className="h-4 w-4" />
              Medical AI Algorithms
            </TabsTrigger>
          </TabsList>

          <TabsContent value="bodySystems" className="space-y-6">
            {/* Search */}
            <div className="mb-6">
              <div className="relative max-w-md mx-auto">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                <Input
                  placeholder="Search body systems..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>

            <div className="space-y-4">
              {filterBodySystems().map(system => renderBodySystem(system))}
            </div>
          </TabsContent>

          <TabsContent value="medicalAI" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2 space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Microscope className="h-5 w-5" />
                      {medicalReferenceData.medicalAI.imaging.name}
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      <div>
                        <h4 className="font-semibold mb-2">Domains</h4>
                        <div className="flex flex-wrap gap-2">
                          {medicalReferenceData.medicalAI.imaging.domains.map((domain, index) => (
                            <Badge key={index} variant="outline">{domain}</Badge>
                          ))}
                        </div>
                      </div>
                      
                      <div>
                        <h4 className="font-semibold mb-2">Tasks</h4>
                        <div className="flex flex-wrap gap-2">
                          {medicalReferenceData.medicalAI.imaging.tasks.map((task, index) => (
                            <Badge key={index} variant="secondary">{task}</Badge>
                          ))}
                        </div>
                      </div>
                      
                      <div>
                        <h4 className="font-semibold mb-2">Core Models</h4>
                        {renderAISection(medicalReferenceData.medicalAI.imaging.coreModels, 'Core Models')}
                      </div>
                      
                      <div>
                        <h4 className="font-semibold mb-2">Use Cases</h4>
                        {renderAISection(medicalReferenceData.medicalAI.imaging.useCases, 'Use Cases')}
                      </div>
                      
                      <div>
                        <h4 className="font-semibold mb-2">Quality & Safety</h4>
                        {renderAISection(medicalReferenceData.medicalAI.imaging.qualitySafety, 'Quality & Safety')}
                      </div>
                    </div>
                  </CardContent>
                </Card>
                
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Database className="h-5 w-5" />
                      {medicalReferenceData.medicalAI.implementationPipelines.name}
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div>
                      {medicalReferenceData.medicalAI.implementationPipelines.pipelines.map(pipeline => 
                        renderAIPipeline(pipeline)
                      )}
                    </div>
                  </CardContent>
                </Card>
              </div>
              
              <div className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <ScanFace className="h-5 w-5" />
                      {medicalReferenceData.medicalAI.digitalPathology.name}
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <p className="text-sm text-muted-foreground mb-2">
                      {medicalReferenceData.medicalAI.digitalPathology.subtitle}
                    </p>
                    <div>
                      <h4 className="font-semibold mb-2">Tasks</h4>
                      <div className="flex flex-wrap gap-2 mb-3">
                        {medicalReferenceData.medicalAI.digitalPathology.tasks.map((task, index) => (
                          <Badge key={index} variant="secondary">{task}</Badge>
                        ))}
                      </div>
                      <h4 className="font-semibold mb-2">Models</h4>
                      {renderAISection(medicalReferenceData.medicalAI.digitalPathology.models, 'Models')}
                    </div>
                  </CardContent>
                </Card>
                
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Heart className="h-5 w-5" />
                      {medicalReferenceData.medicalAI.physiologicalSignals.name}
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <p className="text-sm text-muted-foreground mb-2">
                      {medicalReferenceData.medicalAI.physiologicalSignals.subtitle}
                    </p>
                    <div>
                      <h4 className="font-semibold mb-2">Tasks</h4>
                      <div className="flex flex-wrap gap-2 mb-3">
                        {medicalReferenceData.medicalAI.physiologicalSignals.tasks.map((task, index) => (
                          <Badge key={index} variant="secondary">{task}</Badge>
                        ))}
                      </div>
                      <h4 className="font-semibold mb-2">Models</h4>
                      {renderAISection(medicalReferenceData.medicalAI.physiologicalSignals.models, 'Models')}
                      <h4 className="font-semibold mb-2 mt-3">Examples</h4>
                      {renderAISection(medicalReferenceData.medicalAI.physiologicalSignals.examples, 'Examples')}
                      <h4 className="font-semibold mb-2 mt-3">Pre-processing</h4>
                      {renderAISection(medicalReferenceData.medicalAI.physiologicalSignals.preprocessing, 'Pre-processing')}
                    </div>
                  </CardContent>
                </Card>
                
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Utensils className="h-5 w-5" />
                      {medicalReferenceData.medicalAI.laboratoryData.name}
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div>
                      <h4 className="font-semibold mb-2">Tasks</h4>
                      <div className="flex flex-wrap gap-2 mb-3">
                        {medicalReferenceData.medicalAI.laboratoryData.tasks.map((task, index) => (
                          <Badge key={index} variant="secondary">{task}</Badge>
                        ))}
                      </div>
                      <h4 className="font-semibold mb-2">Models</h4>
                      {renderAISection(medicalReferenceData.medicalAI.laboratoryData.models, 'Models')}
                      <h4 className="font-semibold mb-2 mt-3">Best Practices</h4>
                      {renderAISection(medicalReferenceData.medicalAI.laboratoryData.bestPractices, 'Best Practices')}
                    </div>
                  </CardContent>
                </Card>
                
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Shield className="h-5 w-5" />
                      {medicalReferenceData.medicalAI.privacyGovernance.name}
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      {medicalReferenceData.medicalAI.privacyGovernance.techniques.map((technique, index) => (
                        <div key={index} className="border-l-4 border-primary pl-3 py-1">
                          <h4 className="font-semibold">{technique.name}</h4>
                          <p className="text-sm text-muted-foreground">{technique.description}</p>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              </div>
              
              <Card className="lg:col-span-3">
                <CardHeader>
                  <CardTitle>Suggested AI-Powered Medical Modules</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {medicalReferenceData.medicalAI.suggestedModules.map((module, index) => (
                      <Card key={index} className="hover:shadow-md transition-shadow">
                        <CardHeader>
                          <CardTitle className="text-lg flex items-center gap-2">
                            {getSystemIcon(module.name.toLowerCase().includes('chest') ? 'respiratory' : 
                              module.name.toLowerCase().includes('brain') ? 'nervous' : 
                              module.name.toLowerCase().includes('cardiac') ? 'cardiovascular' : 
                              module.name.toLowerCase().includes('lab') ? 'laboratoryData' : 'medicalAI')}
                            {module.name}
                          </CardTitle>
                        </CardHeader>
                        <CardContent>
                          <p className="text-sm text-muted-foreground mb-2">{module.description}</p>
                          <div className="bg-muted p-3 rounded-md">
                            <p className="text-xs font-mono">{module.implementation}</p>
                          </div>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

export default MedicalReference;