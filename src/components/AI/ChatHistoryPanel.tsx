import React, { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { ScrollArea } from '@/components/ui/scroll-area';
import { 
  History, 
  Trash2, 
  X, 
  MessageSquare,
  Calendar,
  Clock,
  Search,
  ChevronDown,
  ChevronUp
} from 'lucide-react';
import { ChatHistoryItem, getChatHistory, deleteChatSession } from '@/utils/chatHistory';

interface ChatHistoryPanelProps {
  isOpen: boolean;
  onClose: () => void;
  onLoadChat: (chat: ChatHistoryItem) => void;
  onClearHistory: () => void;
}

const ChatHistoryPanel: React.FC<ChatHistoryPanelProps> = ({ 
  isOpen, 
  onClose, 
  onLoadChat,
  onClearHistory
}) => {
  const [history, setHistory] = useState<ChatHistoryItem[]>([]);
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [isFiltering, setIsFiltering] = useState(false);
  const [showFilters, setShowFilters] = useState(false);

  // Load history when component mounts or isOpen changes
  useEffect(() => {
    if (isOpen) {
      loadHistory();
    }
  }, [isOpen]);

  const loadHistory = () => {
    const chatHistory = getChatHistory();
    // Sort by timestamp (newest first)
    chatHistory.sort((a, b) => b.timestamp - a.timestamp);
    setHistory(chatHistory);
  };

  const handleDelete = (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    setDeletingId(id);
    
    setTimeout(() => {
      deleteChatSession(id);
      loadHistory();
      setDeletingId(null);
    }, 300);
  };

  const handleLoadChat = (chat: ChatHistoryItem) => {
    onLoadChat(chat);
    onClose();
  };

  const handleClearAll = () => {
    if (window.confirm('هل أنت متأكد من مسح جميع السجلات؟ هذه العملية لا يمكن إرجاعها.')) {
      onClearHistory();
      loadHistory(); // Refresh after clearing
    }
  };

  const filteredHistory = history.filter(chat =>
    chat.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
    chat.preview.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const handleSearchChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setSearchTerm(e.target.value);
    setIsFiltering(e.target.value.length > 0);
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 bg-black/50 flex">
      <div className="ml-auto h-full w-full max-w-md bg-white flex flex-col shadow-lg">
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b">
          <h2 className="text-lg font-bold flex items-center">
            <History className="h-5 w-5 ml-2" />
            سجل المحادثات
          </h2>
          <Button variant="ghost" size="icon" onClick={onClose}>
            <X className="h-5 w-5" />
          </Button>
        </div>

        {/* Search and Filters */}
        <div className="p-4 border-b">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
            <input
              type="text"
              placeholder="ابحث في المحادثات..."
              value={searchTerm}
              onChange={handleSearchChange}
              className="w-full pl-10 pr-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          
          <div className="mt-3 flex justify-end">
            <Button 
              variant="ghost" 
              size="sm" 
              onClick={() => setShowFilters(!showFilters)}
              className="flex items-center gap-2"
            >
              {showFilters ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
              عرض الفلتر
            </Button>
          </div>

          {showFilters && (
            <div className="mt-2 space-y-2">
              <label className="flex items-center gap-2 text-sm">
                <input type="checkbox" className="rounded" />
                فقط المحادثات الأخيرة (7 أيام)
              </label>
              <label className="flex items-center gap-2 text-sm">
                <input type="checkbox" className="rounded" />
                فقط المحادثات غير المنتهية
              </label>
            </div>
          )}
        </div>

        {/* Content Area */}
        <div className="flex-1 overflow-hidden">
          {filteredHistory.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full p-8 text-center">
              <MessageSquare className="h-12 w-12 text-gray-300 mb-4" />
              <h3 className="text-lg font-medium mb-2">
                {isFiltering ? 'لا توجد نتائج للبحث' : 'لا توجد محادثات سابقة'}
              </h3>
              <p className="text-gray-500 text-sm">
                {isFiltering ? 'حاول استخدام كلمات مختلفة' : 'محادثاتك مع الذكاء الاصطناعي ستظهر هنا'}
              </p>
            </div>
          ) : (
            <ScrollArea className="h-full">
              <div className="p-4 space-y-2">
                {filteredHistory.map((chat) => (
                  <div 
                    key={chat.id}
                    className="border rounded-lg p-3 hover:bg-gray-50 cursor-pointer transition-all duration-200 ease-in-out transform hover:scale-[1.01]"
                    onClick={() => handleLoadChat(chat)}
                  >
                    <div className="flex justify-between items-start">
                      <div className="flex-1 min-w-0">
                        <h3 className="font-medium text-sm truncate">{chat.title}</h3>
                        <p className="text-xs text-gray-500 mt-1 truncate">{chat.preview}</p>
                        <div className="flex items-center text-xs text-gray-400 mt-2">
                          <Calendar className="h-3 w-3 ml-1" />
                          {new Date(chat.timestamp).toLocaleDateString('ar-IQ')}
                          <Clock className="h-3 w-3 ml-2 mr-1" />
                          {new Date(chat.timestamp).toLocaleTimeString('ar-IQ', { 
                            hour: '2-digit', 
                            minute: '2-digit' 
                          })}
                        </div>
                      </div>
                      <Button
                        variant="ghost"
                        size="icon"
                        className="h-8 w-8"
                        onClick={(e) => handleDelete(chat.id, e)}
                        disabled={deletingId === chat.id}
                      >
                        {deletingId === chat.id ? (
                          <div className="h-4 w-4 border-2 border-gray-300 border-t-blue-500 rounded-full animate-spin" />
                        ) : (
                          <Trash2 className="h-4 w-4 text-gray-500" />
                        )}
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            </ScrollArea>
          )}
        </div>

        {/* Clear All Button */}
        {history.length > 0 && (
          <div className="p-4 border-t bg-gray-50">
            <Button 
              variant="outline" 
              className="w-full text-red-600 hover:text-red-700 hover:bg-red-50 border-red-300"
              onClick={handleClearAll}
            >
              <Trash2 className="h-4 w-4 ml-2" />
              مسح السجل بالكامل
            </Button>
          </div>
        )}
      </div>
    </div>
  );
};

export default ChatHistoryPanel;