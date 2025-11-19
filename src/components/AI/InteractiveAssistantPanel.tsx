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
  Brain,
  Stethoscope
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

interface Message {
  id: string;
  content: string;
  sender: 'user' | 'ai';
  timestamp: Date;
  files?: File[];
}

interface UploadedFile {
  id: string;
  file: File;
}

const InteractiveAssistantPanel = () => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      content: 'مرحباً بك في المساعد الطبي الذكي! كيف يمكنني مساعدتك اليوم في تحليل الحالات الطبية؟',
      sender: 'ai',
      timestamp: new Date(),
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [uploadedFiles, setUploadedFiles] = useState<UploadedFile[]>([]);
  const [isHistoryOpen, setIsHistoryOpen] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [isTemplatesOpen, setIsTemplatesOpen] = useState(false);
  const [isFileAnalysisOpen, setIsFileAnalysisOpen] = useState(false);
  const [isShareDialogOpen, setIsShareDialogOpen] = useState(false);
  const [isDeviceIntegrationOpen, setIsDeviceIntegrationOpen] = useState(false);
  const [connectedDevices, setConnectedDevices] = useState<MedicalDevice[]>([]);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      const newFiles: UploadedFile[] = [];
      for (let i = 0; i < files.length; i++) {
        newFiles.push({
          id: Math.random().toString(36).substr(2, 9),
          file: files[i]
        });
      }
      setUploadedFiles(prev => [...prev, ...newFiles]);
    }
    // Reset input to allow uploading the same file again
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const removeFile = (id: string) => {
    setUploadedFiles(prev => prev.filter(file => file.id !== id));
  };

  const handleSend = async () => {
    if ((inputValue.trim() || uploadedFiles.length > 0)) {
      // Add user message
      const newUserMessage: Message = {
        id: Math.random().toString(36).substr(2, 9),
        content: inputValue,
        sender: 'user',
        timestamp: new Date(),
        files: uploadedFiles.map(f => f.file)
      };

      setMessages(prev => [...prev, newUserMessage]);
      setInputValue('');
      setUploadedFiles([]);
      setIsAnalyzing(true);

      // Simulate AI response after a delay
      setTimeout(() => {
        const aiResponse: Message = {
          id: Math.random().toString(36).substr(2, 9),
          content: 'شكراً لرسالتك. أقوم الآن بتحليل المعلومات المقدمة وسأقوم بالرد عليك في أقرب وقت ممكن.',
          sender: 'ai',
          timestamp: new Date()
        };
        setMessages(prev => [...prev, aiResponse]);
        setIsAnalyzing(false);
      }, 1500);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const getFileIcon = (fileType: string) => {
    if (fileType.includes('image')) return <Image className="h-4 w-4" />;
    if (fileType.includes('video')) return <Video className="h-4 w-4" />;
    if (fileType.includes('audio')) return <Mic className="h-4 w-4" />;
    return <FileText className="h-4 w-4" />;
  };

  const handleSaveChat = () => {
    if (messages.length > 1) { // Only save if there are actual messages (not just the initial greeting)
      const title = generateChatTitle(messages);
      const id = saveChatSession(title, messages);
      if (id) {
        alert('تم حفظ المحادثة بنجاح!');
      } else {
        alert('حدث خطأ أثناء حفظ المحادثة');
      }
    } else {
      alert('لا توجد محادثة لحفظها');
    }
  };

  const handleLoadChat = (chat: any) => {
    setMessages(chat.messages);
  };

  const handleClearHistory = () => {
    if (window.confirm('هل أنت متأكد من مسح سجل المحادثات بالكامل؟')) {
      clearChatHistory();
      setIsHistoryOpen(false);
    }
  };

  const handleNewChat = () => {
    setMessages([
      {
        id: '1',
        content: 'مرحباً بك في المساعد الطبي الذكي! كيف يمكنني مساعدتك اليوم في تحليل الحالات الطبية؟',
        sender: 'ai',
        timestamp: new Date(),
      }
    ]);
  };

  const handleVoiceRecordingComplete = (audioFile: File) => {
    // Add the recorded audio as a file
    const newFile: UploadedFile = {
      id: Math.random().toString(36).substr(2, 9),
      file: audioFile
    };
    setUploadedFiles(prev => [...prev, newFile]);
    setIsRecording(false);
  };

  const handleCancelRecording = () => {
    setIsRecording(false);
  };

  const handleTemplateSelect = (template: ChatTemplate) => {
    // Set the template prompt as the input value
    setInputValue(template.prompt);
    setIsTemplatesOpen(false);
  };

  const handleFileAnalysis = () => {
    if (uploadedFiles.length > 0) {
      setIsFileAnalysisOpen(true);
    } else {
      alert('يرجى رفع ملفات أولاً لتحليلها');
    }
  };

  const handleAskAIAboutAnalysis = (analysis: FileAnalysisResult) => {
    // Add a message to the chat asking about the analysis
    const aiQuestion = `أود أن أعرف المزيد عن تحليل الملف "${analysis.fileName}". ${analysis.analysisSummary}`;
    
    const newUserMessage: Message = {
      id: Math.random().toString(36).substr(2, 9),
      content: aiQuestion,
      sender: 'user',
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, newUserMessage]);
    setIsAnalyzing(true);

    // Simulate AI response
    setTimeout(() => {
      const aiResponse: Message = {
        id: Math.random().toString(36).substr(2, 9),
        content: `بالطبع! بناءً على تحليل الملف "${analysis.fileName}"، يمكنني أن أخبرك أن ${analysis.analysisSummary.toLowerCase()}. هل تود معرفة المزيد عن أي نقطة محددة من النتائج أو التوصيات؟`,
        sender: 'ai',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, aiResponse]);
      setIsAnalyzing(false);
    }, 1500);
  };

  const handleShareChat = () => {
    setIsShareDialogOpen(true);
  };

  const handleDeviceConnect = (device: MedicalDevice) => {
    // Add device to connected devices
    setConnectedDevices(prev => [...prev, device]);
    
    // Add a message to the chat indicating the device was connected
    const connectMessage: Message = {
      id: Math.random().toString(36).substr(2, 9),
      content: `✅ تم ربط الجهاز "${device.name}" بنجاح. الآن يمكنني استقبال البيانات منه مباشرة.`,
      sender: 'ai',
      timestamp: new Date(),
    };
    
    setMessages(prev => [...prev, connectMessage]);
    
    // Simulate receiving data from the device after a few seconds
    setTimeout(() => {
      const deviceData = simulateDeviceData(device.id, device.name);
      handleDeviceDataReceived(deviceData);
    }, 3000);
  };

  const handleDeviceDataReceived = (deviceData: DeviceData) => {
    // Process the device data
    const processedData = processDeviceData(deviceData);
    
    // Add message to chat about the received data
    const deviceMessage: Message = {
      id: Math.random().toString(36).substr(2, 9),
      content: processedData,
      sender: 'user',
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, deviceMessage]);
    setIsAnalyzing(true);

    // Generate AI response
    setTimeout(() => {
      const aiPrompt = generateAIPromptFromDeviceData(deviceData);
      const aiResponse: Message = {
        id: Math.random().toString(36).substr(2, 9),
        content: `لقد تلقيت البيانات من ${deviceData.deviceName}. ${aiPrompt}`,
        sender: 'ai',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, aiResponse]);
      setIsAnalyzing(false);
    }, 1500);
  };

  const handleDisconnectAllDevices = () => {
    setConnectedDevices([]);
  };

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString('ar-IQ', { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="w-full">
      <Card className="shadow-lg">
        <CardHeader className="text-center">
          <div className="flex justify-between items-center">
            <Button variant="outline" onClick={() => setIsHistoryOpen(true)}>
              <History className="h-4 w-4 ml-2" />
              سجل المحادثات
            </Button>
            <div>
              <CardTitle className="text-2xl md:text-3xl font-bold flex items-center justify-center">
                <Brain className="h-8 w-8 mr-2 text-medical-blue" />
                المساعد الطبي الذكي
              </CardTitle>
              <p className="text-muted-foreground">ارفع الملفات وتحدث مع المساعد الطبي الذكي</p>
            </div>
            <Button variant="outline" onClick={handleNewChat}>
              <MessageSquare className="h-4 w-4 ml-2" />
              محادثة جديدة
            </Button>
          </div>
        </CardHeader>

        <CardContent className="p-0">
          {/* Chat Messages Area */}
          <ScrollArea className="h-[500px] p-4">
            <div className="space-y-4">
              {messages.map((message) => (
                <div 
                  key={message.id} 
                  className={`flex ${message.sender === 'user' ? 'justify-end' : 'justify-start'}`}
                >
                  <div className={`flex max-w-[80%] ${message.sender === 'user' ? 'flex-row-reverse' : ''}`}>
                    <Avatar className={`mt-1 ${message.sender === 'user' ? 'mr-2' : 'ml-2'}`}>
                      <AvatarFallback>
                        {message.sender === 'user' ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
                      </AvatarFallback>
                    </Avatar>
                    <div>
                      <div 
                        className={`rounded-lg p-3 ${
                          message.sender === 'user' 
                            ? 'bg-blue-500 text-white rounded-br-none' 
                            : 'bg-gray-100 text-gray-800 rounded-bl-none'
                        }`}
                      >
                        <p className="whitespace-pre-wrap">{message.content}</p>
                        
                        {message.files && message.files.length > 0 && (
                          <div className="mt-2 space-y-2">
                            <p className="text-xs font-semibold opacity-80">الملفات المرفقة:</p>
                            <div className="flex flex-wrap gap-2">
                              {message.files.map((file, index) => (
                                <div 
                                  key={index} 
                                  className="flex items-center bg-black/10 rounded px-2 py-1 text-xs"
                                >
                                  {getFileIcon(file.type)}
                                  <span className="mx-1">{file.name}</span>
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
              {isAnalyzing && (
                <div className="flex justify-start">
                  <div className="flex max-w-[80%]">
                    <Avatar className="mt-1 ml-2">
                      <AvatarFallback>
                        <Bot className="h-4 w-4" />
                      </AvatarFallback>
                    </Avatar>
                    <div className="rounded-lg p-3 bg-gray-100 text-gray-800 rounded-bl-none">
                      <div className="flex items-center">
                        <div className="h-2 w-2 bg-gray-400 rounded-full animate-pulse mr-1"></div>
                        <div className="h-2 w-2 bg-gray-400 rounded-full animate-pulse mr-1 delay-75"></div>
                        <div className="h-2 w-2 bg-gray-400 rounded-full animate-pulse delay-150"></div>
                      </div>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          </ScrollArea>

          {/* Voice Recorder */}
          {isRecording && (
            <div className="border-t p-4">
              <VoiceRecorder 
                onRecordingComplete={handleVoiceRecordingComplete}
                onCancel={handleCancelRecording}
              />
            </div>
          )}

          {/* File Preview Area */}
          {uploadedFiles.length > 0 && !isRecording && (
            <div className="border-t p-4">
              <div className="flex flex-wrap gap-2">
                {uploadedFiles.map((uploadedFile) => (
                  <div 
                    key={uploadedFile.id} 
                    className="flex items-center bg-gray-100 rounded-lg px-3 py-2 text-sm"
                  >
                    {getFileIcon(uploadedFile.file.type)}
                    <span className="mx-2 truncate max-w-[120px]">{uploadedFile.file.name}</span>
                    <Button 
                      size="sm" 
                      variant="ghost" 
                      className="p-1 h-auto"
                      onClick={() => removeFile(uploadedFile.id)}
                    >
                      <X className="h-4 w-4" />
                    </Button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Connected Devices Indicator */}
          {connectedDevices.length > 0 && (
            <div className="border-t p-4 bg-blue-50">
              <div className="flex items-center justify-between">
                <div className="flex items-center">
                  <Monitor className="h-5 w-5 text-blue-600 ml-2" />
                  <span className="font-medium">الأجهزة المتصلة:</span>
                  <div className="flex flex-wrap gap-2 mr-2">
                    {connectedDevices.map((device, index) => (
                      <span 
                        key={index}
                        className="inline-flex items-center px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full"
                      >
                        {device.icon} {device.name}
                      </span>
                    ))}
                  </div>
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

          {/* Input Area */}
          <div className="border-t p-4">
            <div className="flex items-end gap-2 mb-2">
              <Button variant="outline" size="sm" onClick={handleSaveChat}>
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
              <Button variant="outline" size="sm" onClick={handleShareChat}>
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
                  placeholder="اكتب رسالتك هنا..."
                  value={inputValue}
                  onChange={(e) => setInputValue(e.target.value)}
                  onKeyDown={handleKeyPress}
                  className="min-h-[44px]"
                />
              </div>
              
              <input
                type="file"
                ref={fileInputRef}
                onChange={handleFileUpload}
                className="hidden"
                multiple
              />
              
              <Button 
                variant="outline" 
                size="icon"
                onClick={() => fileInputRef.current?.click()}
              >
                <Paperclip className="h-4 w-4" />
              </Button>
              
              <Button 
                variant="outline" 
                size="icon"
                onClick={() => setIsRecording(!isRecording)}
              >
                {isRecording ? (
                  <MicOff className="h-4 w-4 text-red-500" />
                ) : (
                  <Mic className="h-4 w-4" />
                )}
              </Button>
              
              <Button 
                onClick={handleSend}
                disabled={!inputValue.trim() && uploadedFiles.length === 0}
                size="icon"
              >
                <Send className="h-4 w-4" />
              </Button>
            </div>
            
            <div className="mt-2 text-xs text-muted-foreground">
              <p>يمكنك رفع أي نوع من الملفات: صور، فيديو، نص، صوت، ومستندات</p>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Chat History Panel */}
      <ChatHistoryPanel 
        isOpen={isHistoryOpen}
        onClose={() => setIsHistoryOpen(false)}
        onLoadChat={handleLoadChat}
        onClearHistory={handleClearHistory}
      />

      {/* Chat Templates Panel */}
      <ChatTemplates 
        isOpen={isTemplatesOpen}
        onClose={() => setIsTemplatesOpen(false)}
        onTemplateSelect={handleTemplateSelect}
      />

      {/* File Analysis Panel */}
      <FileAnalysisPanel
        isOpen={isFileAnalysisOpen}
        files={uploadedFiles.map(f => f.file)}
        onClose={() => setIsFileAnalysisOpen(false)}
        onAskAI={handleAskAIAboutAnalysis}
      />

      {/* Share Chat Dialog */}
      <ShareChatDialog
        isOpen={isShareDialogOpen}
        onClose={() => setIsShareDialogOpen(false)}
        messages={messages}
        chatTitle={generateChatTitle(messages)}
      />

      {/* Device Integration Panel */}
      <DeviceIntegrationPanel
        isOpen={isDeviceIntegrationOpen}
        onClose={() => setIsDeviceIntegrationOpen(false)}
        onDeviceConnect={handleDeviceConnect}
      />
    </div>
  );
};

export default InteractiveAssistantPanel;