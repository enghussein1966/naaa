import React, { useState, useEffect } from 'react';
import { useParams, useSearchParams } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { 
  Bot,
  User,
  Calendar,
  Shield,
  AlertTriangle,
  CheckCircle,
  Loader2
} from 'lucide-react';
import { loadSharedChat, formatDateTime, isChatExpired } from '@/utils/chatSharing';

const SharedChat = () => {
  const { chatId } = useParams();
  const [searchParams] = useSearchParams();
  const token = searchParams.get('token');
  
  const [sharedChat, setSharedChat] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (chatId && token) {
      try {
        const chat = loadSharedChat(chatId, token);
        
        if (!chat) {
          setError('الرابط غير صالح أو انتهت صلاحيته');
        } else if (isChatExpired(chat.expiresAt)) {
          setError('انتهت صلاحيّة الرابط');
        } else {
          setSharedChat(chat);
        }
      } catch (err) {
        setError('حدث خطأ أثناء تحميل المحادثة');
        console.error('Error loading shared chat:', err);
      } finally {
        setLoading(false);
      }
    } else {
      setError('رابط غير صالح');
      setLoading(false);
    }
  }, [chatId, token]);

  if (loading) {
    return (
      <div className="container mx-auto p-4 md:p-8">
        <div className="max-w-4xl mx-auto">
          <Card>
            <CardContent className="flex items-center justify-center h-64">
              <div className="text-center">
                <Loader2 className="h-8 w-8 animate-spin mx-auto text-blue-500 mb-4" />
                <p className="text-gray-600">جارٍ تحميل المحادثة...</p>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="container mx-auto p-4 md:p-8">
        <div className="max-w-4xl mx-auto">
          <Card>
            <CardContent className="flex items-center justify-center h-64">
              <div className="text-center">
                <AlertTriangle className="h-12 w-12 text-red-500 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-red-600 mb-2">خطأ في تحميل المحادثة</h3>
                <p className="text-gray-600 mb-4">{error}</p>
                <Button onClick={() => window.history.back()}>
                  العودة للصفحة السابقة
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    );
  }

  if (!sharedChat) {
    return (
      <div className="container mx-auto p-4 md:p-8">
        <div className="max-w-4xl mx-auto">
          <Card>
            <CardContent className="flex items-center justify-center h-64">
              <div className="text-center">
                <AlertTriangle className="h-12 w-12 text-red-500 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-red-600 mb-2">المحادثة غير متوفرة</h3>
                <p className="text-gray-600">الرابط قد يكون غير صالح أو انتهت صلاحيته</p>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto p-4 md:p-8">
      <div className="max-w-4xl mx-auto">
        <Card className="shadow-lg">
          <CardHeader className="bg-gradient-to-r from-blue-50 to-purple-50">
            <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
              <div>
                <CardTitle className="flex items-center text-blue-800">
                  <Shield className="h-6 w-6 ml-2 text-blue-600" />
                  محادثة طبية مشتركة
                </CardTitle>
                <p className="text-sm text-gray-600 mt-1">
                  مشاركة من المريض: {sharedChat.patientName}
                </p>
              </div>
              
              <div className="flex items-center text-sm text-gray-500">
                <Calendar className="h-4 w-4 ml-1" />
                <span>{formatDateTime(sharedChat.createdAt)}</span>
              </div>
            </div>
            
            <div className="flex items-center justify-between mt-4 pt-4 border-t">
              <div className="text-sm">
                <span className="font-medium">عنوان المحادثة:</span> {sharedChat.title}
              </div>
              <div className="flex items-center text-xs bg-green-100 text-green-800 px-2 py-1 rounded-full">
                <CheckCircle className="h-3 w-3 ml-1" />
                مشفرة وآمنة
              </div>
            </div>
          </CardHeader>
          
          <CardContent className="p-0">
            <ScrollArea className="h-[600px] p-4">
              <div className="space-y-4">
                {sharedChat.messages.map((message: any) => (
                  <div 
                    key={message.id} 
                    className={`flex ${message.sender === 'user' ? 'justify-end' : 'justify-start'}`}
                  >
                    <div className={`flex max-w-[80%] ${message.sender === 'user' ? 'flex-row-reverse' : ''}`}>
                      <Avatar className={`mt-1 ${message.sender === 'user' ? 'mr-2' : 'ml-2'}`}>
                        <AvatarFallback>
                          {message.sender === 'user' ? 
                            <User className="h-4 w-4" /> : 
                            <Bot className="h-4 w-4" />
                          }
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
                                {message.files.map((file: any, index: number) => (
                                  <div 
                                    key={index} 
                                    className="flex items-center bg-black/10 rounded px-2 py-1 text-xs"
                                  >
                                    <span className="mx-1">{file.name}</span>
                                  </div>
                                ))}
                              </div>
                            </div>
                          )}
                        </div>
                        <p className="text-xs text-gray-500 mt-1 mr-1">
                          {new Date(message.timestamp).toLocaleTimeString('ar-IQ', { 
                            hour: '2-digit', 
                            minute: '2-digit' 
                          })}
                        </p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </ScrollArea>
          </CardContent>
        </Card>
        
        <div className="mt-6 p-4 bg-blue-50 rounded-lg border border-blue-200">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
            <div>
              <h3 className="font-medium text-blue-900">معلومات المريض</h3>
              <p className="text-sm text-blue-700">
                الاسم: {sharedChat.patientName} | المعرف: {sharedChat.patientId}
              </p>
            </div>
            <Button 
              onClick={() => window.print()}
              className="bg-blue-600 hover:bg-blue-700"
            >
              طباعة المحادثة
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SharedChat;