import React, { useState, useEffect, useRef } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { 
  Send, 
  Paperclip, 
  FileText, 
  Image, 
  Video, 
  Mic,
  Bot,
  User,
  X,
  Download,
  History,
  Trash2,
  MicOff,
  MessageSquare,
  Lightbulb,
  FileSearch,
  Share2,
  Monitor,
  Phone,
  Video as VideoIcon
} from 'lucide-react';

interface Message {
  id: string;
  content: string;
  sender: 'doctor' | 'patient' | 'ai';
  timestamp: Date;
  files?: File[];
}

interface ChatSession {
  id: string;
  doctorName: string;
  patientName: string;
  subject: string;
  lastMessage: string;
  lastMessageTime: Date;
  unreadCount: number;
}

const DoctorPatientChat = () => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      content: 'مرحباً بك في جلسة الاستشارة الطبية. كيف يمكنني مساعدتك اليوم؟',
      sender: 'doctor',
      timestamp: new Date(),
    },
    {
      id: '2',
      content: 'أعاني من آلام في الصدر منذ يومين، خاصة عند ممارسة الرياضة.',
      sender: 'patient',
      timestamp: new Date(Date.now() - 3600000), // 1 hour ago
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [activeSession, setActiveSession] = useState<ChatSession | null>(null);
  const [sessions, setSessions] = useState<ChatSession[]>([
    {
      id: '1',
      doctorName: 'د. أحمد محمد',
      patientName: 'محمد علي',
      subject: 'آلام في الصدر',
      lastMessage: 'أعاني من آلام في الصدر منذ يومين...',
      lastMessageTime: new Date(Date.now() - 3600000),
      unreadCount: 0
    },
    {
      id: '2',
      doctorName: 'د. فاطمة حسن',
      patientName: 'سارة عبدالله',
      subject: 'متابعة دورية',
      lastMessage: 'نتائج التحاليل جاهزة',
      lastMessageTime: new Date(Date.now() - 86400000), // 1 day ago
      unreadCount: 2
    },
    {
      id: '3',
      doctorName: 'د. خالد إبراهيم',
      patientName: 'علي أحمد',
      subject: 'فحص ضغط الدم',
      lastMessage: 'الضغط في المعدل الطبيعي',
      lastMessageTime: new Date(Date.now() - 172800000), // 2 days ago
      unreadCount: 0
    }
  ]);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = () => {
    if (inputValue.trim()) {
      // Add user message
      const newUserMessage: Message = {
        id: Math.random().toString(36).substr(2, 9),
        content: inputValue,
        sender: 'doctor', // In a real app, this would depend on who is sending
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, newUserMessage]);
      setInputValue('');

      // Simulate AI response after a delay
      setTimeout(() => {
        const aiResponse: Message = {
          id: Math.random().toString(36).substr(2, 9),
          content: 'شكراً لرسالتك. سأقوم بتحليل الأعراض المذكورة وسأقدم توصياتي في أقرب وقت ممكن.',
          sender: 'ai',
          timestamp: new Date()
        };
        setMessages(prev => [...prev, aiResponse]);
      }, 1000);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString('ar-IQ', { hour: '2-digit', minute: '2-digit' });
  };

  const handleSessionSelect = (session: ChatSession) => {
    setActiveSession(session);
    // In a real app, this would load the messages for this session
  };

  return (
    <div className="flex h-[calc(100vh-200px)] bg-white rounded-lg shadow-lg overflow-hidden">
      {/* Sessions Sidebar */}
      <div className="w-80 border-l border-gray-200 flex flex-col">
        <div className="p-4 border-b border-gray-200">
          <h2 className="text-lg font-semibold">الجلسات النشطة</h2>
        </div>
        <ScrollArea className="flex-1">
          <div className="p-2">
            {sessions.map((session) => (
              <div 
                key={session.id}
                className={`p-3 rounded-lg cursor-pointer mb-2 ${
                  activeSession?.id === session.id 
                    ? 'bg-blue-50 border border-blue-200' 
                    : 'hover:bg-gray-50'
                }`}
                onClick={() => handleSessionSelect(session)}
              >
                <div className="flex justify-between items-start">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between">
                      <h3 className="font-medium text-gray-900 truncate">
                        {session.doctorName}
                      </h3>
                      {session.unreadCount > 0 && (
                        <span className="inline-flex items-center justify-center h-5 w-5 rounded-full bg-red-500 text-white text-xs">
                          {session.unreadCount}
                        </span>
                      )}
                    </div>
                    <p className="text-sm text-gray-500 truncate">
                      مع {session.patientName}
                    </p>
                    <p className="text-sm text-gray-700 truncate mt-1">
                      {session.subject}
                    </p>
                    <div className="flex items-center justify-between mt-1">
                      <p className="text-xs text-gray-500 truncate">
                        {session.lastMessage}
                      </p>
                      <span className="text-xs text-gray-400 whitespace-nowrap mr-1">
                        {formatTime(session.lastMessageTime)}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </ScrollArea>
      </div>

      {/* Chat Area */}
      <div className="flex-1 flex flex-col">
        {activeSession ? (
          <>
            {/* Chat Header */}
            <div className="p-4 border-b border-gray-200 flex items-center justify-between">
              <div className="flex items-center">
                <Avatar className="h-10 w-10">
                  <AvatarFallback>
                    <User className="h-5 w-5" />
                  </AvatarFallback>
                </Avatar>
                <div className="ml-3">
                  <h3 className="font-medium text-gray-900">
                    {activeSession.doctorName}
                  </h3>
                  <p className="text-sm text-gray-500">
                    مع {activeSession.patientName}
                  </p>
                </div>
              </div>
              <div className="flex space-x-2 space-x-reverse">
                <Button variant="outline" size="sm">
                  <Phone className="h-4 w-4" />
                </Button>
                <Button variant="outline" size="sm">
                  <VideoIcon className="h-4 w-4" />
                </Button>
              </div>
            </div>

            {/* Messages Area */}
            <ScrollArea className="flex-1 p-4">
              <div className="space-y-4">
                {messages.map((message) => (
                  <div 
                    key={message.id} 
                    className={`flex ${
                      message.sender === 'doctor' 
                        ? 'justify-end' 
                        : message.sender === 'patient' 
                          ? 'justify-start' 
                          : 'justify-center'
                    }`}
                  >
                    <div 
                      className={`flex max-w-[80%] ${
                        message.sender === 'doctor' 
                          ? 'flex-row-reverse' 
                          : message.sender === 'patient' 
                            ? '' 
                            : 'flex-row-reverse'
                      }`}
                    >
                      <Avatar className={`mt-1 ${
                        message.sender === 'doctor' 
                          ? 'mr-2' 
                          : message.sender === 'patient' 
                            ? 'ml-2' 
                            : 'mr-2'
                      }`}>
                        <AvatarFallback>
                          {message.sender === 'doctor' ? (
                            <User className="h-4 w-4" />
                          ) : message.sender === 'patient' ? (
                            <User className="h-4 w-4" />
                          ) : (
                            <Bot className="h-4 w-4" />
                          )}
                        </AvatarFallback>
                      </Avatar>
                      <div>
                        <div 
                          className={`rounded-lg p-3 ${
                            message.sender === 'doctor' 
                              ? 'bg-blue-500 text-white rounded-br-none' 
                              : message.sender === 'patient' 
                                ? 'bg-gray-100 text-gray-800 rounded-bl-none' 
                                : 'bg-green-100 text-green-800 rounded-br-none'
                          }`}
                        >
                          <p className="whitespace-pre-wrap">{message.content}</p>
                        </div>
                        <p className="text-xs text-gray-500 mt-1 mr-1">
                          {formatTime(message.timestamp)}
                        </p>
                      </div>
                    </div>
                  </div>
                ))}
                <div ref={messagesEndRef} />
              </div>
            </ScrollArea>

            {/* Input Area */}
            <div className="border-t p-4">
              <div className="flex items-end gap-2">
                <div className="flex-1">
                  <Input
                    placeholder="اكتب رسالتك هنا..."
                    value={inputValue}
                    onChange={(e) => setInputValue(e.target.value)}
                    onKeyDown={handleKeyPress}
                    className="min-h-[44px]"
                  />
                </div>
                
                <Button 
                  variant="outline" 
                  size="icon"
                >
                  <Paperclip className="h-4 w-4" />
                </Button>
                
                <Button 
                  onClick={handleSend}
                  disabled={!inputValue.trim()}
                  size="icon"
                >
                  <Send className="h-4 w-4" />
                </Button>
              </div>
              
              <div className="mt-2 text-xs text-muted-foreground">
                <p>يمكنك إرسال رسائل نصية لمواكبة حالة المريض</p>
              </div>
            </div>
          </>
        ) : (
          <div className="flex-1 flex items-center justify-center">
            <div className="text-center">
              <MessageSquare className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-1">
                لا توجد جلسة محددة
              </h3>
              <p className="text-gray-500">
                اختر جلسة من القائمة الجانبية للبدء في الدردشة
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default DoctorPatientChat;