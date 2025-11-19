import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Badge } from '@/components/ui/badge';
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';
import { Progress } from '@/components/ui/progress';
import { 
  Users, 
  MessageCircle, 
  Heart, 
  Trophy,
  Target,
  Calendar,
  ThumbsUp,
  Share2,
  Plus,
  Award,
  Activity,
  TrendingUp,
  User,
  Crown,
  Star,
  Bell,
  Clock,
  CheckCircle,
  XCircle,
  Edit2,
  Trash2,
  Search
} from 'lucide-react';

// تعريف الألوان الطبية
const medicalColors = {
  primary: '#007BFF',
  secondary: '#6C757D',
  success: '#28A745',
  danger: '#DC3545',
  warning: '#FFC107',
  info: '#17A2B8',
  light: '#F8F9FA',
  dark: '#343A40'
};

// تحويل التاريخ إلى نص عربي (مثلاً: "في 3 أيام")
const formatTimeUntil = (endDate: string): string => {
  const now = new Date();
  const end = new Date(endDate);
  const diff = end.getTime() - now.getTime();
  if (diff <= 0) return 'انتهى';
  
  const days = Math.floor(diff / (1000 * 60 * 60 * 24));
  const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
  
  if (days > 0) return `${days} يوم${days > 1 ? 'ا' : ''}`;
  if (hours > 0) return `${hours} ساعة${hours > 1 ? 'ت' : ''}`;
  return 'قليل جداً';
};

// استخراج اليوم والتاريخ الحالي
const getCurrentDate = () => {
  const date = new Date();
  return `${date.getDate()} ${['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'][date.getMonth()]}`;
};

// تعريف بيانات المجتمع
const supportGroups = [
  {
    id: 1,
    name: 'مرضى السكري - دعم متبادل',
    description: 'مجموعة لتبادل الخبرات والدعم بين مرضى السكري',
    members: 1248,
    posts: 89,
    category: 'السكري',
    image: '/placeholder.svg',
    isJoined: true,
    activity: 'نشط',
    moderator: 'د. سارة أحمد'
  },
  {
    id: 2,
    name: 'صحة القلب والأوعية الدموية',
    description: 'نصائح وإرشادات للحفاظ على صحة القلب',
    members: 892,
    posts: 56,
    category: 'القلب',
    image: '/placeholder.svg',
    isJoined: false,
    activity: 'نشط',
    moderator: 'د. محمد علي'
  },
  {
    id: 3,
    name: 'التغذية الصحية',
    description: 'وصفات ونصائح غذائية للحياة الصحية',
    members: 2156,
    posts: 145,
    category: 'التغذية',
    image: '/placeholder.svg',
    isJoined: true,
    activity: 'نشط جداً',
    moderator: 'أخصائية تغذية فاطمة'
  },
  {
    id: 4,
    name: 'الصحة النفسية والعقلية',
    description: 'دعم نفسي ومشاركة التجارب الإيجابية',
    members: 756,
    posts: 78,
    category: 'النفسية',
    image: '/placeholder.svg',
    isJoined: false,
    activity: 'متوسط',
    moderator: 'د. أحمد الخالدي'
  }
];

const healthChallenges = [
  {
    id: 1,
    title: 'تحدي 10,000 خطوة يومياً',
    description: 'هدف المشي 10,000 خطوة كل يوم لمدة شهر',
    participants: 342,
    duration: '30 يوم',
    progress: 65,
    reward: '100 نقطة',
    category: 'نشاط بدني',
    endDate: '2025-11-30',
    joined: true
  },
  {
    id: 2,
    title: 'شرب 8 أكواب ماء يومياً',
    description: 'المحافظة على شرب كمية كافية من الماء',
    participants: 567,
    duration: '21 يوم',
    progress: 80,
    reward: '75 نقطة',
    category: 'تغذية',
    endDate: '2025-11-25',
    joined: true
  },
  {
    id: 3,
    title: 'تحدي التأمل اليومي',
    description: 'ممارسة التأمل لمدة 10 دقائق يومياً',
    participants: 189,
    duration: '14 يوم',
    progress: 0,
    reward: '50 نقطة',
    category: 'صحة نفسية',
    endDate: '2025-11-20',
    joined: false
  }
];

const communityPosts = [
  {
    id: 1,
    author: 'أحمد محمد',
    avatar: '/placeholder.svg',
    time: '3 ساعات',
    content: 'نجحت في خفض مستوى السكر من 140 إلى 98 خلال شهرين! الحمد لله والشكر لكم على الدعم المستمر 🙏',
    likes: 45,
    comments: 12,
    group: 'مرضى السكري',
    badges: ['مبتدئ'],
    category: 'إنجاز',
    isModerator: false
  },
  {
    id: 2,
    author: 'فاطمة علي',
    avatar: '/placeholder.svg',
    time: '5 ساعات',
    content: 'شاركوني تجاربكم مع الأدوية الطبيعية للكوليسترول، هل جربتم الشوفان والجوز؟',
    likes: 23,
    comments: 18,
    group: 'صحة القلب',
    badges: ['خبير التغذية'],
    category: 'سؤال',
    isModerator: false
  },
  {
    id: 3,
    author: 'د. سارة أحمد',
    avatar: '/placeholder.svg',
    time: '8 ساعات',
    content: 'نصيحة اليوم: تناول وجبة الإفطار خلال ساعة من الاستيقاظ يساعد في تنظيم مستوى السكر طوال اليوم',
    likes: 89,
    comments: 7,
    group: 'مرضى السكري',
    badges: ['طبيب معتمد', 'خبير'],
    category: 'نصيحة طبية',
    isModerator: true
  }
];

const leaderboard = [
  { rank: 1, name: 'أحمد سالم', points: 2850, level: 'ماسي', avatar: '/placeholder.svg' },
  { rank: 2, name: 'فاطمة نور', points: 2720, level: 'ذهبي', avatar: '/placeholder.svg' },
  { rank: 3, name: 'محمد عبدالله', points: 2590, level: 'ذهبي', avatar: '/placeholder.svg' },
  { rank: 4, name: 'مريم أحمد', points: 2340, level: 'فضي', avatar: '/placeholder.svg' },
  { rank: 5, name: 'علي حسن', points: 2180, level: 'فضي', avatar: '/placeholder.svg' }
];

const userAchievements = [
  { id: 1, title: 'عضو نشط', description: '30 يوم متتالي', icon: <Activity className="h-5 w-5 text-blue-600" />, completed: true },
  { id: 2, title: 'داعم للآخرين', description: '100 إعجاب', icon: <Heart className="h-5 w-5 text-green-600" />, completed: true },
  { id: 3, title: 'مشارك مميز', description: '10 منشورات مفيدة', icon: <Star className="h-5 w-5 text-purple-600" />, completed: true },
  { id: 4, title: 'متحدث متميز', description: 'شارك 5 نصائح طبية', icon: <MessageCircle className="h-5 w-5 text-yellow-600" />, completed: false },
  { id: 5, title: 'متحدى ناجح', description: 'أنجز 3 تحديات', icon: <Trophy className="h-5 w-5 text-red-600" />, completed: false }
];

const notifications = [
  { id: 1, title: 'تم إنجاز التحدي', message: 'لقد أنجزت تحدي "شرب 8 أكواب ماء"', timestamp: 'منذ 10 دقائق', type: 'success' },
  { id: 2, title: 'تعليق جديد', message: 'رد على منشورك في مجموعة "التغذية"', timestamp: 'منذ 2 ساعة', type: 'info' },
  { id: 3, title: 'تحديث من المشرف', message: 'ملاحظات جديدة حول إدارة السكر', timestamp: 'منذ 5 ساعة', type: 'warning' }
];

// دالة لتحديد لون المستوى
const getLevelColor = (level: string) => {
  switch (level) {
    case 'ماسي': return 'text-purple-600';
    case 'ذهبي': return 'text-yellow-600';
    case 'فضي': return 'text-gray-600';
    case 'برونزي': return 'text-orange-600';
    default: return 'text-gray-600';
  }
};

// دالة لتحديد لون الفئة
const getCategoryColor = (category: string) => {
  switch (category) {
    case 'السكري': return 'bg-blue-100 text-blue-800';
    case 'القلب': return 'bg-red-100 text-red-800';
    case 'التغذية': return 'bg-green-100 text-green-800';
    case 'النفسية': return 'bg-purple-100 text-purple-800';
    default: return 'bg-gray-100 text-gray-800';
  }
};

// دالة لتحديد لون التنبيه
const getNotificationColor = (type: string) => {
  switch (type) {
    case 'success': return 'bg-green-100 text-green-800 border-green-200';
    case 'info': return 'bg-blue-100 text-blue-800 border-blue-200';
    case 'warning': return 'bg-yellow-100 text-yellow-800 border-yellow-200';
    default: return 'bg-gray-100 text-gray-800 border-gray-200';
  }
};

// دالة لحساب الوقت المتبقي للتحدي
const getTimeLeft = (endDate: string) => {
  const now = new Date();
  const end = new Date(endDate);
  const diff = end.getTime() - now.getTime();
  if (diff <= 0) return 'انتهى';

  const days = Math.floor(diff / (1000 * 60 * 60 * 24));
  const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));

  if (days > 0) return `${days} يوم${days > 1 ? 'ا' : ''}`;
  if (hours > 0) return `${hours} ساعة${hours > 1 ? 'ت' : ''}`;
  return 'قليل جداً';
};

// دالة لتحويل الوقت إلى نص عربي
const formatTime = (time: string) => {
  const parts = time.split(' ');
  if (parts.length === 2) {
    const num = parseInt(parts[0]);
    const unit = parts[1];
    return `${num} ${unit}${num > 1 ? 'ة' : ''}`;
  }
  return time;
};

// البحث في البيانات
const searchItems = (items: any[], query: string, keys: string[]) => {
  return items.filter(item =>
    keys.some(key => item[key]?.toString().toLowerCase().includes(query.toLowerCase()))
  );
};

const CommunitySupport = () => {
  const [activeTab, setActiveTab] = useState('groups');
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [showUserStats, setShowUserStats] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [filteredGroups, setFilteredGroups] = useState(supportGroups);
  const [filteredChallenges, setFilteredChallenges] = useState(healthChallenges);

  // تحديث الوقت المتبقي للتحديات كل دقيقة
  useEffect(() => {
    const interval = setInterval(() => {
      setFilteredChallenges(prev => prev.map(challenge => ({
        ...challenge,
        timeLeft: getTimeLeft(challenge.endDate)
      })));
    }, 60000);
    return () => clearInterval(interval);
  }, []);

  // فلترة المجموعات والتحديات عند تغيير البحث
  useEffect(() => {
    if (!searchQuery.trim()) {
      setFilteredGroups(supportGroups);
      setFilteredChallenges(healthChallenges);
      return;
    }

    setFilteredGroups(searchItems(supportGroups, searchQuery, ['name', 'description', 'moderator']));
    setFilteredChallenges(searchItems(healthChallenges, searchQuery, ['title', 'description', 'category']));
  }, [searchQuery]);

  // حساب الوقت الحالي
  const today = getCurrentDate();

  return (
    <div className="container mx-auto px-4 py-8 bg-white min-h-screen" dir="rtl">
      {/* Header */}
      <div className="max-w-7xl mx-auto mb-8">
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-6">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 mb-2">مجتمع الصحة</h1>
            <p className="text-gray-600">انضم لمجتمع داعم وشارك رحلتك الصحية مع الآخرين</p>
          </div>
          <div className="mt-4 md:mt-0 flex space-x-4 space-x-reverse">
            <Button variant="outline" size="icon" onClick={() => setNotificationsOpen(!notificationsOpen)}>
              <Bell className="h-5 w-5" />
            </Button>
            <Button variant="default" size="icon" onClick={() => setShowUserStats(!showUserStats)}>
              <User className="h-5 w-5" />
            </Button>
          </div>
        </div>

        {/* Search Bar */}
        <div className="mb-6">
          <Input
            placeholder="ابحث عن مجموعة أو تحدي..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            prefix={<Search className="h-4 w-4 text-gray-400" />}
            className="max-w-md"
          />
        </div>

        {/* Notifications Modal */}
        {notificationsOpen && (
          <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-end justify-center p-4">
            <div className="bg-white rounded-lg shadow-xl max-w-sm w-full">
              <div className="p-4 border-b">
                <h3 className="font-semibold text-lg">الإشعارات</h3>
              </div>
              <div className="max-h-96 overflow-y-auto p-4 space-y-3">
                {notifications.map((notif) => (
                  <div key={notif.id} className={`p-3 rounded-md border ${getNotificationColor(notif.type)}`}>
                    <div className="flex items-start justify-between">
                      <div>
                        <p className="font-medium">{notif.title}</p>
                        <p className="text-sm text-gray-600">{notif.message}</p>
                      </div>
                      <span className="text-xs text-gray-500">{notif.timestamp}</span>
                    </div>
                  </div>
                ))}
              </div>
              <div className="p-4 border-t text-right">
                <Button variant="outline" onClick={() => setNotificationsOpen(false)}>
                  إغلاق
                </Button>
              </div>
            </div>
          </div>
        )}

        {/* User Stats Modal */}
        {showUserStats && (
          <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4">
            <div className="bg-white rounded-lg shadow-xl max-w-md w-full">
              <div className="p-4 border-b">
                <h3 className="font-semibold text-lg">إحصائياتي</h3>
              </div>
              <div className="p-4 space-y-4">
                <div className="flex items-center justify-between">
                  <span>النقطة الحالية</span>
                  <span className="font-bold text-medical-blue">1,250</span>
                </div>
                <div className="flex items-center justify-between">
                  <span>المستوى الحالي</span>
                  <Badge className="bg-yellow-500 text-white">ذهبي</Badge>
                </div>
                <div className="flex items-center justify-between">
                  <span>عدد المشاركات</span>
                  <span className="font-bold">45</span>
                </div>
                <div className="flex items-center justify-between">
                  <span>عدد الإعجابات</span>
                  <span className="font-bold">120</span>
                </div>
              </div>
              <div className="p-4 border-t text-right">
                <Button onClick={() => setShowUserStats(false)}>إغلاق</Button>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Main Tabs */}
      <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
        <TabsList className="grid w-full grid-cols-5">
          <TabsTrigger value="groups">المجموعات</TabsTrigger>
          <TabsTrigger value="challenges">التحديات</TabsTrigger>
          <TabsTrigger value="posts">المنشورات</TabsTrigger>
          <TabsTrigger value="leaderboard">المتصدرون</TabsTrigger>
          <TabsTrigger value="rewards">المكافآت</TabsTrigger>
        </TabsList>

        {/* Groups Tab */}
        <TabsContent value="groups">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredGroups.map((group) => (
              <Card key={group.id} className="hover:shadow-lg transition-shadow">
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <Badge className={getCategoryColor(group.category)}>
                      {group.category}
                    </Badge>
                    <Badge variant={group.activity === 'نشط جداً' ? 'default' : 'secondary'}>
                      {group.activity}
                    </Badge>
                  </div>
                  <CardTitle className="text-lg">{group.name}</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-gray-600 text-sm mb-4">{group.description}</p>
                  
                  <div className="space-y-3">
                    <div className="flex items-center justify-between text-sm">
                      <div className="flex items-center">
                        <Users className="h-4 w-4 mr-2 text-gray-500" />
                        <span>{group.members.toLocaleString()} عضو</span>
                      </div>
                      <div className="flex items-center">
                        <MessageCircle className="h-4 w-4 mr-2 text-gray-500" />
                        <span>{group.posts} منشور</span>
                      </div>
                    </div>
                    
                    <div className="text-sm text-gray-600">
                      <span>المشرف: {group.moderator}</span>
                    </div>
                    
                    <Button 
                      className="w-full" 
                      variant={group.isJoined ? "outline" : "default"}
                    >
                      {group.isJoined ? "عضو بالفعل" : "انضم للمجموعة"}
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </TabsContent>

        {/* Challenges Tab */}
        <TabsContent value="challenges">
          <div className="space-y-6">
            <div className="flex justify-between items-center">
              <h2 className="text-xl font-bold">التحديات الصحية النشطة</h2>
              <Button>
                <Plus className="h-4 w-4 mr-2" />
                إنشاء تحدي
              </Button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {filteredChallenges.map((challenge) => (
                <Card key={challenge.id}>
                  <CardHeader>
                    <div className="flex items-center justify-between">
                      <Badge variant="outline">{challenge.category}</Badge>
                      <div className="flex items-center text-sm text-gray-600">
                        <Calendar className="h-4 w-4 mr-1" />
                        {challenge.duration}
                      </div>
                    </div>
                    <CardTitle className="text-lg">{challenge.title}</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <p className="text-gray-600 text-sm mb-4">{challenge.description}</p>
                    
                    <div className="space-y-4">
                      <div className="flex items-center justify-between text-sm">
                        <span>{challenge.participants} مشارك</span>
                        <span>ينتهي في {getTimeLeft(challenge.endDate)}</span>
                      </div>
                      
                      {challenge.joined && (
                        <div className="space-y-2">
                          <div className="flex justify-between text-sm">
                            <span>التقدم:</span>
                            <span>{challenge.progress}%</span>
                          </div>
                          <Progress value={challenge.progress} className="h-2" />
                        </div>
                      )}
                      
                      <div className="flex items-center justify-between">
                        <div className="flex items-center text-sm text-green-600">
                          <Trophy className="h-4 w-4 mr-1" />
                          {challenge.reward}
                        </div>
                        <Button 
                          size="sm" 
                          variant={challenge.joined ? "outline" : "default"}
                        >
                          {challenge.joined ? "متابعة" : "انضم"}
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        </TabsContent>

        {/* Posts Tab */}
        <TabsContent value="posts">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2 space-y-6">
              {/* New Post */}
              <Card>
                <CardHeader>
                  <CardTitle>مشاركة جديدة</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <Textarea placeholder="شارك تجربتك أو اطرح سؤالاً..." className="min-h-20" />
                    <div className="flex items-center justify-between">
                      <select className="p-2 border rounded">
                        <option>اختر المجموعة</option>
                        <option>مرضى السكري</option>
                        <option>صحة القلب</option>
                        <option>التغذية الصحية</option>
                      </select>
                      <Button>نشر</Button>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Posts Feed */}
              <div className="space-y-4">
                {communityPosts.map((post) => (
                  <Card key={post.id}>
                    <CardContent className="p-6">
                      <div className="flex items-start space-x-4 space-x-reverse">
                        <Avatar>
                          <AvatarImage src={post.avatar} />
                          <AvatarFallback>
                            <User className="h-5 w-5" />
                          </AvatarFallback>
                        </Avatar>
                        <div className="flex-1">
                          <div className="flex items-center space-x-2 space-x-reverse mb-2">
                            <h3 className="font-medium">{post.author}</h3>
                            {post.badges.map((badge, index) => (
                              <Badge key={index} variant="outline" className="text-xs">
                                {badge}
                              </Badge>
                            ))}
                            <span className="text-sm text-gray-500">• {formatTime(post.time)}</span>
                          </div>
                          
                          <div className="mb-2">
                            <Badge variant="secondary" className="text-xs">
                              {post.group}
                            </Badge>
                          </div>
                          
                          <p className="text-gray-800 mb-4">{post.content}</p>
                          
                          <div className="flex items-center space-x-6 space-x-reverse">
                            <button className="flex items-center text-gray-600 hover:text-red-600">
                              <Heart className="h-4 w-4 mr-1" />
                              <span>{post.likes}</span>
                            </button>
                            <button className="flex items-center text-gray-600 hover:text-blue-600">
                              <MessageCircle className="h-4 w-4 mr-1" />
                              <span>{post.comments}</span>
                            </button>
                            <button className="flex items-center text-gray-600 hover:text-green-600">
                              <Share2 className="h-4 w-4 mr-1" />
                              مشاركة
                            </button>
                            {post.isModerator && (
                              <>
                                <button className="flex items-center text-gray-600 hover:text-yellow-600">
                                  <Edit2 className="h-4 w-4 mr-1" />
                                  تعديل
                                </button>
                                <button className="flex items-center text-gray-600 hover:text-red-600">
                                  <Trash2 className="h-4 w-4 mr-1" />
                                  حذف
                                </button>
                              </>
                            )}
                          </div>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </div>

            {/* Sidebar */}
            <div className="space-y-6">
              {/* Top Contributors */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Star className="h-5 w-5 mr-2" />
                    أنشط الأعضاء
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {leaderboard.slice(0, 3).map((user) => (
                      <div key={user.rank} className="flex items-center space-x-3 space-x-reverse">
                        <Avatar className="h-8 w-8">
                          <AvatarImage src={user.avatar} />
                          <AvatarFallback>
                            <User className="h-4 w-4" />
                          </AvatarFallback>
                        </Avatar>
                        <div className="flex-1">
                          <p className="text-sm font-medium">{user.name}</p>
                          <p className={`text-xs ${getLevelColor(user.level)}`}>
                            {user.level} • {user.points} نقطة
                          </p>
                        </div>
                        {user.rank === 1 && <Crown className="h-4 w-4 text-yellow-500" />}
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>

              {/* Trending Topics */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <TrendingUp className="h-5 w-5 mr-2" />
                    المواضيع الشائعة
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    {[
                      'نصائح تخفيض السكر',
                      'تمارين صحة القلب',
                      'وصفات صحية',
                      'إدارة الضغط النفسي',
                      'فيتامينات ضرورية'
                    ].map((topic, index) => (
                      <div key={index} className="flex items-center justify-between p-2 hover:bg-gray-50 rounded">
                        <span className="text-sm">#{topic}</span>
                        <span className="text-xs text-gray-500">{Math.floor(Math.random() * 50) + 10}</span>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>
        </TabsContent>

        {/* Leaderboard Tab */}
        <TabsContent value="leaderboard">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <Trophy className="h-5 w-5 mr-2" />
                متصدري مجتمع الصحة
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {leaderboard.map((user) => (
                  <div key={user.rank} className="flex items-center space-x-4 space-x-reverse p-4 border rounded-lg">
                    <div className="flex items-center justify-center w-10 h-10 bg-gray-100 rounded-full">
                      <span className="font-bold text-lg">#{user.rank}</span>
                    </div>
                    <Avatar className="h-12 w-12">
                      <AvatarImage src={user.avatar} />
                      <AvatarFallback>
                        <User className="h-6 w-6" />
                      </AvatarFallback>
                    </Avatar>
                    <div className="flex-1">
                      <h3 className="font-medium">{user.name}</h3>
                      <p className={`text-sm ${getLevelColor(user.level)}`}>
                        مستوى {user.level}
                      </p>
                    </div>
                    <div className="text-center">
                      <p className="text-2xl font-bold text-medical-blue">{user.points.toLocaleString()}</p>
                      <p className="text-sm text-gray-600">نقطة</p>
                    </div>
                    {user.rank <= 3 && (
                      <div className="flex items-center">
                        {user.rank === 1 && <Crown className="h-6 w-6 text-yellow-500" />}
                        {user.rank === 2 && <Award className="h-6 w-6 text-gray-400" />}
                        {user.rank === 3 && <Award className="h-6 w-6 text-orange-500" />}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Rewards Tab */}
        <TabsContent value="rewards">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Trophy className="h-5 w-5 mr-2" />
                  نقاطي
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-center">
                  <div className="text-4xl font-bold text-medical-blue mb-2">1,250</div>
                  <p className="text-gray-600">نقطة متاحة</p>
                  <Badge className="mt-2 bg-yellow-500">مستوى ذهبي</Badge>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>المكافآت المتاحة</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  <div className="flex items-center justify-between p-3 border rounded">
                    <div>
                      <p className="font-medium">خصم 20% على التحاليل</p>
                      <p className="text-sm text-gray-600">500 نقطة</p>
                    </div>
                    <Button size="sm">استبدل</Button>
                  </div>
                  <div className="flex items-center justify-between p-3 border rounded">
                    <div>
                      <p className="font-medium">استشارة طبية مجانية</p>
                      <p className="text-sm text-gray-600">800 نقطة</p>
                    </div>
                    <Button size="sm">استبدل</Button>
                  </div>
                  <div className="flex items-center justify-between p-3 border rounded">
                    <div>
                      <p className="font-medium">تقرير صحي شامل</p>
                      <p className="text-sm text-gray-600">300 نقطة</p>
                    </div>
                    <Button size="sm">استبدل</Button>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>إنجازاتي</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {userAchievements.map((achievement) => (
                    <div key={achievement.id} className="flex items-center space-x-3 space-x-reverse">
                      <div className="p-2 bg-blue-100 rounded-full">
                        {achievement.icon}
                      </div>
                      <div>
                        <p className="font-medium">{achievement.title}</p>
                        <p className="text-sm text-gray-600">{achievement.description}</p>
                      </div>
                      {achievement.completed && <CheckCircle className="h-5 w-5 text-green-500 ml-2" />}
                      {!achievement.completed && <XCircle className="h-5 w-5 text-gray-400 ml-2" />}
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default CommunitySupport;