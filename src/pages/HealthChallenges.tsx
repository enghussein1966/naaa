import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Trophy, Zap, Footprints, Droplets, Bed, Check, Plus } from 'lucide-react';

const challengesData = {
  available: [
    {
      id: 'walk10k',
      title: 'تحدي المشي 10,000 خطوة',
      description: 'امشِ 10,000 خطوة يوميًا لمدة 30 يومًا لتحسين لياقتك.',
      icon: Footprints,
      duration: 30,
      category: 'لياقة',
      color: 'blue',
      progress: 0,
      joined: false,
    },
    {
      id: 'hydrate',
      title: 'تحدي شرب الماء',
      description: 'اشرب 8 أكواب من الماء يوميًا لمدة أسبوعين.',
      icon: Droplets,
      duration: 14,
      category: 'تغذية',
      color: 'sky',
      progress: 0,
      joined: false,
    },
    {
      id: 'sleep8h',
      title: 'تحدي النوم الصحي',
      description: 'احصل على 8 ساعات من النوم كل ليلة لمدة شهر.',
      icon: Bed,
      duration: 30,
      category: 'نمط حياة',
      color: 'purple',
      progress: 0,
      joined: false,
    },
  ],
  active: [
    {
      id: 'noSugar',
      title: 'تحدي السكر صفر',
      description: 'تجنب السكر المضاف لمدة 21 يومًا.',
      icon: Zap,
      duration: 21,
      category: 'تغذية',
      color: 'red',
      progress: 45,
      joined: true,
    },
  ],
  completed: [
    {
      id: 'meditate5m',
      title: 'تحدي التأمل اليومي',
      description: 'تأمل لمدة 5 دقائق كل صباح.',
      icon: Zap, // Placeholder icon
      duration: 15,
      category: 'صحة نفسية',
      color: 'green',
      progress: 100,
      joined: true,
    },
  ],
};

const HealthChallenges = () => {
  const [challenges, setChallenges] = useState(challengesData);

  const handleJoinChallenge = (id: string) => {
    setChallenges(prev => {
      const newAvailable = prev.available.filter(c => c.id !== id);
      const challengeToMove = prev.available.find(c => c.id === id);
      if (challengeToMove) {
        challengeToMove.joined = true;
        return {
          ...prev,
          available: newAvailable,
          active: [...prev.active, challengeToMove],
        };
      }
      return prev;
    });
  };

  const ChallengeCard = ({ challenge, onJoin, activeTab }: any) => {
    const Icon = challenge.icon;
    return (
      <Card className="flex flex-col">
        <CardHeader>
          <div className="flex items-center justify-between">
            <div className={`p-2 rounded-full bg-${challenge.color}-100`}>
              <Icon className={`h-6 w-6 text-${challenge.color}-600`} />
            </div>
            <Badge variant="outline">{challenge.category}</Badge>
          </div>
          <CardTitle className="pt-2">{challenge.title}</CardTitle>
        </CardHeader>
        <CardContent className="flex-grow">
          <p className="text-sm text-muted-foreground mb-4">{challenge.description}</p>
          {challenge.joined && (
            <div>
              <div className="flex justify-between items-center mb-1">
                <span className="text-sm font-medium">التقدم</span>
                <span className="text-sm font-bold text-${challenge.color}-600">{challenge.progress}%</span>
              </div>
              <Progress value={challenge.progress} className={`h-2 bg-${challenge.color}-200`} />
            </div>
          )}
        </CardContent>
        <CardFooter className="flex justify-between items-center">
          <span className="text-sm text-muted-foreground">المدة: {challenge.duration} يوم</span>
          {activeTab === 'available' && (
            <Button onClick={() => onJoin(challenge.id)}>
              <Plus className="mr-2 h-4 w-4" /> انضم للتحدي
            </Button>
          )}
          {activeTab === 'completed' && (
            <div className="flex items-center text-green-600">
              <Check className="mr-2 h-5 w-5" />
              <span>مكتمل</span>
            </div>
          )}
        </CardFooter>
      </Card>
    );
  };

  return (
    <div className="container mx-auto p-4 md:p-8">
      <div className="text-center mb-8">
        <Trophy className="mx-auto h-12 w-12 text-yellow-500 mb-2" />
        <h1 className="text-3xl font-bold">التحديات الصحية</h1>
        <p className="text-muted-foreground">انضم إلى تحدياتنا وحسّن من صحتك بطريقة ممتعة.</p>
      </div>

      <Tabs defaultValue="available" className="w-full">
        <TabsList className="grid w-full grid-cols-3">
          <TabsTrigger value="available">تحديات متاحة</TabsTrigger>
          <TabsTrigger value="active">تحدياتي النشطة</TabsTrigger>
          <TabsTrigger value="completed">تحديات مكتملة</TabsTrigger>
        </TabsList>
        
        <TabsContent value="available">
          <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3 mt-6">
            {challenges.available.map(c => <ChallengeCard key={c.id} challenge={c} onJoin={handleJoinChallenge} activeTab="available" />)}
          </div>
        </TabsContent>

        <TabsContent value="active">
          <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3 mt-6">
            {challenges.active.map(c => <ChallengeCard key={c.id} challenge={c} activeTab="active" />)}
          </div>
        </TabsContent>

        <TabsContent value="completed">
          <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3 mt-6">
            {challenges.completed.map(c => <ChallengeCard key={c.id} challenge={c} activeTab="completed" />)}
          </div>
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default HealthChallenges;
