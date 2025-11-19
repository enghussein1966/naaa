import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Label } from '@/components/ui/label';
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group';
import { Star, ThumbsUp, ThumbsDown } from 'lucide-react';

interface ConsultationFeedbackProps {
  doctor: {
    name: string;
    specialty: string;
  };
  onSubmit: (feedback: {
    rating: number;
    comment: string;
    helpful: boolean | null;
  }) => void;
  onSkip: () => void;
}

const ConsultationFeedback: React.FC<ConsultationFeedbackProps> = ({ 
  doctor,
  onSubmit,
  onSkip
}) => {
  const [rating, setRating] = useState<number | null>(null);
  const [comment, setComment] = useState('');
  const [helpful, setHelpful] = useState<boolean | null>(null);

  const handleSubmit = () => {
    if (rating !== null) {
      onSubmit({
        rating,
        comment,
        helpful
      });
    }
  };

  return (
    <Card className="max-w-2xl mx-auto">
      <CardHeader>
        <CardTitle className="text-center">تقييم الاستشارة</CardTitle>
        <p className="text-center text-gray-600">
          مع {doctor.name} - {doctor.specialty}
        </p>
      </CardHeader>
      <CardContent className="space-y-6">
        <div className="text-center">
          <Label className="text-lg font-medium mb-4 block">كيف تقيم تجربتك؟</Label>
          <RadioGroup 
            value={rating?.toString() || ''} 
            onValueChange={(value) => setRating(parseInt(value))}
            className="flex justify-center space-x-1 space-x-reverse"
          >
            {[1, 2, 3, 4, 5].map((star) => (
              <div key={star} className="flex flex-col items-center">
                <RadioGroupItem 
                  value={star.toString()} 
                  id={`star-${star}`} 
                  className="sr-only" 
                />
                <Label 
                  htmlFor={`star-${star}`} 
                  className="cursor-pointer"
                >
                  <Star 
                    className={`h-10 w-10 ${star <= (rating || 0) ? 'text-yellow-400 fill-current' : 'text-gray-300'}`} 
                  />
                </Label>
              </div>
            ))}
          </RadioGroup>
        </div>

        <div>
          <Label htmlFor="comment">ملاحظاتك وتعليقاتك</Label>
          <Textarea
            id="comment"
            value={comment}
            onChange={(e) => setComment(e.target.value)}
            placeholder="شاركنا تجربتك في هذه الاستشارة... ما الذي أعجبك؟ وما الذي يمكن تحسينه؟"
            className="min-h-24"
          />
        </div>

        <div>
          <Label className="mb-3 block">هل كانت الاستشارة مفيدة لك؟</Label>
          <div className="flex justify-center space-x-4 space-x-reverse">
            <Button
              variant={helpful === true ? "default" : "outline"}
              onClick={() => setHelpful(true)}
              className="flex items-center"
            >
              <ThumbsUp className="h-4 w-4 ml-2" />
              نعم
            </Button>
            <Button
              variant={helpful === false ? "default" : "outline"}
              onClick={() => setHelpful(false)}
              className="flex items-center"
            >
              <ThumbsDown className="h-4 w-4 ml-2" />
              لا
            </Button>
          </div>
        </div>

        <div className="flex flex-col sm:flex-row gap-3 pt-4">
          <Button 
            onClick={handleSubmit}
            className="flex-1"
            disabled={rating === null}
          >
            إرسال التقييم
          </Button>
          <Button 
            variant="outline" 
            onClick={onSkip}
            className="flex-1"
          >
            تخطي
          </Button>
        </div>
      </CardContent>
    </Card>
  );
};

export default ConsultationFeedback;