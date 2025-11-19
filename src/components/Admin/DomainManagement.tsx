import React, { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  getAllowedDomains, 
  addAllowedDomain, 
  removeAllowedDomain,
  validateEmailDomain 
} from '@/utils/emailDomainValidation';
import { supabase } from '@/integrations/supabase/client';
import { Plus, Trash2, Mail, Shield, AlertCircle } from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

const DomainManagement = () => {
  const [domains, setDomains] = useState<string[]>([]);
  const [newDomain, setNewDomain] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const { toast } = useToast();

  useEffect(() => {
    loadDomains();
  }, []);

  const loadDomains = async () => {
    try {
      setIsLoading(true);
      // محاولة الحصول على الامتدادات من قاعدة البيانات
      const { data, error } = await supabase
        .rpc('get_allowed_domains');

      if (error) {
        console.error('خطأ في تحميل الامتدادات:', error);
        // استخدام القائمة المحلية كاحتياطي
        const allowedDomains = getAllowedDomains();
        setDomains(allowedDomains);
      } else {
        const domains = data?.map((item: any) => item.domain) || [];
        setDomains(domains.length > 0 ? domains : getAllowedDomains());
      }
    } catch (error) {
      console.error('خطأ في تحميل الامتدادات:', error);
      // استخدام القائمة المحلية كاحتياطي
      const allowedDomains = getAllowedDomains();
      setDomains(allowedDomains);
    } finally {
      setIsLoading(false);
    }
  };

  const handleAddDomain = async () => {
    if (!newDomain.trim()) {
      toast({
        title: "خطأ",
        description: "يرجى إدخال امتداد صحيح",
        variant: "destructive"
      });
      return;
    }

    setIsLoading(true);
    try {
      // محاولة إضافة الامتداد في قاعدة البيانات
      const { data, error } = await supabase
        .rpc('add_email_domain', { 
          new_domain: newDomain.trim(),
          description_text: `تم إضافة الامتداد ${newDomain.trim()}`,
          added_by_user: null
        });

      if (error) {
        console.error('خطأ في إضافة الامتداد:', error);
        // استخدام الطريقة المحلية كاحتياطي
        const success = addAllowedDomain(newDomain.trim());
        if (success) {
          setNewDomain('');
          loadDomains();
          toast({
            title: "نجح",
            description: `تم إضافة الامتداد ${newDomain} بنجاح`,
            variant: "default"
          });
        } else {
          toast({
            title: "خطأ",
            description: "فشل في إضافة الامتداد أو أنه موجود مسبقاً",
            variant: "destructive"
          });
        }
      } else {
        if (data.success) {
          setNewDomain('');
          loadDomains();
          toast({
            title: "نجح",
            description: data.message,
            variant: "default"
          });
        } else {
          toast({
            title: "خطأ",
            description: data.message,
            variant: "destructive"
          });
        }
      }
    } catch (error) {
      console.error('خطأ في إضافة الامتداد:', error);
      toast({
        title: "خطأ",
        description: "حدث خطأ غير متوقع",
        variant: "destructive"
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleRemoveDomain = async (domain: string) => {
    setIsLoading(true);
    try {
      // محاولة حذف الامتداد من قاعدة البيانات
      const { data, error } = await supabase
        .rpc('remove_email_domain', { 
          domain_to_remove: domain,
          removed_by_user: null,
          reason_text: `تم حذف الامتداد ${domain}`
        });

      if (error) {
        console.error('خطأ في حذف الامتداد:', error);
        // استخدام الطريقة المحلية كاحتياطي
        const success = removeAllowedDomain(domain);
        if (success) {
          loadDomains();
          toast({
            title: "نجح",
            description: `تم حذف الامتداد ${domain} بنجاح`,
            variant: "default"
          });
        } else {
          toast({
            title: "خطأ",
            description: "فشل في حذف الامتداد",
            variant: "destructive"
          });
        }
      } else {
        if (data.success) {
          loadDomains();
          toast({
            title: "نجح",
            description: data.message,
            variant: "default"
          });
        } else {
          toast({
            title: "خطأ",
            description: data.message,
            variant: "destructive"
          });
        }
      }
    } catch (error) {
      console.error('خطأ في حذف الامتداد:', error);
      toast({
        title: "خطأ",
        description: "حدث خطأ غير متوقع",
        variant: "destructive"
      });
    } finally {
      setIsLoading(false);
    }
  };

  const testEmailDomain = async (email: string) => {
    try {
      const { data, error } = await supabase
        .rpc('validate_email_domain', { email_address: email });

      if (error) {
        console.error('خطأ في اختبار الامتداد:', error);
        // استخدام الطريقة المحلية كاحتياطي
        const validation = validateEmailDomain(email);
        return validation;
      }

      return {
        isValid: data.is_valid,
        message: data.message
      };
    } catch (error) {
      console.error('خطأ في اختبار الامتداد:', error);
      // استخدام الطريقة المحلية كاحتياطي
      const validation = validateEmailDomain(email);
      return validation;
    }
  };

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Shield className="h-5 w-5" />
            إدارة الامتدادات المسموحة
          </CardTitle>
          <CardDescription>
            إدارة الامتدادات المسموحة لإنشاء الحسابات في النظام
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* إضافة امتداد جديد */}
          <div className="space-y-4">
            <div className="flex gap-2">
              <div className="flex-1">
                <Label htmlFor="newDomain">إضافة امتداد جديد</Label>
                <Input
                  id="newDomain"
                  type="text"
                  placeholder="مثال: company.com"
                  value={newDomain}
                  onChange={(e) => setNewDomain(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleAddDomain()}
                />
              </div>
              <Button 
                onClick={handleAddDomain}
                disabled={isLoading || !newDomain.trim()}
                className="mt-6"
              >
                <Plus className="h-4 w-4 mr-2" />
                إضافة
              </Button>
            </div>
          </div>

          {/* قائمة الامتدادات الحالية */}
          <div className="space-y-4">
            <h3 className="text-lg font-medium">الامتدادات الحالية</h3>
            {domains.length === 0 ? (
              <Alert>
                <AlertCircle className="h-4 w-4" />
                <AlertDescription>
                  لا توجد امتدادات مسموحة حالياً
                </AlertDescription>
              </Alert>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                {domains.map((domain, index) => (
                  <div key={index} className="flex items-center justify-between p-3 border rounded-lg">
                    <div className="flex items-center gap-2">
                      <Mail className="h-4 w-4 text-blue-600" />
                      <span className="font-mono text-sm">@{domain}</span>
                    </div>
                    <Button
                      variant="destructive"
                      size="sm"
                      onClick={() => handleRemoveDomain(domain)}
                      disabled={isLoading}
                    >
                      <Trash2 className="h-3 w-3" />
                    </Button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* إحصائيات */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Card className="bg-blue-50 border-blue-200">
              <CardContent className="p-4">
                <div className="flex items-center gap-2">
                  <Shield className="h-4 w-4 text-blue-600" />
                  <span className="text-sm font-medium">إجمالي الامتدادات</span>
                </div>
                <p className="text-2xl font-bold text-blue-600 mt-1">{domains.length}</p>
              </CardContent>
            </Card>
            
            <Card className="bg-green-50 border-green-200">
              <CardContent className="p-4">
                <div className="flex items-center gap-2">
                  <Mail className="h-4 w-4 text-green-600" />
                  <span className="text-sm font-medium">امتدادات نشطة</span>
                </div>
                <p className="text-2xl font-bold text-green-600 mt-1">{domains.length}</p>
              </CardContent>
            </Card>
            
            <Card className="bg-orange-50 border-orange-200">
              <CardContent className="p-4">
                <div className="flex items-center gap-2">
                  <AlertCircle className="h-4 w-4 text-orange-600" />
                  <span className="text-sm font-medium">آخر تحديث</span>
                </div>
                <p className="text-sm text-orange-600 mt-1">الآن</p>
              </CardContent>
            </Card>
          </div>
        </CardContent>
      </Card>

      {/* اختبار الامتدادات */}
      <Card>
        <CardHeader>
          <CardTitle>اختبار الامتدادات</CardTitle>
          <CardDescription>
            اختبر صحة البريد الإلكتروني مع الامتدادات المسموحة
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="flex gap-2">
              <Input
                type="email"
                placeholder="test@example.com"
                id="testEmail"
              />
              <Button 
                onClick={async () => {
                  const email = (document.getElementById('testEmail') as HTMLInputElement)?.value;
                  if (email) {
                    const result = await testEmailDomain(email);
                    toast({
                      title: result.isValid ? "صحيح" : "غير صحيح",
                      description: result.message,
                      variant: result.isValid ? "default" : "destructive"
                    });
                  }
                }}
              >
                اختبار
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default DomainManagement;
