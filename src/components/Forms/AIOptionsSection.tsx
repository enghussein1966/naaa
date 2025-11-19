
import React from 'react';
import { Switch } from '@/components/ui/switch';
import { Label } from '@/components/ui/label';
import { Button } from '@/components/ui/button';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Badge } from '@/components/ui/badge';
import { Slider } from '@/components/ui/slider';

interface AIModel {
  id: string;
  name: string;
  description: string;
  recommended: boolean;
}

interface Props {
  formData: any;
  aiAnalysisLevel: number;
  setAiAnalysisLevel: (value: number) => void;
  handleAIToggle: (checked: boolean) => void;
  aiModels: AIModel[];
}

const AIOptionsSection: React.FC<Props> = ({
  formData,
  aiAnalysisLevel,
  setAiAnalysisLevel,
  handleAIToggle,
  aiModels,
}) => (
  <div className="bg-purple-50 border border-purple-100 rounded-md p-4 mb-6">
    <div className="flex items-center justify-between mb-2">
      <div className="flex items-center font-bold text-purple-700">
        <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 mr-2" viewBox="0 0 20 20" fill="currentColor">
          <path fillRule="evenodd" d="M11.49 3.17c-.38-1.56-2.6-1.56-2.98 0a1.532 1.532 0 01-2.286.948c-1.372-.836-2.942.734-2.106 2.106.54.886.061 2.042-.947 2.287-1.561.379-1.561 2.6 0 2.978a1.532 1.532 0 01.947 2.287c-.836 1.372.734 2.942 2.106 2.106a1.532 1.532 0 012.287.947c.379 1.561 2.6 1.561 2.978 0a1.533 1.533 0 012.287-.947c1.372.836 2.942-.734 2.106-2.106a1.533 1.533 0 01.947-2.287c1.561-.379 1.561-2.6 0-2.978a1.532 1.532 0 01-.947-2.287c.836-1.372-.734-2.942-2.106-2.106a1.532 1.532 0 01-2.287-.947zM10 13a3 3 0 100-6 3 3 0 000 6z" clipRule="evenodd" />
        </svg>
        <h3>خيارات التحليل المتقدم بالذكاء الاصطناعي</h3>
      </div>
      <div className="flex items-center space-x-2">
        <Switch 
          id="useAI" 
          checked={formData.useAI}
          onCheckedChange={handleAIToggle}
        />
        <Label htmlFor="useAI" className="mr-2">تفعيل التحليل بالذكاء الاصطناعي</Label>
      </div>
    </div>
    {formData.useAI && (
      <div className="space-y-4">
        <div className="space-y-2">
          <div className="flex justify-between">
            <Label>عمق التحليل الذكي</Label>
            <span className="text-xs bg-purple-100 text-purple-800 px-2 py-0.5 rounded">
              {aiAnalysisLevel < 30 ? 'أساسي' : aiAnalysisLevel < 70 ? 'متوسط' : 'متقدم جداً'}
            </span>
          </div>
          <Slider
            defaultValue={[50]}
            max={100}
            step={1}
            value={[aiAnalysisLevel]}
            onValueChange={(value) => setAiAnalysisLevel(value[0])}
            className="py-2"
          />
          <div className="flex justify-between text-xs text-gray-500">
            <span>سرعة أعلى</span>
            <span>دقة أعلى</span>
          </div>
        </div>
        <div className="space-y-2">
          <Label className="flex items-center">
            <span>نموذج الذكاء الاصطناعي المستخدم</span>
          </Label>
          <Dialog>
            <DialogTrigger asChild>
              <Button variant="outline" className="w-full justify-start">
                <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 mr-2 text-purple-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
                MedGPT-4 (متقدم)
                <Badge className="mr-2 bg-purple-100 text-purple-800 hover:bg-purple-200" variant="outline">موصى به</Badge>
              </Button>
            </DialogTrigger>
            <DialogContent className="max-w-3xl">
              <DialogHeader>
                <DialogTitle className="text-xl font-bold">اختر نموذج الذكاء الاصطناعي</DialogTitle>
              </DialogHeader>
              <ScrollArea className="h-[60vh] rounded-md border p-4">
                <div className="grid gap-4">
                  {aiModels.map(model => (
                    <div 
                      key={model.id}
                      className={`border rounded-lg p-4 cursor-pointer hover:bg-gray-50 transition-colors ${model.recommended ? 'border-purple-300 bg-purple-50' : ''}`}
                    >
                      <div className="flex items-start justify-between">
                        <div>
                          <div className="flex items-center">
                            <h3 className="font-medium text-lg">{model.name}</h3>
                            {model.recommended && (
                              <Badge className="mr-2 bg-purple-100 text-purple-800 hover:bg-purple-200" variant="outline">
                                موصى به
                              </Badge>
                            )}
                          </div>
                          <p className="text-gray-600 mt-1">{model.description}</p>
                        </div>
                        <Button size="sm" variant="outline">اختيار</Button>
                      </div>
                      <div className="mt-4 grid grid-cols-2 gap-3 text-sm">
                        <div className="flex items-center">
                          <span className="p-1 bg-blue-100 text-blue-600 rounded mr-2">
                            <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                            </svg>
                          </span>
                          <span>يدعم اللغة العربية</span>
                        </div>
                        <div className="flex items-center">
                          <span className="p-1 bg-green-100 text-green-600 rounded mr-2">
                            <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                            </svg>
                          </span>
                          <span>تشخيص متعدد الأمراض</span>
                        </div>
                        <div className="flex items-center">
                          <span className="p-1 bg-purple-100 text-purple-600 rounded mr-2">
                            <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                            </svg>
                          </span>
                          <span>تحليل صور متقدم</span>
                        </div>
                        <div className="flex items-center">
                          <span className="p-1 bg-amber-100 text-amber-600 rounded mr-2">
                            <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                            </svg>
                          </span>
                          <span>توصيات علاجية</span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </ScrollArea>
            </DialogContent>
          </Dialog>
        </div>
      </div>
    )}
  </div>
);

export default AIOptionsSection;
