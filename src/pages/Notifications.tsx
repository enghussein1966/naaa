
import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Switch } from '@/components/ui/switch';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { 
  Bell, 
  BellRing, 
  Settings, 
  Check,
  X,
  Calendar,
  FileText,
  AlertTriangle,
  Info,
  Star,
  Trash2,
  MarkAsUnread
} from 'lucide-react';

const Notifications = () => {
  const [notifications, setNotifications] = useState([
    {
      id: '1',
      title: 'نتائج تحليل الدم جاهزة',
      message: 'تم إنجاز تحليل الدم الشامل الخاص بك وهو جاهز للعرض',
      type: 'success',
      time: '5 دقائق',
      read: false,
      important: true
    },
    {
      id: '2',
      title: 'موعد التحليل غداً',
      message: 'لديك موعد تحليل وظائف الكلى غداً الساعة 9:00 صباحاً',
      type: 'reminder',
      time: '1 ساعة',
      read: false,
      important: false
    },
    {
      id: '3',
      title: 'تحديث في النظام',
      message: 'تم إضافة ميزات جديدة لتحسين تجربة استخدام المنصة',
      type: 'info',
      time: '3 ساعات',
      read: true,
      important: false
    },
    {
      id: '4',
      title: 'تذكير بالفحص الدوري',
      message: 'حان موعد الفحص الدوري السنوي - احجز موعدك الآن',
      type: 'warning',
      time: '1 يوم',
      read: false,
      important: true
    }
  ]);

  const [settings, setSettings] = useState({
    emailNotifications: true,
    smsNotifications: true,
    pushNotifications: true,
    resultNotifications: true,
    appointmentReminders: true,
    systemUpdates: false,
    marketingEmails: false
  });

  const getNotificationIcon = (type: string) => {
    switch (type) {
      case 'success': return <Check className="h-5 w-5 text-green-500" />;
      case 'warning': return <AlertTriangle className="h-5 w-5 text-yellow-500" />;
      case 'reminder': return <Calendar className="h-5 w-5 text-blue-500" />;
      case 'info': return <Info className="h-5 w-5 text-gray-500" />;
      default: return <Bell className="h-5 w-5 text-gray-500" />;
    }
  };

  const markAsRead = (id: string) => {
    setNotifications(prev => 
      prev.map(notif => 
        notif.id === id ? { ...notif, read: true } : notif
      )
    );
  };

  const markAllAsRead = () => {
    setNotifications(prev => 
      prev.map(notif => ({ ...notif, read: true }))
    );
  };

  const deleteNotification = (id: string) => {
    setNotifications(prev => prev.filter(notif => notif.id !== id));
  };

  const unreadCount = notifications.filter(n => !n.read).length;

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-4xl mx-auto">
        <div className="mb-8">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center">
              <Bell className="h-8 w-8 text-blue-600 mr-3" />
              <div>
                <h1 className="text-3xl font-bold text-gray-900">الإشعارات</h1>
                {unreadCount > 0 && (
                  <p className="text-gray-600">لديك {unreadCount} إشعارات غير مقروءة</p>
                )}
              </div>
            </div>
            <div className="flex gap-2">
              <Button variant="outline" onClick={markAllAsRead}>
                تحديد الكل كمقروء
              </Button>
            </div>
          </div>
        </div>

        <Tabs defaultValue="all" className="space-y-6">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="all">
              جميع الإشعارات ({notifications.length})
            </TabsTrigger>
            <TabsTrigger value="unread">
              غير مقروءة ({unreadCount})
            </TabsTrigger>
            <TabsTrigger value="important">
              مهمة ({notifications.filter(n => n.important).length})
            </TabsTrigger>
            <TabsTrigger value="settings">
              الإعدادات
            </TabsTrigger>
          </TabsList>

          <TabsContent value="all">
            <div className="space-y-4">
              {notifications.map((notification) => (
                <Card key={notification.id} className={`${!notification.read ? 'border-blue-200 bg-blue-50/30' : ''}`}>
                  <CardContent className="p-4">
                    <div className="flex items-start justify-between">
                      <div className="flex items-start space-x-3 space-x-reverse flex-1">
                        {getNotificationIcon(notification.type)}
                        <div className="flex-1">
                          <div className="flex items-center space-x-2 space-x-reverse mb-1">
                            <h3 className={`font-medium ${!notification.read ? 'text-gray-900' : 'text-gray-600'}`}>
                              {notification.title}
                            </h3>
                            {notification.important && (
                              <Star className="h-4 w-4 text-yellow-500 fill-current" />
                            )}
                            {!notification.read && (
                              <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                            )}
                          </div>
                          <p className="text-gray-600 text-sm mb-2">{notification.message}</p>
                          <span className="text-xs text-gray-400">منذ {notification.time}</span>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2 space-x-reverse">
                        {!notification.read && (
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => markAsRead(notification.id)}
                          >
                            <Check className="h-4 w-4" />
                          </Button>
                        )}
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => deleteNotification(notification.id)}
                        >
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          <TabsContent value="unread">
            <div className="space-y-4">
              {notifications
                .filter(n => !n.read)
                .map((notification) => (
                  <Card key={notification.id} className="border-blue-200 bg-blue-50/30">
                    <CardContent className="p-4">
                      <div className="flex items-start justify-between">
                        <div className="flex items-start space-x-3 space-x-reverse flex-1">
                          {getNotificationIcon(notification.type)}
                          <div className="flex-1">
                            <div className="flex items-center space-x-2 space-x-reverse mb-1">
                              <h3 className="font-medium text-gray-900">{notification.title}</h3>
                              {notification.important && (
                                <Star className="h-4 w-4 text-yellow-500 fill-current" />
                              )}
                              <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                            </div>
                            <p className="text-gray-600 text-sm mb-2">{notification.message}</p>
                            <span className="text-xs text-gray-400">منذ {notification.time}</span>
                          </div>
                        </div>
                        <div className="flex items-center space-x-2 space-x-reverse">
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => markAsRead(notification.id)}
                          >
                            <Check className="h-4 w-4" />
                          </Button>
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => deleteNotification(notification.id)}
                          >
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))}
            </div>
          </TabsContent>

          <TabsContent value="important">
            <div className="space-y-4">
              {notifications
                .filter(n => n.important)
                .map((notification) => (
                  <Card key={notification.id} className={`${!notification.read ? 'border-blue-200 bg-blue-50/30' : ''}`}>
                    <CardContent className="p-4">
                      <div className="flex items-start justify-between">
                        <div className="flex items-start space-x-3 space-x-reverse flex-1">
                          {getNotificationIcon(notification.type)}
                          <div className="flex-1">
                            <div className="flex items-center space-x-2 space-x-reverse mb-1">
                              <h3 className={`font-medium ${!notification.read ? 'text-gray-900' : 'text-gray-600'}`}>
                                {notification.title}
                              </h3>
                              <Star className="h-4 w-4 text-yellow-500 fill-current" />
                              {!notification.read && (
                                <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                              )}
                            </div>
                            <p className="text-gray-600 text-sm mb-2">{notification.message}</p>
                            <span className="text-xs text-gray-400">منذ {notification.time}</span>
                          </div>
                        </div>
                        <div className="flex items-center space-x-2 space-x-reverse">
                          {!notification.read && (
                            <Button
                              variant="outline"
                              size="sm"
                              onClick={() => markAsRead(notification.id)}
                            >
                              <Check className="h-4 w-4" />
                            </Button>
                          )}
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => deleteNotification(notification.id)}
                          >
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))}
            </div>
          </TabsContent>

          <TabsContent value="settings">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Settings className="h-5 w-5 mr-2" />
                  إعدادات الإشعارات
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-6">
                  <div className="space-y-4">
                    <h3 className="font-medium">طرق الإشعار</h3>
                    <div className="space-y-3">
                      <div className="flex items-center justify-between">
                        <div>
                          <label className="font-medium">إشعارات البريد الإلكتروني</label>
                          <p className="text-sm text-gray-600">استقبال الإشعارات عبر البريد الإلكتروني</p>
                        </div>
                        <Switch
                          checked={settings.emailNotifications}
                          onCheckedChange={(checked) => 
                            setSettings(prev => ({ ...prev, emailNotifications: checked }))
                          }
                        />
                      </div>

                      <div className="flex items-center justify-between">
                        <div>
                          <label className="font-medium">إشعارات الرسائل النصية</label>
                          <p className="text-sm text-gray-600">استقبال الإشعارات عبر الرسائل النصية</p>
                        </div>
                        <Switch
                          checked={settings.smsNotifications}
                          onCheckedChange={(checked) => 
                            setSettings(prev => ({ ...prev, smsNotifications: checked }))
                          }
                        />
                      </div>

                      <div className="flex items-center justify-between">
                        <div>
                          <label className="font-medium">الإشعارات الفورية</label>
                          <p className="text-sm text-gray-600">استقبال الإشعارات الفورية في المتصفح</p>
                        </div>
                        <Switch
                          checked={settings.pushNotifications}
                          onCheckedChange={(checked) => 
                            setSettings(prev => ({ ...prev, pushNotifications: checked }))
                          }
                        />
                      </div>
                    </div>
                  </div>

                  <div className="space-y-4">
                    <h3 className="font-medium">أنواع الإشعارات</h3>
                    <div className="space-y-3">
                      <div className="flex items-center justify-between">
                        <div>
                          <label className="font-medium">نتائج التحاليل</label>
                          <p className="text-sm text-gray-600">إشعار عند اكتمال التحاليل</p>
                        </div>
                        <Switch
                          checked={settings.resultNotifications}
                          onCheckedChange={(checked) => 
                            setSettings(prev => ({ ...prev, resultNotifications: checked }))
                          }
                        />
                      </div>

                      <div className="flex items-center justify-between">
                        <div>
                          <label className="font-medium">تذكيرات المواعيد</label>
                          <p className="text-sm text-gray-600">تذكيرات بمواعيد التحاليل</p>
                        </div>
                        <Switch
                          checked={settings.appointmentReminders}
                          onCheckedChange={(checked) => 
                            setSettings(prev => ({ ...prev, appointmentReminders: checked }))
                          }
                        />
                      </div>

                      <div className="flex items-center justify-between">
                        <div>
                          <label className="font-medium">تحديثات النظام</label>
                          <p className="text-sm text-gray-600">إشعارات بتحديثات المنصة</p>
                        </div>
                        <Switch
                          checked={settings.systemUpdates}
                          onCheckedChange={(checked) => 
                            setSettings(prev => ({ ...prev, systemUpdates: checked }))
                          }
                        />
                      </div>

                      <div className="flex items-center justify-between">
                        <div>
                          <label className="font-medium">رسائل تسويقية</label>
                          <p className="text-sm text-gray-600">عروض وأخبار المنصة</p>
                        </div>
                        <Switch
                          checked={settings.marketingEmails}
                          onCheckedChange={(checked) => 
                            setSettings(prev => ({ ...prev, marketingEmails: checked }))
                          }
                        />
                      </div>
                    </div>
                  </div>

                  <div className="pt-4 border-t">
                    <Button className="w-full">
                      حفظ الإعدادات
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

export default Notifications;
