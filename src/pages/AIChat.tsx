import React, { useState, useRef, useEffect } from 'react';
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
  AlertCircle
} from 'lucide-react';
import ChatHistoryPanel from '@/components/AI/ChatHistoryPanel';
import VoiceRecorder from '@/components/AI/VoiceRecorder';
import ChatTemplates from '@/components/AI/ChatTemplates';
import FileAnalysisPanel from '@/components/AI/FileAnalysisPanel';
import ShareChatDialog from '@/components/AI/ShareChatDialog';
import DeviceIntegrationPanel from '@/components/AI/DeviceIntegrationPanel';
import { 
  saveChatSession, 
  getChatHistory, 
  clearChatHistory, 
  generateChatTitle 
} from '@/utils/chatHistory';
import { ChatTemplate } from '@/data/aiChatTemplates';
import { FileAnalysisResult } from '@/utils/fileAnalysis';
import { MedicalDevice } from '@/data/medicalDevices';
import { DeviceData, processDeviceData, generateAIPromptFromDeviceData, simulateDeviceData } from '@/utils/deviceIntegration';

// ======================
// أنواع TypeScript
// ======================
interface Message {
  id: string;
  content: string;
  sender: 'user' | 'ai';
  timestamp: Date;
  files?: File[];
  metadata?: {
    fromDevice?: string;
    analysisId?: string;
  };
}

interface UploadedFile {
  id: string;
  file: File;
}

// ======================
// وظائف مساعدة
// ======================
const MAX_FILE_SIZE = 25 * 1024 * 1024; // 25MB
const ALLOWED_TYPES = [
  'image/jpeg',
  'image/png',
  'application/pdf',
  'text/plain',
  'audio/mpeg',
  'audio/wav',
  'video/mp4',
  'application/json',
];

const getFileIcon = (fileType: string) => {
  if (fileType.includes('image')) return <Image className="h-4 w-4" />;
  if (fileType.includes('video')) return <Video className="h-4 w-4" />;
  if (fileType.includes('audio')) return <Mic className="h-4 w-4" />;
  return <FileText className="h-4 w-4" />;
};

const formatTime = (date: Date) => {
  return date.toLocaleTimeString('ar-IQ', { hour: '2-digit', minute: '2-digit' });
};

// محاكاة طلب AI (استبدلها بـ fetch لـ /api/ai/chat لاحقًا)
const simulateAIResponse = async (userMessage: string): Promise<string> => {
  await new Promise(resolve => setTimeout(resolve, 1500));
  
  const responses = [
    `شكرًا لرسالتك: "${userMessage}". كمساعد طبي، أنصحك باستشارة طبيب مختص لأي حالة طارئة. هل تريد معلومات عامة عن هذا الموضوع؟`,
    `أقوم بتحليل طلبك. تذكّر أنني لست بديلًا عن التشخيص الطبي. هل ترغب في نصائح وقائية؟`,
    `هل هذا متعلق بحالة صحية مستمرة؟ أستطيع مساعدتك في تنظيم معلوماتك لعرضها على طبيبك.`,
    `بما أنك ذكرت "${userMessage}"، فأنصحك بمراجعة أحدث الإرشادات الطبية. هل تريد رابطًا موثوقًا؟`,
  ];
  
  return responses[Math.floor(Math.random() * responses.length)];
};

// ======================
// المكون الرئيسي
// ======================
const AIChat = () => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      content: 'مرحباً بك في خدمة الذكاء الاصطناعي الطبي! كيف يمكنني مساعدتك اليوم؟ ⚕️',
      sender: 'ai',
      timestamp: new Date(),
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [uploadedFiles, setUploadedFiles] = useState<UploadedFile[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isHistoryOpen, setIsHistoryOpen] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [isTemplatesOpen, setIsTemplatesOpen] = useState(false);
  const [isFileAnalysisOpen, setIsFileAnalysisOpen] = useState(false);
  const [isShareDialogOpen, setIsShareDialogOpen] = useState(false);
  const [isDeviceIntegrationOpen, setIsDeviceIntegrationOpen] = useState(false);
  const [connectedDevices, setConnectedDevices] = useState<MedicalDevice[]>([]);
  const [errors, setErrors] = useState<string[]>([]);

  const fileInputRef = useRef<HTMLInputElement>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // طلب إذن الإشعارات عند التحميل
  useEffect(() => {
    if (typeof Notification !== 'undefined' && Notification.permission === 'default') {
      Notification.requestPermission();
    }
  }, []);

  // التمرير للأسفل عند تحديث الرسائل
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  // نطق الردود الصوتية
  useEffect(() => {
    if (messages.length > 0 && messages[messages.length - 1].sender === 'ai') {
      const lastMsg = messages[messages.length - 1].content;
      if ('speechSynthesis' in window && lastMsg.length < 300) {
        const utterance = new SpeechSynthesisUtterance(lastMsg);
        utterance.lang = 'ar-SA';
        utterance.rate = 0.9;
        utterance.pitch = 1.1;
        speechSynthesis.speak(utterance);
      }
    }
  }, [messages]);

  // رفع الملفات مع التحقق
  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files) return;

    const newFiles: UploadedFile[] = [];
    const newErrors: string[] = [];

    for (let i = 0; i < files.length; i++) {
      const file = files[i];

      if (file.size > MAX_FILE_SIZE) {
        newErrors.push(`الملف "${file.name}" يتجاوز الحد المسموح (25 ميغابايت).`);
        continue;
      }

      if (!ALLOWED_TYPES.some(type => 
        file.type === type || 
        (type.endsWith('/*') && file.type.startsWith(type.replace('/*', '')))
      )) {
        newErrors.push(`الملف "${file.name}" غير مدعوم.`);
        continue;
      }

      newFiles.push({
        id: Math.random().toString(36).substr(2, 9),
        file,
      });
    }

    if (newErrors.length > 0) {
      setErrors(prev => [...prev, ...newErrors]);
      setTimeout(() => setErrors([]), 5000);
    }

    if (newFiles.length > 0) {
      setUploadedFiles(prev => [...prev, ...newFiles]);
    }

    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  const removeFile = (id: string) => {
    setUploadedFiles(prev => prev.filter(file => file.id !== id));
  };

  // إرسال الرسالة إلى الذكاء الاصطناعي
  const handleSend = async () => {
    if (!inputValue.trim() && uploadedFiles.length === 0) return;

    const newUserMessage: Message = {
      id: Math.random().toString(36).substr(2, 9),
      content: inputValue,
      sender: 'user',
      timestamp: new Date(),
      files: uploadedFiles.map(f => f.file),
    };

    setMessages(prev => [...prev, newUserMessage]);
    setInputValue('');
    setIsLoading(true);
    setUploadedFiles([]);

    try {
      // استبدل simulateAIResponse بـ fetch('/api/ai/chat', ...) في الإنتاج
      const aiReply = await simulateAIResponse(inputValue);

      const aiResponse: Message = {
        id: Math.random().toString(36).substr(2, 9),
        content: aiReply,
        sender: 'ai',
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, aiResponse]);

      // إشعار عند وصول الرد
      if (typeof Notification !== 'undefined' && Notification.permission === 'granted') {
        new Notification('رد من الذكاء الاصطناعي الطبي', {
          body: aiReply.substring(0, 50) + '...',
          icon: '/favicon.ico',
        });
      }
    } catch (err) {
      const errorMsg: Message = {
        id: Math.random().toString(36).substr(2, 9),
        content: 'عذرًا، حدث خطأ في الاتصال بالذكاء الاصطناعي. يُرجى المحاولة لاحقًا.',
        sender: 'ai',
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // وظائف لوحة التحكم
  const handleSaveChat = () => {
    if (messages.length <= 1) {
      alert('لا توجد محادثة لحفظها');
      return;
    }
    const title = generateChatTitle(messages);
    const id = saveChatSession(title, messages);
    alert(id ? 'تم حفظ المحادثة بنجاح!' : 'فشل الحفظ. حاول مرة أخرى.');
  };

  const handleLoadChat = (chat: any) => {
    setMessages(chat.messages);
    setIsHistoryOpen(false);
  };

  const handleClearHistory = () => {
    if (window.confirm('هل أنت متأكد من مسح سجل المحادثات بالكامل؟')) {
      clearChatHistory();
      setIsHistoryOpen(false);
    }
  };

  const handleNewChat = () => {
    if (messages.length > 1) {
      if (!window.confirm('سيتم حفظ المحادثة الحالية تلقائيًا. هل تريد المتابعة؟')) return;
      saveChatSession(generateChatTitle(messages), messages);
    }
    setMessages([
      {
        id: '1',
        content: 'مرحباً بك في خدمة الذكاء الاصطناعي الطبي! كيف يمكنني مساعدتك اليوم؟ ⚕️',
        sender: 'ai',
        timestamp: new Date(),
      }
    ]);
    setUploadedFiles([]);
    setConnectedDevices([]);
  };

  const handleVoiceRecordingComplete = (audioFile: File) => {
    setUploadedFiles(prev => [...prev, {
      id: Math.random().toString(36).substr(2, 9),
      file: audioFile
    }]);
    setIsRecording(false);
  };

  const handleCancelRecording = () => setIsRecording(false);

  const handleTemplateSelect = (template: ChatTemplate) => {
    setInputValue(template.prompt);
    setIsTemplatesOpen(false);
  };

  const handleFileAnalysis = () => {
    if (uploadedFiles.length === 0) {
      alert('يرجى رفع ملفات أولاً لتحليلها');
      return;
    }
    setIsFileAnalysisOpen(true);
  };

  const handleAskAIAboutAnalysis = (analysis: FileAnalysisResult) => {
    const aiQuestion = `أود أن أعرف المزيد عن تحليل الملف "${analysis.fileName}". ${analysis.analysisSummary}`;
    const newUserMessage: Message = {
      id: Math.random().toString(36).substr(2, 9),
      content: aiQuestion,
      sender: 'user',
      timestamp: new Date(),
    };
    setMessages(prev => [...prev, newUserMessage]);
    setIsFileAnalysisOpen(false);
    // هنا يمكنك استدعاء handleSend أو محاكاة رد مباشر
  };

  const handleShareChat = () => setIsShareDialogOpen(true);

  const handleDeviceConnect = (device: MedicalDevice) => {
    setConnectedDevices(prev => [...prev, device]);
    const connectMessage: Message = {
      id: Math.random().toString(36).substr(2, 9),
      content: `✅ تم ربط الجهاز "${device.name}" بنجاح. الآن يمكنني استقبال البيانات منه مباشرة.`,
      sender: 'ai',
      timestamp: new Date(),
    };
    setMessages(prev => [...prev, connectMessage]);
    setIsDeviceIntegrationOpen(false);

    // محاكاة استقبال بيانات
    setTimeout(() => {
      const deviceData = simulateDeviceData(device.id, device.name);
      const processed = processDeviceData(deviceData);
      const deviceMsg: Message = {
        id: Math.random().toString(36).substr(2, 9),
        content: processed,
        sender: 'user',
        timestamp: new Date(),
        metadata: { fromDevice: device.name }
      };
      setMessages(prev => [...prev, deviceMsg]);

      setTimeout(() => {
        const aiPrompt = generateAIPromptFromDeviceData(deviceData);
        const aiResponse: Message = {
          id: Math.random().toString(36).substr(2, 9),
          content: `لقد تلقيت البيانات من ${deviceData.deviceName}. ${aiPrompt}`,
          sender: 'ai',
          timestamp: new Date()
        };
        setMessages(prev => [...prev, aiResponse]);
      }, 1000);
    }, 2000);
  };

  const handleDisconnectAllDevices = () => setConnectedDevices([]);

  // ======================
  // الواجهة
  // ======================
  return (
    <div className="container mx-auto p-4 md:p-8">
      {/* إشعارات الأخطاء */}
      {errors.length > 0 && (
        <div className="fixed top-4 left-1/2 transform -translate-x-1/2 bg-red-100 text-red-800 px-4 py-2 rounded-md shadow-lg z-50 flex items-center">
          <AlertCircle className="h-4 w-4 ml-2" />
          <ul className="list-disc list-inside">
            {errors.map((err, i) => <li key={i}>{err}</li>)}
          </ul>
        </div>
      )}

      <Card className="max-w-4xl mx-auto shadow-lg">
        <CardHeader className="text-center">
          <div className="flex justify-between items-center flex-wrap gap-2">
            <Button variant="outline" size="sm" onClick={() => setIsHistoryOpen(true)}>
              <History className="h-4 w-4 ml-2" />
              سجل المحادثات
            </Button>
            <div className="text-center flex-1">
              <CardTitle className="text-2xl md:text-3xl font-bold">الذكاء الاصطناعي الطبي</CardTitle>
              <p className="text-muted-foreground mt-1">ارفع الملفات، ربط الأجهزة، واحصل على دعم طبي ذكي</p>
            </div>
            <Button variant="outline" size="sm" onClick={handleNewChat}>
              <MessageSquare className="h-4 w-4 ml-2" />
              محادثة جديدة
            </Button>
          </div>
        </CardHeader>

        <CardContent className="p-0">
          {/* منطقة الدردشة */}
          <ScrollArea className="h-[500px] p-4 bg-gray-50">
            <div className="space-y-4">
              {messages.map((message) => (
                <div 
                  key={message.id} 
                  className={`flex ${message.sender === 'user' ? 'justify-end' : 'justify-start'}`}
                >
                  <div className={`flex max-w-[85%] ${message.sender === 'user' ? 'flex-row-reverse' : ''}`}>
                    <Avatar className={`mt-1 ${message.sender === 'user' ? 'mr-2' : 'ml-2'}`}>
                      <AvatarFallback>
                        {message.sender === 'user' ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
                      </AvatarFallback>
                    </Avatar>
                    <div>
                      <div 
                        className={`rounded-lg p-3 ${
                          message.sender === 'user' 
                            ? 'bg-blue-600 text-white rounded-br-none' 
                            : 'bg-white text-gray-800 rounded-bl-none border border-gray-200'
                        }`}
                      >
                        <p className="whitespace-pre-wrap">{message.content}</p>
                        
                        {message.files && message.files.length > 0 && (
                          <div className="mt-2 space-y-1">
                            <p className="text-xs font-medium text-gray-600">الملفات المرفقة:</p>
                            <div className="flex flex-wrap gap-1">
                              {message.files.map((file, index) => (
                                <div 
                                  key={index} 
                                  className="flex items-center bg-gray-100 rounded px-2 py-1 text-xs"
                                >
                                  {getFileIcon(file.type)}
                                  <span className="mx-1 truncate max-w-[100px]">{file.name}</span>
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                      <p className="text-xs text-gray-500 mt-1 mr-1">
                        {formatTime(message.timestamp)}
                      </p>
                    </div>
                  </div>
                </div>
              ))}
              {isLoading && (
                <div className="flex justify-start">
                  <div className="flex max-w-[85%]">
                    <Avatar className="ml-2 mt-1">
                      <AvatarFallback><Bot className="h-4 w-4" /></AvatarFallback>
                    </Avatar>
                    <div className="bg-white text-gray-800 rounded-lg p-3 rounded-bl-none border border-gray-200">
                      <div className="flex space-x-2">
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
                      </div>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          </ScrollArea>

          {/* مسجّل الصوت */}
          {isRecording && (
            <div className="border-t p-4 bg-yellow-50">
              <VoiceRecorder 
                onRecordingComplete={handleVoiceRecordingComplete}
                onCancel={handleCancelRecording}
              />
            </div>
          )}

          {/* معاينة الملفات */}
          {uploadedFiles.length > 0 && !isRecording && (
            <div className="border-t p-4 bg-gray-50">
              <div className="flex flex-wrap gap-2">
                {uploadedFiles.map((file) => (
                  <div 
                    key={file.id} 
                    className="flex items-center bg-white rounded-lg px-3 py-2 text-sm border"
                  >
                    {getFileIcon(file.file.type)}
                    <span className="mx-2 truncate max-w-[120px]">{file.file.name}</span>
                    <Button 
                      size="sm" 
                      variant="ghost" 
                      className="p-1 h-auto"
                      onClick={() => removeFile(file.id)}
                    >
                      <X className="h-4 w-4 text-red-500" />
                    </Button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* الأجهزة المتصلة */}
          {connectedDevices.length > 0 && (
            <div className="border-t p-4 bg-blue-50">
              <div className="flex items-center justify-between flex-wrap gap-2">
                <div className="flex items-center flex-wrap gap-2">
                  <Monitor className="h-5 w-5 text-blue-600" />
                  <span className="font-medium">الأجهزة المتصلة:</span>
                  {connectedDevices.map((device, i) => (
                    <span 
                      key={i}
                      className="inline-flex items-center px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full"
                    >
                      {device.name}
                    </span>
                  ))}
                </div>
                <Button 
                  variant="outline" 
                  size="sm" 
                  onClick={handleDisconnectAllDevices}
                >
                  قطع الاتصال
                </Button>
              </div>
            </div>
          )}

          {/* منطقة الإدخال */}
          <div className="border-t p-4">
            <div className="flex items-center gap-2 mb-2 flex-wrap">
              <Button variant="outline" size="sm" onClick={handleSaveChat} disabled={messages.length <= 1}>
                <Download className="h-4 w-4 ml-2" />
                حفظ المحادثة
              </Button>
              <Button variant="outline" size="sm" onClick={() => setIsTemplatesOpen(true)}>
                <Lightbulb className="h-4 w-4 ml-2" />
                القوالب
              </Button>
              {uploadedFiles.length > 0 && (
                <Button variant="outline" size="sm" onClick={handleFileAnalysis}>
                  <FileSearch className="h-4 w-4 ml-2" />
                  تحليل الملفات
                </Button>
              )}
              <Button variant="outline" size="sm" onClick={handleShareChat} disabled={messages.length <= 1}>
                <Share2 className="h-4 w-4 ml-2" />
                مشاركة مع الطبيب
              </Button>
              <Button variant="outline" size="sm" onClick={() => setIsDeviceIntegrationOpen(true)}>
                <Monitor className="h-4 w-4 ml-2" />
                ربط الأجهزة
              </Button>
            </div>
            <div className="flex items-end gap-2">
              <div className="flex-1">
                <Input
                  placeholder="اكتب استفسارك الطبي هنا..."
                  value={inputValue}
                  onChange={(e) => setInputValue(e.target.value)}
                  onKeyDown={handleKeyPress}
                  className="min-h-[44px]"
                  disabled={isLoading}
                />
              </div>
              
              <input
                type="file"
                ref={fileInputRef}
                onChange={handleFileUpload}
                className="hidden"
                multiple
                accept={ALLOWED_TYPES.join(',')}
              />
              
              <Button 
                variant="outline" 
                size="icon"
                onClick={() => fileInputRef.current?.click()}
                disabled={isLoading}
              >
                <Paperclip className="h-4 w-4" />
              </Button>
              
              <Button 
                variant="outline" 
                size="icon"
                onClick={() => setIsRecording(!isRecording)}
                disabled={isLoading}
              >
                {isRecording ? (
                  <MicOff className="h-4 w-4 text-red-500" />
                ) : (
                  <Mic className="h-4 w-4" />
                )}
              </Button>
              
              <Button 
                onClick={handleSend}
                disabled={(!inputValue.trim() && uploadedFiles.length === 0) || isLoading}
                size="icon"
              >
                {isLoading ? (
                  <div className="w-4 h-4 border-t-2 border-white rounded-full animate-spin"></div>
                ) : (
                  <Send className="h-4 w-4" />
                )}
              </Button>
            </div>
            
            <div className="mt-2 text-xs text-muted-foreground text-center">
              يُرجى عدم مشاركة معلومات طبية حساسة. هذا النظام لا يحل محل الاستشارة الطبية.
            </div>
          </div>
        </CardContent>
      </Card>

      {/* اللوحات المنبثقة */}
      <ChatHistoryPanel 
        isOpen={isHistoryOpen}
        onClose={() => setIsHistoryOpen(false)}
        onLoadChat={handleLoadChat}
        onClearHistory={handleClearHistory}
      />
      <ChatTemplates 
        isOpen={isTemplatesOpen}
        onClose={() => setIsTemplatesOpen(false)}
        onTemplateSelect={handleTemplateSelect}
      />
      <FileAnalysisPanel
        isOpen={isFileAnalysisOpen}
        files={uploadedFiles.map(f => f.file)}
        onClose={() => setIsFileAnalysisOpen(false)}
        onAskAI={handleAskAIAboutAnalysis}
      />
      <ShareChatDialog
        isOpen={isShareDialogOpen}
        onClose={() => setIsShareDialogOpen(false)}
        messages={messages}
        chatTitle={generateChatTitle(messages)}
      />
      <DeviceIntegrationPanel
        isOpen={isDeviceIntegrationOpen}
        onClose={() => setIsDeviceIntegrationOpen(false)}
        onDeviceConnect={handleDeviceConnect}
      />
    </div>
  );
};

export default AIChat;