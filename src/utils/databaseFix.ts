// أدوات إصلاح قاعدة البيانات
import { supabase } from '@/integrations/supabase/client';

export interface FixResult {
  step: string;
  success: boolean;
  message: string;
  details?: any;
}

// إصلاح مشاكل قاعدة البيانات الأساسية
export const fixBasicDatabaseIssues = async (): Promise<FixResult[]> => {
  const results: FixResult[] = [];
  
  try {
    // 1. التحقق من الاتصال
    results.push({
      step: '1. التحقق من الاتصال',
      success: false,
      message: 'بدء التحقق من الاتصال...'
    });

    const { data: connectionTest, error: connectionError } = await supabase
      .from('profiles')
      .select('count')
      .limit(1);

    if (connectionError) {
      results.push({
        step: '1. التحقق من الاتصال',
        success: false,
        message: `فشل الاتصال: ${connectionError.message}`,
        details: connectionError
      });
      return results;
    }

    results.push({
      step: '1. التحقق من الاتصال',
      success: true,
      message: 'تم الاتصال بنجاح'
    });

    // 2. إنشاء الجداول المفقودة
    const requiredTables = [
      {
        name: 'profiles',
        sql: `
          CREATE TABLE IF NOT EXISTS public.profiles (
            id UUID REFERENCES auth.users(id) ON DELETE CASCADE PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL,
            avatar_url TEXT,
            phone TEXT,
            date_of_birth DATE,
            gender TEXT CHECK (gender IN ('male', 'female', 'other')),
            nationality TEXT,
            address TEXT,
            city TEXT,
            country TEXT DEFAULT 'IQ',
            language TEXT DEFAULT 'ar',
            timezone TEXT DEFAULT 'Asia/Baghdad',
            medical_history TEXT,
            allergies TEXT[],
            current_medications TEXT[],
            emergency_contact_name TEXT,
            emergency_contact_phone TEXT,
            emergency_contact_relation TEXT,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
          );
        `
      },
      {
        name: 'medical_tests',
        sql: `
          CREATE TABLE IF NOT EXISTS public.medical_tests (
            id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
            user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
            test_name TEXT NOT NULL,
            test_type TEXT NOT NULL,
            test_category TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'in_progress', 'completed', 'cancelled')),
            scheduled_date TIMESTAMP WITH TIME ZONE,
            completed_date TIMESTAMP WITH TIME ZONE,
            lab_name TEXT,
            lab_address TEXT,
            cost DECIMAL(10,2),
            payment_status TEXT DEFAULT 'pending' CHECK (payment_status IN ('pending', 'paid', 'refunded')),
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
          );
        `
      },
      {
        name: 'test_results',
        sql: `
          CREATE TABLE IF NOT EXISTS public.test_results (
            id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
            test_id UUID REFERENCES public.medical_tests(id) ON DELETE CASCADE,
            user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
            result_data JSONB NOT NULL,
            ai_analysis JSONB,
            recommendations TEXT[],
            health_score INTEGER CHECK (health_score >= 0 AND health_score <= 100),
            risk_level TEXT CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
            doctor_notes TEXT,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
          );
        `
      },
      {
        name: 'health_metrics',
        sql: `
          CREATE TABLE IF NOT EXISTS public.health_metrics (
            id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
            user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
            metric_name TEXT NOT NULL,
            metric_value DECIMAL(10,2),
            metric_unit TEXT,
            recorded_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            notes TEXT,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
          );
        `
      },
      {
        name: 'notifications',
        sql: `
          CREATE TABLE IF NOT EXISTS public.notifications (
            id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
            user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            type TEXT DEFAULT 'info' CHECK (type IN ('info', 'success', 'warning', 'error')),
            is_read BOOLEAN DEFAULT false,
            action_url TEXT,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
          );
        `
      },
      {
        name: 'subscriptions',
        sql: `
          CREATE TABLE IF NOT EXISTS public.subscriptions (
            id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
            user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
            plan_name TEXT NOT NULL,
            plan_type TEXT NOT NULL,
            status TEXT DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'cancelled', 'expired')),
            start_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            end_date TIMESTAMP WITH TIME ZONE,
            price DECIMAL(10,2),
            payment_method TEXT,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
          );
        `
      }
    ];

    for (const table of requiredTables) {
      try {
        // التحقق من وجود الجدول
        const { error: checkError } = await supabase
          .from(table.name as any)
          .select('count')
          .limit(1);

        if (checkError && checkError.code === 'PGRST116') {
          // الجدول غير موجود - محاولة إنشاؤه
          results.push({
            step: `2. إنشاء جدول ${table.name}`,
            success: false,
            message: `الجدول ${table.name} غير موجود - محاولة إنشاؤه...`
          });

          // ملاحظة: لا يمكن إنشاء الجداول من خلال العميل
          // يجب تطبيق SQL في Supabase Dashboard
          results.push({
            step: `2. إنشاء جدول ${table.name}`,
            success: false,
            message: `يتطلب إنشاء الجدول ${table.name} يدوياً في Supabase Dashboard`,
            details: {
              sql: table.sql,
              instruction: 'انسخ والصق الكود أعلاه في SQL Editor في Supabase Dashboard'
            }
          });
        } else if (checkError) {
          results.push({
            step: `2. فحص جدول ${table.name}`,
            success: false,
            message: `خطأ في الجدول ${table.name}: ${checkError.message}`,
            details: checkError
          });
        } else {
          results.push({
            step: `2. فحص جدول ${table.name}`,
            success: true,
            message: `الجدول ${table.name} موجود ويعمل`
          });
        }
      } catch (tableError) {
        results.push({
          step: `2. فحص جدول ${table.name}`,
          success: false,
          message: `خطأ في فحص الجدول ${table.name}: ${tableError}`,
          details: tableError
        });
      }
    }

    // 3. إعداد سياسات RLS
    results.push({
      step: '3. إعداد سياسات RLS',
      success: false,
      message: 'بدء إعداد سياسات RLS...'
    });

    const rlsPolicies = [
      {
        table: 'profiles',
        policy: `
          CREATE POLICY "Users can view own profile" ON public.profiles
          FOR SELECT USING (auth.uid() = id);
        `
      },
      {
        table: 'profiles',
        policy: `
          CREATE POLICY "Users can update own profile" ON public.profiles
          FOR UPDATE USING (auth.uid() = id);
        `
      },
      {
        table: 'medical_tests',
        policy: `
          CREATE POLICY "Users can view own tests" ON public.medical_tests
          FOR SELECT USING (auth.uid() = user_id);
        `
      },
      {
        table: 'test_results',
        policy: `
          CREATE POLICY "Users can view own results" ON public.test_results
          FOR SELECT USING (auth.uid() = user_id);
        `
      },
      {
        table: 'notifications',
        policy: `
          CREATE POLICY "Users can view own notifications" ON public.notifications
          FOR SELECT USING (auth.uid() = user_id);
        `
      }
    ];

    for (const policy of rlsPolicies) {
      results.push({
        step: `3. سياسة RLS لجدول ${policy.table}`,
        success: false,
        message: `يتطلب تطبيق سياسة RLS يدوياً في Supabase Dashboard`,
        details: {
          sql: policy.policy,
          instruction: 'انسخ والصق الكود أعلاه في SQL Editor في Supabase Dashboard'
        }
      });
    }

    // 4. إنشاء الفهارس
    results.push({
      step: '4. إنشاء الفهارس',
      success: false,
      message: 'بدء إنشاء الفهارس...'
    });

    const indexes = [
      'CREATE INDEX IF NOT EXISTS idx_profiles_email ON public.profiles(email);',
      'CREATE INDEX IF NOT EXISTS idx_medical_tests_user_id ON public.medical_tests(user_id);',
      'CREATE INDEX IF NOT EXISTS idx_test_results_user_id ON public.test_results(user_id);',
      'CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON public.notifications(user_id);',
      'CREATE INDEX IF NOT EXISTS idx_notifications_created_at ON public.notifications(created_at);'
    ];

    for (const index of indexes) {
      results.push({
        step: '4. إنشاء الفهارس',
        success: false,
        message: `يتطلب تطبيق الفهرس يدوياً في Supabase Dashboard`,
        details: {
          sql: index,
          instruction: 'انسخ والصق الكود أعلاه في SQL Editor في Supabase Dashboard'
        }
      });
    }

    // 5. اختبار نهائي
    results.push({
      step: '5. الاختبار النهائي',
      success: false,
      message: 'بدء الاختبار النهائي...'
    });

    const { data: finalTest, error: finalError } = await supabase
      .from('profiles')
      .select('count')
      .limit(1);

    if (finalError) {
      results.push({
        step: '5. الاختبار النهائي',
        success: false,
        message: `فشل الاختبار النهائي: ${finalError.message}`,
        details: finalError
      });
    } else {
      results.push({
        step: '5. الاختبار النهائي',
        success: true,
        message: 'تم الاختبار النهائي بنجاح'
      });
    }

  } catch (error) {
    results.push({
      step: 'خطأ عام',
      success: false,
      message: `خطأ غير متوقع: ${error}`,
      details: error
    });
  }

  return results;
};

// إنشاء تقرير إصلاح مفصل
export const generateFixReport = (results: FixResult[]): string => {
  let report = '🔧 تقرير إصلاح قاعدة البيانات\n\n';
  
  const successfulSteps = results.filter(r => r.success).length;
  const totalSteps = results.length;
  
  report += `✅ الخطوات الناجحة: ${successfulSteps}/${totalSteps}\n\n`;
  
  results.forEach(result => {
    const status = result.success ? '✅' : '❌';
    report += `${status} ${result.step}\n`;
    report += `   ${result.message}\n`;
    if (result.details) {
      report += `   📋 التفاصيل: ${JSON.stringify(result.details, null, 2)}\n`;
    }
    report += '\n';
  });
  
  if (successfulSteps === totalSteps) {
    report += '🎉 تم إصلاح جميع المشاكل! قاعدة البيانات تعمل بشكل مثالي.\n';
  } else {
    report += '⚠️ هناك مشاكل تحتاج إلى إصلاح يدوي. راجع التفاصيل أعلاه.\n';
  }
  
  return report;
};

// إصلاح سريع للمشاكل الشائعة
export const quickFix = async (): Promise<FixResult[]> => {
  const results: FixResult[] = [];
  
  try {
    results.push({
      step: 'إصلاح سريع',
      success: false,
      message: 'بدء الإصلاح السريع...'
    });

    // 1. اختبار الاتصال
    const { data, error } = await supabase
      .from('profiles')
      .select('count')
      .limit(1);

    if (error) {
      results.push({
        step: 'إصلاح سريع',
        success: false,
        message: `فشل الاتصال: ${error.message}`,
        details: {
          suggestion: 'تحقق من إعدادات Supabase في client.ts',
          url: 'https://supabase.com/dashboard'
        }
      });
    } else {
      results.push({
        step: 'إصلاح سريع',
        success: true,
        message: 'الاتصال يعمل بشكل صحيح'
      });
    }

  } catch (error) {
    results.push({
      step: 'إصلاح سريع',
      success: false,
      message: `خطأ في الإصلاح السريع: ${error}`,
      details: error
    });
  }

  return results;
};
