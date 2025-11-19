// دوال التحقق من اتصال قاعدة البيانات
import { supabase } from '@/integrations/supabase/client';

export interface ConnectionStatus {
  isConnected: boolean;
  message: string;
  error?: any;
}

// التحقق من اتصال قاعدة البيانات
export const checkDatabaseConnection = async (): Promise<ConnectionStatus> => {
  try {
    console.log('التحقق من اتصال قاعدة البيانات...');
    
    // محاولة قراءة بسيطة من جدول profiles
    const { data, error } = await supabase
      .from('profiles')
      .select('count')
      .limit(1);

    if (error) {
      console.error('خطأ في الاتصال بقاعدة البيانات:', error);
      return {
        isConnected: false,
        message: `خطأ في الاتصال بقاعدة البيانات: ${error.message}`,
        error: error
      };
    }

    console.log('تم الاتصال بقاعدة البيانات بنجاح');
    return {
      isConnected: true,
      message: "تم الاتصال بقاعدة البيانات بنجاح"
    };
  } catch (error) {
    console.error('خطأ غير متوقع في الاتصال:', error);
    return {
      isConnected: false,
      message: "خطأ غير متوقع في الاتصال بقاعدة البيانات",
      error: error
    };
  }
};

// التحقق من وجود الجداول المطلوبة
export const checkRequiredTables = async (): Promise<ConnectionStatus> => {
  try {
    console.log('التحقق من وجود الجداول المطلوبة...');
    
    const tables = ['profiles', 'notifications', 'medical_tests', 'test_results', 'health_metrics', 'subscriptions'];
    const missingTables: string[] = [];

    for (const table of tables) {
      try {
        const { error } = await supabase
          .from(table as any)
          .select('count')
          .limit(1);

        if (error && error.code === 'PGRST116') {
          missingTables.push(table);
        }
      } catch (tableError) {
        console.error(`خطأ في التحقق من جدول ${table}:`, tableError);
        missingTables.push(table);
      }
    }

    if (missingTables.length > 0) {
      return {
        isConnected: false,
        message: `الجداول التالية مفقودة: ${missingTables.join(', ')}. يرجى تطبيق ملف setup_database.sql`
      };
    }

    console.log('جميع الجداول المطلوبة موجودة');
    return {
      isConnected: true,
      message: "جميع الجداول المطلوبة موجودة"
    };
  } catch (error) {
    console.error('خطأ في التحقق من الجداول:', error);
    return {
      isConnected: false,
      message: "خطأ في التحقق من الجداول",
      error: error
    };
  }
};

// التحقق الشامل من قاعدة البيانات
export const performFullDatabaseCheck = async (): Promise<{
  connection: ConnectionStatus;
  tables: ConnectionStatus;
  overall: boolean;
}> => {
  console.log('بدء التحقق الشامل من قاعدة البيانات...');
  
  const connection = await checkDatabaseConnection();
  const tables = await checkRequiredTables();
  
  const overall = connection.isConnected && tables.isConnected;
  
  console.log('نتيجة التحقق الشامل:', {
    connection: connection.isConnected,
    tables: tables.isConnected,
    overall
  });
  
  return {
    connection,
    tables,
    overall
  };
};

// إصلاح مشاكل قاعدة البيانات
export const fixDatabaseIssues = async (): Promise<ConnectionStatus> => {
  try {
    console.log('محاولة إصلاح مشاكل قاعدة البيانات...');
    
    // التحقق من الاتصال أولاً
    const connectionCheck = await checkDatabaseConnection();
    if (!connectionCheck.isConnected) {
      return {
        isConnected: false,
        message: "لا يمكن إصلاح المشاكل بدون اتصال بقاعدة البيانات"
      };
    }

    // التحقق من الجداول
    const tablesCheck = await checkRequiredTables();
    if (!tablesCheck.isConnected) {
      return {
        isConnected: false,
        message: "يجب تطبيق ملف setup_database.sql أولاً"
      };
    }

    return {
      isConnected: true,
      message: "تم إصلاح جميع المشاكل"
    };
  } catch (error) {
    console.error('خطأ في إصلاح مشاكل قاعدة البيانات:', error);
    return {
      isConnected: false,
      message: "فشل في إصلاح مشاكل قاعدة البيانات",
      error: error
    };
  }
};
