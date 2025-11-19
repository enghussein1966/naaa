import React, { useState, useRef, useEffect } from 'react';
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
  Phone,
  Video as VideoIcon,
  CheckCircle,
  AlertCircle
} from 'lucide-react';
import { format } from 'date-fns';
import { ar } from 'date-fns/locale';
import ConsultationFeedback from '@/components/Consultation/ConsultationFeedback';

interface Message {
  id: string;
  content: string;
  sender: 'user' | 'doctor';
  timestamp: Date;
  files?: File[];
}

interface UploadedFile {
  id: string;
  file: File;
}

interface Doctor {
  id: number;
  name: string;
  specialty: string;
  image: string;
  available: boolean;
}

interface ConsultationChatProps {
  doctor: Doctor;
  onEndConsultation: () => void;
}

const ConsultationChat: React.FC<ConsultationChatProps> = ({ doctor, onEndConsultation }) => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      content: `مرحباً بك! أنا ${doctor.name}، أخصائي ${doctor.specialty}. كيف يمكنني مساعدتك اليوم؟`,
      sender: 'doctor',
      timestamp: new Date(),
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [uploadedFiles, setUploadedFiles] = useState<UploadedFile[]>([]);
  const [showFeedback, setShowFeedback] = useState(false);
  const [consultationStatus, setConsultationStatus] = useState<'active' | 'ending' | 'ended'>('active');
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

  const handleSend = () => {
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

      // Simulate doctor response after a delay
      setTimeout(() => {
        const responses = [
          'شكراً لرسالتك. أقوم الآن بمراجعة المعلومات المقدمة وسأقوم بالرد عليك في أقرب وقت ممكن.',
          'لقد فهمت استفسارك. دعني أراجع حالتك وسأقدم لك الإجابة المناسبة.',
          'سؤال جيد! سأوضح لك التفاصيل المتعلقة بهذا الموضوع.',
          'بناءً على ما ذكرته، أود أن أسألك المزيد من التفاصيل حول الأعراض التي تعاني منها.'
        ];
        
        const randomResponse = responses[Math.floor(Math.random() * responses.length)];
        
        const doctorResponse: Message = {
          id: Math.random().toString(36).substr(2, 9),
          content: randomResponse,
          sender: 'doctor',
          timestamp: new Date()
        };
        setMessages(prev => [...prev, doctorResponse]);
      }, 1000);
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
    if (fileType.includes('video')) return <VideoIcon className="h-4 w-4" />;
    if (fileType.includes('audio')) return <Mic className="h-4 w-4" />;
    return <FileText className="h-4 w-4" />;
  };

  const formatTime = (date: Date) => {
    return format(date, 'hh:mm a', { locale: ar });
  };

  const handleEndConsultationClick = () => {
    setConsultationStatus('ending');
    setShowFeedback(true);
  };

  const handleFeedbackSubmit = (feedback: any) => {
    console.log('Feedback submitted:', feedback);
    // In a real application, this would send the feedback to the backend
    setConsultationStatus('ended');
    onEndConsultation();
  };

  const handleSkipFeedback = () => {
    setConsultationStatus('ended');
    onEndConsultation();
  };

  if (showFeedback) {
    return (
      <div className="flex flex-col h-full p-4">
        <div className="text-center mb-6">
          <CheckCircle className="h-16 w-16 text-green-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold mb-2">انتهت الاستشارة</h2>
          <p className="text-gray-600">
            شكراً لك على الوقت. نأمل أن تكون الاستشارة قد نالت إعجابك.
          </p>
        </div>
        
        <ConsultationFeedback 
          doctor={doctor}
          onSubmit={handleFeedbackSubmit}
          onSkip={handleSkipFeedback}
        />
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      {/* Chat Header */}
      <div className="border-b p-4 flex items-center justify-between">
        <div className="flex items-center space-x-3 space-x-reverse">
          <Avatar className="h-10 w-10">
            <AvatarFallback>
              <User className="h-5 w-5" />
            </AvatarFallback>
          </Avatar>
          <div>
            <h3 className="font-medium">{doctor.name}</h3>
            <p className="text-sm text-gray-600">{doctor.specialty}</p>
          </div>
        </div>
        <div className="flex space-x-2 space-x-reverse">
          <Button variant="outline" size="sm">
            <Phone className="h-4 w-4 ml-2" />
            مكالمة صوتية
          </Button>
          <Button variant="outline" size="sm">
            <VideoIcon className="h-4 w-4 ml-2" />
            مكالمة فيديو
          </Button>
          <Button 
            variant="outline" 
            size="sm" 
            onClick={handleEndConsultationClick}
            disabled={consultationStatus !== 'active'}
          >
            {consultationStatus === 'ending' ? (
              <>
                <AlertCircle className="h-4 w-4 ml-2" />
                جاري الإنهاء...
              </>
            ) : (
              'إنهاء الاستشارة'
            )}
          </Button>
        </div>
      </div>

      {/* Chat Messages Area */}
      <ScrollArea className="flex-1 p-4">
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
          <div ref={messagesEndRef} />
        </div>
      </ScrollArea>

      {/* File Preview Area */}
      {uploadedFiles.length > 0 && (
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
    </div>
  );
};

export default ConsultationChat;