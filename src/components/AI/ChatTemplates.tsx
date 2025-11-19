import React, { useState } from 'react';
import { Button } from '@/components/ui/button';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Input } from '@/components/ui/input';
import { 
  Search, 
  Filter,
  X,
  Star,
  Clock,
  Tag
} from 'lucide-react';
import { aiChatTemplates, templateCategories, ChatTemplate } from '@/data/aiChatTemplates';

interface ChatTemplatesProps {
  isOpen: boolean;
  onTemplateSelect: (template: ChatTemplate) => void;
  onClose: () => void;
}

const ChatTemplates: React.FC<ChatTemplatesProps> = ({ 
  isOpen,
  onTemplateSelect,
  onClose
}) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState<string>('الجميع');
  const [sortBy, setSortBy] = useState<'recent' | 'popular' | 'alphabetical'>('alphabetical');

  // Filter and sort templates
  const filteredTemplates = aiChatTemplates
    .filter(template => {
      const matchesSearch = template.title.toLowerCase().includes(searchTerm.toLowerCase()) || 
                           template.prompt.toLowerCase().includes(searchTerm.toLowerCase());
      
      const matchesCategory = selectedCategory === 'الجميع' || 
                             template.category === selectedCategory;
      
      return matchesSearch && matchesCategory;
    })
    .sort((a, b) => {
      if (sortBy === 'alphabetical') {
        return a.title.localeCompare(b.title);
      } else if (sortBy === 'recent') {
        return (b.lastUsed || 0) - (a.lastUsed || 0); // Assuming lastUsed is available
      } else if (sortBy === 'popular') {
        return (b.usageCount || 0) - (a.usageCount || 0); // Assuming usageCount is available
      }
      return 0;
    });

  // Mock data for sorting (if not available in your data)
  const getUsageData = (id: string) => {
    const mockUsage = {
      '1': { usageCount: 45, lastUsed: Date.now() - 3600000 * 2 }, // 2 hours ago
      '2': { usageCount: 30, lastUsed: Date.now() - 86400000 }, // 1 day ago
      '3': { usageCount: 60, lastUsed: Date.now() - 1800000 }, // 30 mins ago
      '4': { usageCount: 15, lastUsed: Date.now() - 604800000 }, // 7 days ago
      '5': { usageCount: 25, lastUsed: Date.now() - 3600000 }, // 1 hour ago
    };
    return mockUsage[id] || { usageCount: 0, lastUsed: 0 };
  };

  const sortedTemplates = filteredTemplates.map(template => ({
    ...template,
    ...(getUsageData(template.id))
  }));

  const categoryIcons = {
    'كتابة': <Tag className="h-4 w-4" />,
    'تحليل': <Clock className="h-4 w-4" />,
    'استشارات': <Star className="h-4 w-4" />,
    'مراجعات': <Search className="h-4 w-4" />,
    'الجميع': <Filter className="h-4 w-4" />
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 bg-black/50 flex">
      <div className="ml-auto h-full w-full max-w-md bg-white flex flex-col shadow-lg">
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b">
          <h2 className="text-lg font-bold">قوالب الاستفسارات الشائعة</h2>
          <Button variant="ghost" size="icon" onClick={onClose}>
            <X className="h-5 w-5" />
          </Button>
        </div>

        {/* Search and Filters */}
        <div className="p-4 border-b">
          {/* Search Bar */}
          <div className="relative mb-3">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
            <Input
              placeholder="ابحث في القوالب..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-10"
            />
          </div>

          {/* Category Filters */}
          <div className="flex flex-wrap gap-2 mb-3">
            <Button
              variant={selectedCategory === 'الجميع' ? 'default' : 'outline'}
              size="sm"
              onClick={() => setSelectedCategory('الجميع')}
              className="flex items-center gap-1"
            >
              {categoryIcons['الجميع']}
              الجميع
            </Button>
            {templateCategories.map(category => (
              <Button
                key={category}
                variant={selectedCategory === category ? 'default' : 'outline'}
                size="sm"
                onClick={() => setSelectedCategory(category)}
                className="flex items-center gap-1"
              >
                {categoryIcons[category]}
                {category}
              </Button>
            ))}
          </div>

          {/* Sort Options */}
          <div className="flex flex-wrap gap-2">
            <Button
              variant={sortBy === 'alphabetical' ? 'default' : 'outline'}
              size="sm"
              onClick={() => setSortBy('alphabetical')}
              className="flex items-center gap-1"
            >
              <span>ألفبائيًا</span>
            </Button>
            <Button
              variant={sortBy === 'popular' ? 'default' : 'outline'}
              size="sm"
              onClick={() => setSortBy('popular')}
              className="flex items-center gap-1"
            >
              <Star className="h-3 w-3" />
              الأكثر شيوعًا
            </Button>
            <Button
              variant={sortBy === 'recent' ? 'default' : 'outline'}
              size="sm"
              onClick={() => setSortBy('recent')}
              className="flex items-center gap-1"
            >
              <Clock className="h-3 w-3" />
              الأحدث
            </Button>
          </div>
        </div>

        {/* Templates List */}
        <ScrollArea className="flex-1 p-4">
          <div className="space-y-3">
            {sortedTemplates.length === 0 ? (
              <div className="text-center py-8">
                <p className="text-gray-500">لم يتم العثور على قوالب مطابقة</p>
                <p className="text-sm text-gray-400 mt-2">جرب تغيير الكلمة المفتاحية أو الفلتر</p>
              </div>
            ) : (
              sortedTemplates.map(template => (
                <div 
                  key={template.id}
                  className="border rounded-lg p-4 hover:bg-gray-50 cursor-pointer transition-all duration-200 ease-in-out transform hover:scale-[1.01]"
                  onClick={() => onTemplateSelect(template)}
                >
                  <div className="flex items-start">
                    <span className="text-2xl mr-3">{template.icon}</span>
                    <div className="flex-1">
                      <h3 className="font-medium text-sm md:text-base">{template.title}</h3>
                      <p className="text-xs text-gray-600 mt-1 line-clamp-2">
                        {template.prompt}
                      </p>
                      <div className="mt-2 flex flex-wrap gap-1">
                        <span className="inline-block px-2 py-1 text-xs bg-blue-100 text-blue-800 rounded-full">
                          {template.category}
                        </span>
                        {template.usageCount > 0 && (
                          <span className="inline-block px-2 py-1 text-xs bg-green-100 text-green-800 rounded-full">
                            {template.usageCount} استعمال
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </ScrollArea>

        {/* Footer */}
        <div className="p-4 border-t bg-gray-50 text-xs text-gray-500">
          <p>اختر قالبًا لبدء المحادثة مع الذكاء الاصطناعي</p>
          <p className="mt-1 text-gray-400">* يمكن تعديل القوالب بعد اختيارها</p>
        </div>
      </div>
    </div>
  );
};

export default ChatTemplates;