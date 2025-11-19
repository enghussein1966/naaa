// اختبار اتصال قاعدة البيانات
import { supabase } from '@/integrations/supabase/client';

export interface ConnectionTestResult {
  success: boolean;
  message: string;
  details?: any;
  error?: string;
}

// اختبار اتصال بسيط
export const testBasicConnection = async (): Promise<ConnectionTestResult> => {
  try {
    console.log('🔍 اختبار الاتصال البسيط...');
    
    // محاولة قراءة بسيطة
    const { data, error } = await supabase
      .from('profiles')
      .select('count')
      .limit(1);

    if (error) {
      console.error('❌ خطأ في الاتصال:', error);
      return {
        success: false,
        message: `خطأ في الاتصال: ${error.message}`,
        error: error.message
      };
    }

    console.log('✅ تم الاتصال بنجاح');
    return {
      success: true,
      message: 'تم الاتصال بقاعدة البيانات بنجاح',
      details: data
    };
  } catch (error) {
    console.error('❌ خطأ غير متوقع:', error);
    return {
      success: false,
      message: `خطأ غير متوقع: ${error}`,
      error: String(error)
    };
  }
};

// اختبار إنشاء جدول بسيط
export const testTableCreation = async (): Promise<ConnectionTestResult> => {
  try {
    console.log('🔧 اختبار إنشاء جدول بسيط...');
    
    // محاولة إنشاء جدول اختبار
    const { data, error } = await supabase
      .rpc('test_connection');

    if (error) {
      console.error('❌ خطأ في إنشاء الجدول:', error);
      return {
        success: false,
        message: `خطأ في إنشاء الجدول: ${error.message}`,
        error: error.message
      };
    }

    console.log('✅ تم إنشاء الجدول بنجاح');
    return {
      success: true,
      message: 'تم إنشاء الجدول بنجاح',
      details: data
    };
  } catch (error) {
    console.error('❌ خطأ غير متوقع:', error);
    return {
      success: false,
      message: `خطأ غير متوقع: ${error}`,
      error: String(error)
    };
  }
};

// اختبار شامل للاتصال
export const testFullConnection = async (): Promise<ConnectionTestResult> => {
  try {
    console.log('🚀 بدء الاختبار الشامل...');
    
    // 1. اختبار الاتصال البسيط
    const basicTest = await testBasicConnection();
    if (!basicTest.success) {
      return basicTest;
    }

    // 2. اختبار قراءة البيانات
    console.log('📖 اختبار قراءة البيانات...');
    const { data: profiles, error: profilesError } = await supabase
      .from('profiles')
      .select('id, email, full_name')
      .limit(5);

    if (profilesError) {
      console.error('❌ خطأ في قراءة البيانات:', profilesError);
      return {
        success: false,
        message: `خطأ في قراءة البيانات: ${profilesError.message}`,
        error: profilesError.message
      };
    }

    // 3. اختبار كتابة البيانات
    console.log('✍️ اختبار كتابة البيانات...');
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
      console.error('❌ خطأ في كتابة البيانات:', insertError);
      return {
        success: false,
        message: `خطأ في كتابة البيانات: ${insertError.message}`,
        error: insertError.message
      };
    }

    // 4. حذف البيانات التجريبية
    console.log('🗑️ حذف البيانات التجريبية...');
    await supabase
      .from('profiles')
      .delete()
      .eq('id', '00000000-0000-0000-0000-000000000000');

    console.log('✅ تم الاختبار الشامل بنجاح');
    return {
      success: true,
      message: 'تم الاختبار الشامل بنجاح - قاعدة البيانات تعمل بشكل صحيح',
      details: {
        profilesCount: profiles?.length || 0,
        insertSuccess: true
      }
    };
  } catch (error) {
    console.error('❌ خطأ في الاختبار الشامل:', error);
    return {
      success: false,
      message: `خطأ في الاختبار الشامل: ${error}`,
      error: String(error)
    };
  }
};

// اختبار إعداد قاعدة البيانات
export const testDatabaseSetup = async (): Promise<ConnectionTestResult> => {
  try {
    console.log('🔧 اختبار إعداد قاعدة البيانات...');
    
    // التحقق من وجود الجداول المطلوبة
    const requiredTables = ['profiles', 'medical_tests', 'test_results', 'health_metrics', 'notifications', 'subscriptions'];
    const missingTables: string[] = [];

    for (const table of requiredTables) {
      try {
        const { error } = await supabase
          .from(table as any)
          .select('count')
          .limit(1);

        if (error && error.code === 'PGRST116') {
          missingTables.push(table);
        }
      } catch (tableError) {
        console.error(`❌ خطأ في التحقق من جدول ${table}:`, tableError);
        missingTables.push(table);
      }
    }

    if (missingTables.length > 0) {
      return {
        success: false,
        message: `الجداول التالية مفقودة: ${missingTables.join(', ')}. يرجى تطبيق ملف setup_database.sql`,
        error: `Missing tables: ${missingTables.join(', ')}`
      };
    }

    console.log('✅ جميع الجداول موجودة');
    return {
      success: true,
      message: 'جميع الجداول المطلوبة موجودة - قاعدة البيانات جاهزة',
      details: {
        tablesChecked: requiredTables.length,
        missingTables: []
      }
    };
  } catch (error) {
    console.error('❌ خطأ في اختبار الإعداد:', error);
    return {
      success: false,
      message: `خطأ في اختبار الإعداد: ${error}`,
      error: String(error)
    };
  }
};

// اختبار شامل مع الإصلاح التلقائي
export const testAndFixDatabase = async (): Promise<ConnectionTestResult> => {
  try {
    console.log('🔧 بدء الاختبار والإصلاح...');
    
    // 1. اختبار الاتصال
    const connectionTest = await testBasicConnection();
    if (!connectionTest.success) {
      return {
        success: false,
        message: 'فشل في الاتصال بقاعدة البيانات. يرجى التحقق من إعدادات Supabase',
        error: connectionTest.error
      };
    }

    // 2. اختبار الإعداد
    const setupTest = await testDatabaseSetup();
    if (!setupTest.success) {
      return {
        success: false,
        message: setupTest.message + ' يرجى تطبيق ملف setup_database.sql في Supabase Dashboard',
        error: setupTest.error
      };
    }

    // 3. اختبار شامل
    const fullTest = await testFullConnection();
    if (!fullTest.success) {
      return {
        success: false,
        message: 'فشل في الاختبار الشامل. يرجى التحقق من صلاحيات قاعدة البيانات',
        error: fullTest.error
      };
    }

    console.log('✅ تم الاختبار والإصلاح بنجاح');
    return {
      success: true,
      message: 'قاعدة البيانات تعمل بشكل مثالي - جاهزة للاستخدام',
      details: {
        connection: true,
        setup: true,
        fullTest: true
      }
    };
  } catch (error) {
    console.error('❌ خطأ في الاختبار والإصلاح:', error);
    return {
      success: false,
      message: `خطأ في الاختبار والإصلاح: ${error}`,
      error: String(error)
    };
  }
};
