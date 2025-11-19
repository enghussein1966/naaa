// تشخيص مفصل لمشاكل قاعدة البيانات
import { supabase } from '@/integrations/supabase/client';

export interface DiagnosisResult {
  step: string;
  success: boolean;
  message: string;
  details?: any;
  suggestion?: string;
}

// تشخيص شامل لقاعدة البيانات
export const diagnoseDatabaseIssues = async (): Promise<DiagnosisResult[]> => {
  const results: DiagnosisResult[] = [];
  
  try {
    // 1. اختبار الاتصال الأساسي
    results.push({
      step: '1. اختبار الاتصال الأساسي',
      success: false,
      message: 'بدء اختبار الاتصال...',
      suggestion: 'التحقق من اتصال الإنترنت وإعدادات Supabase'
    });

    const { data: connectionTest, error: connectionError } = await supabase
      .from('profiles')
      .select('count')
      .limit(1);

    if (connectionError) {
      results.push({
        step: '1. اختبار الاتصال الأساسي',
        success: false,
        message: `فشل الاتصال: ${connectionError.message}`,
        details: connectionError,
        suggestion: 'تحقق من URL والمفاتيح في client.ts'
      });
    } else {
      results.push({
        step: '1. اختبار الاتصال الأساسي',
        success: true,
        message: 'تم الاتصال بنجاح',
        details: connectionTest
      });
    }

    // 2. اختبار الجداول المطلوبة
    const requiredTables = ['profiles', 'medical_tests', 'test_results', 'health_metrics', 'notifications', 'subscriptions'];
    
    for (const table of requiredTables) {
      try {
        const { error } = await supabase
          .from(table as any)
          .select('count')
          .limit(1);

        if (error && error.code === 'PGRST116') {
          results.push({
            step: `2. فحص جدول ${table}`,
            success: false,
            message: `الجدول ${table} غير موجود`,
            suggestion: 'اطبق ملف setup_database.sql في Supabase Dashboard'
          });
        } else if (error) {
          results.push({
            step: `2. فحص جدول ${table}`,
            success: false,
            message: `خطأ في الجدول ${table}: ${error.message}`,
            details: error,
            suggestion: 'تحقق من صلاحيات قاعدة البيانات'
          });
        } else {
          results.push({
            step: `2. فحص جدول ${table}`,
            success: true,
            message: `الجدول ${table} موجود ويعمل`
          });
        }
      } catch (tableError) {
        results.push({
          step: `2. فحص جدول ${table}`,
          success: false,
          message: `خطأ غير متوقع في الجدول ${table}: ${tableError}`,
          suggestion: 'تحقق من إعدادات قاعدة البيانات'
        });
      }
    }

    // 3. اختبار إنشاء بيانات تجريبية
    results.push({
      step: '3. اختبار إنشاء بيانات تجريبية',
      success: false,
      message: 'بدء اختبار إنشاء البيانات...',
      suggestion: 'التحقق من صلاحيات الكتابة في قاعدة البيانات'
    });

    try {
      const testData = {
        id: '00000000-0000-0000-0000-000000000000',
        email: 'test@example.com',
        full_name: 'Test User',
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString()
      };

      const { data: insertData, error: insertError } = await supabase
        .from('profiles')
        .insert(testData)
        .select()
        .single();

      if (insertError) {
        results.push({
          step: '3. اختبار إنشاء بيانات تجريبية',
          success: false,
          message: `فشل في إنشاء البيانات: ${insertError.message}`,
          details: insertError,
          suggestion: 'تحقق من سياسات RLS وصلاحيات الكتابة'
        });
      } else {
        results.push({
          step: '3. اختبار إنشاء بيانات تجريبية',
          success: true,
          message: 'تم إنشاء البيانات بنجاح',
          details: insertData
        });

        // حذف البيانات التجريبية
        await supabase
          .from('profiles')
          .delete()
          .eq('id', '00000000-0000-0000-0000-000000000000');
      }
    } catch (createError) {
      results.push({
        step: '3. اختبار إنشاء بيانات تجريبية',
        success: false,
        message: `خطأ في إنشاء البيانات: ${createError}`,
        suggestion: 'تحقق من إعدادات قاعدة البيانات'
      });
    }

    // 4. اختبار المصادقة
    results.push({
      step: '4. اختبار المصادقة',
      success: false,
      message: 'بدء اختبار المصادقة...',
      suggestion: 'التحقق من إعدادات Supabase Auth'
    });

    try {
      const { data: authData, error: authError } = await supabase.auth.getSession();
      
      if (authError) {
        results.push({
          step: '4. اختبار المصادقة',
          success: false,
          message: `خطأ في المصادقة: ${authError.message}`,
          details: authError,
          suggestion: 'تحقق من إعدادات Supabase Auth'
        });
      } else {
        results.push({
          step: '4. اختبار المصادقة',
          success: true,
          message: 'المصادقة تعمل بشكل صحيح',
          details: authData
        });
      }
    } catch (authTestError) {
      results.push({
        step: '4. اختبار المصادقة',
        success: false,
        message: `خطأ في اختبار المصادقة: ${authTestError}`,
        suggestion: 'تحقق من إعدادات Supabase Auth'
      });
    }

  } catch (error) {
    results.push({
      step: 'خطأ عام',
      success: false,
      message: `خطأ غير متوقع: ${error}`,
      suggestion: 'تحقق من إعدادات المشروع'
    });
  }

  return results;
};

// إصلاح تلقائي للمشاكل الشائعة
export const autoFixDatabaseIssues = async (): Promise<DiagnosisResult[]> => {
  const results: DiagnosisResult[] = [];
  
  try {
    results.push({
      step: 'بدء الإصلاح التلقائي',
      success: false,
      message: 'محاولة إصلاح المشاكل تلقائياً...',
      suggestion: 'انتظر حتى اكتمال العملية'
    });

    // 1. محاولة إنشاء الجداول المفقودة
    const requiredTables = ['profiles', 'medical_tests', 'test_results', 'health_metrics', 'notifications', 'subscriptions'];
    
    for (const table of requiredTables) {
      try {
        const { error } = await supabase
          .from(table as any)
          .select('count')
          .limit(1);

        if (error && error.code === 'PGRST116') {
          results.push({
            step: `إنشاء جدول ${table}`,
            success: false,
            message: `الجدول ${table} مفقود - يتطلب إصلاح يدوي`,
            suggestion: 'اطبق ملف setup_database.sql في Supabase Dashboard'
          });
        } else {
          results.push({
            step: `فحص جدول ${table}`,
            success: true,
            message: `الجدول ${table} موجود`
          });
        }
      } catch (tableError) {
        results.push({
          step: `فحص جدول ${table}`,
          success: false,
          message: `خطأ في الجدول ${table}: ${tableError}`,
          suggestion: 'تحقق من إعدادات قاعدة البيانات'
        });
      }
    }

    // 2. اختبار الاتصال النهائي
    try {
      const { data, error } = await supabase
        .from('profiles')
        .select('count')
        .limit(1);

      if (error) {
        results.push({
          step: 'اختبار الاتصال النهائي',
          success: false,
          message: `فشل الاتصال: ${error.message}`,
          suggestion: 'تحقق من إعدادات Supabase'
        });
      } else {
        results.push({
          step: 'اختبار الاتصال النهائي',
          success: true,
          message: 'تم الاتصال بنجاح'
        });
      }
    } catch (finalError) {
      results.push({
        step: 'اختبار الاتصال النهائي',
        success: false,
        message: `خطأ في الاتصال: ${finalError}`,
        suggestion: 'تحقق من إعدادات Supabase'
      });
    }

  } catch (error) {
    results.push({
      step: 'خطأ في الإصلاح التلقائي',
      success: false,
      message: `فشل الإصلاح التلقائي: ${error}`,
      suggestion: 'حاول الإصلاح اليدوي'
    });
  }

  return results;
};

// إنشاء تقرير تشخيص مفصل
export const generateDiagnosisReport = (results: DiagnosisResult[]): string => {
  let report = '📊 تقرير تشخيص قاعدة البيانات\n\n';
  
  const successfulSteps = results.filter(r => r.success).length;
  const totalSteps = results.length;
  
  report += `✅ الخطوات الناجحة: ${successfulSteps}/${totalSteps}\n\n`;
  
  results.forEach(result => {
    const status = result.success ? '✅' : '❌';
    report += `${status} ${result.step}\n`;
    report += `   ${result.message}\n`;
    if (result.suggestion) {
      report += `   💡 اقتراح: ${result.suggestion}\n`;
    }
    report += '\n';
  });
  
  if (successfulSteps === totalSteps) {
    report += '🎉 جميع الاختبارات نجحت! قاعدة البيانات تعمل بشكل مثالي.\n';
  } else {
    report += '⚠️ هناك مشاكل تحتاج إلى إصلاح. راجع الاقتراحات أعلاه.\n';
  }
  
  return report;
};
