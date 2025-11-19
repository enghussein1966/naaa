
import React, { useState } from 'react';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Card, CardContent } from '@/components/ui/card';
import { 
  Star,
  Send,
  Heart,
  ThumbsUp,
  MessageCircle
} from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

interface Props {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

const RatingDialog: React.FC<Props> = ({ open, onOpenChange }) => {
  const [rating, setRating] = useState(0);
  const [hoverRating, setHoverRating] = useState(0);
  const [feedback, setFeedback] = useState('');
  const [selectedAspects, setSelectedAspects] = useState<string[]>([]);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const { toast } = useToast();

  const ratingLabels = [
    'غير راضي على الإطلاق',
    'غير راضي',
    'محايد',
    'راضي',
    'راضي جداً'
  ];

  const serviceAspects = [
    { id: 'speed', label: 'سرعة الخدمة', icon: '⚡' },
    { id: 'accuracy', label: 'دقة النتائج', icon: '🎯' },
    { id: 'ui', label: 'سهولة الاستخدام', icon: '🖥️' },
    { id: 'support', label: 'خدمة العملاء', icon: '🤝' },
    { id: 'features', label: 'المميزات المتقدمة', icon: '⭐' },
    { id: 'security', label: 'الأمان والخصوصية', icon: '🔒' }
  ];

  const handleAspectToggle = (aspectId: string) => {
    setSelectedAspects(prev => 
      prev.includes(aspectId) 
        ? prev.filter(id => id !== aspectId)
        : [...prev, aspectId]
    );
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (rating === 0) {
      toast({
        title: "يرجى تقييم الخدمة",
        description: "يجب اختيار تقييم قبل الإرسال",
        variant: "destructive"
      });
      return;
    }

    setIsSubmitting(true);

    // Simulate API call
    setTimeout(() => {
      toast({
        title: "شكراً لتقييمك!",
        description: "رأيك مهم جداً لنا ويساعدنا في تحسين خدماتنا",
      });
      setIsSubmitting(false);
      onOpenChange(false);
      // Reset form
      setRating(0);
      setHoverRating(0);
      setFeedback('');
      setSelectedAspects([]);
    }, 2000);
  };

  const renderStars = () => {
    return (
      <div className="flex items-center justify-center space-x-1 space-x-reverse">
        {[1, 2, 3, 4, 5].map((star) => (
          <button
            key={star}
            type="button"
            className="text-3xl transition-colors focus:outline-none"
            onMouseEnter={() => setHoverRating(star)}
            onMouseLeave={() => setHoverRating(0)}
            onClick={() => setRating(star)}
          >
            <Star 
              className={`h-8 w-8 ${
                star <= (hoverRating || rating) 
                  ? 'text-yellow-400 fill-yellow-400' 
                  : 'text-gray-300'
              }`}
            />
          </button>
        ))}
      </div>
    );
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-2xl">
        <DialogHeader className="text-center">
          <div className="flex justify-center mb-4">
            <div className="p-3 bg-yellow-100 rounded-full">
              <Star className="h-8 w-8 text-yellow-600" />
            </div>
          </div>
          <DialogTitle className="text-2xl font-bold text-medical-blue">
            تقييم خدمة صحتي شفاء
          </DialogTitle>
          <DialogDescription className="text-lg">
            رأيك يهمنا! ساعدنا في تحسين خدماتنا من خلال تقييمك الصادق
          </DialogDescription>
        </DialogHeader>

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Star Rating */}
          <div className="text-center space-y-4">
            <Label className="text-lg font-medium">كيف تقيم تجربتك معنا؟</Label>
            {renderStars()}
            {rating > 0 && (
              <p className="text-sm text-gray-600 font-medium">
                {ratingLabels[rating - 1]}
              </p>
            )}
          </div>

          {/* Service Aspects */}
          {rating > 0 && (
            <div className="space-y-3">
              <Label className="text-base font-medium">ما الذي أعجبك في خدمتنا؟ (اختياري)</Label>
              <div className="grid grid-cols-2 gap-2">
                {serviceAspects.map((aspect) => (
                  <Card
                    key={aspect.id}
                    className={`cursor-pointer transition-all ${
                      selectedAspects.includes(aspect.id)
                        ? 'ring-2 ring-medical-blue bg-blue-50'
                        : 'hover:bg-gray-50'
                    }`}
                    onClick={() => handleAspectToggle(aspect.id)}
                  >
                    <CardContent className="p-3">
                      <div className="flex items-center space-x-2 space-x-reverse">
                        <span className="text-lg">{aspect.icon}</span>
                        <span className="text-sm font-medium">{aspect.label}</span>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </div>
          )}

          {/* Written Feedback */}
          <div className="space-y-2">
            <Label htmlFor="feedback" className="text-base font-medium">
              شاركنا رأيك (اختياري)
            </Label>
            <Textarea
              id="feedback"
              value={feedback}
              onChange={(e) => setFeedback(e.target.value)}
              placeholder="اكتب ملاحظاتك أو اقتراحاتك لتحسين الخدمة..."
              rows={4}
              className="resize-none"
            />
          </div>

          {/* Rating Summary */}
          {rating > 0 && (
            <Card className={`${
              rating >= 4 ? 'bg-green-50 border-green-200' : 
              rating >= 3 ? 'bg-yellow-50 border-yellow-200' : 
              'bg-red-50 border-red-200'
            }`}>
              <CardContent className="p-4">
                <div className="flex items-center space-x-2 space-x-reverse">
                  {rating >= 4 ? (
                    <Heart className="h-5 w-5 text-green-600" />
                  ) : rating >= 3 ? (
                    <ThumbsUp className="h-5 w-5 text-yellow-600" />
                  ) : (
                    <MessageCircle className="h-5 w-5 text-red-600" />
                  )}
                  <div>
                    <p className={`font-medium ${
                      rating >= 4 ? 'text-green-800' : 
                      rating >= 3 ? 'text-yellow-800' : 
                      'text-red-800'
                    }`}>
                      {rating >= 4 ? 'شكراً لك! نحن سعداء برضاك عن خدمتنا' :
                       rating >= 3 ? 'شكراً لتقييمك، نسعى دائماً للتحسين' :
                       'نعتذر عن أي إزعاج، سنعمل على تحسين خدماتنا'}
                    </p>
                    <p className={`text-sm ${
                      rating >= 4 ? 'text-green-600' : 
                      rating >= 3 ? 'text-yellow-600' : 
                      'text-red-600'
                    }`}>
                      {rating >= 4 ? 'نقدر ثقتك بنا ونتطلع لخدمتك مستقبلاً' :
                       rating >= 3 ? 'ملاحظاتك تساعدنا في تطوير خدماتنا' :
                       'سيتواصل معك فريق خدمة العملاء قريباً'}
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Submit Buttons */}
          <div className="flex justify-end space-x-2 space-x-reverse pt-4">
            <Button
              type="button"
              variant="outline"
              onClick={() => onOpenChange(false)}
            >
              إلغاء
            </Button>
            <Button 
              type="submit" 
              disabled={isSubmitting || rating === 0}
              className="bg-yellow-600 hover:bg-yellow-700"
            >
              {isSubmitting ? (
                'جاري الإرسال...'
              ) : (
                <>
                  <Send className="h-4 w-4 mr-2" />
                  إرسال التقييم
                </>
              )}
            </Button>
          </div>
        </form>

        {/* Thank You Message */}
        <Card className="bg-blue-50 border-blue-200">
          <CardContent className="p-4 text-center">
            <p className="text-sm text-blue-800">
              💙 تقييمك يساعدنا في تقديم خدمة أفضل لجميع المستخدمين
            </p>
          </CardContent>
        </Card>
      </DialogContent>
    </Dialog>
  );
};

export default RatingDialog;
