// ملف اختبار نظام المصادقة
import { supabase } from '@/integrations/supabase/client';

export const testAuthSystem = async () => {
  console.log('🧪 بدء اختبار نظام المصادقة...');

  try {
    // 1. اختبار الاتصال بـ Supabase
    console.log('1️⃣ اختبار الاتصال بـ Supabase...');
    const { data: connectionTest, error: connectionError } = await supabase
      .from('profiles')
      .select('count')
      .limit(1);

    if (connectionError) {
      console.error('❌ فشل الاتصال:', connectionError);
      return false;
    }
    console.log('✅ الاتصال ناجح');

    // 2. اختبار إنشاء ملف شخصي تجريبي
    console.log('2️⃣ اختبار إنشاء ملف شخصي...');
    const testUserId = 'test-user-' + Date.now();
    const { data: profileData, error: profileError } = await supabase
      .from('profiles')
      .insert({
        id: testUserId,
        email: 'test@example.com',
        full_name: 'مستخدم تجريبي',
        phone: '+966501234567',
        gender: 'male',
        created_at: new Date().toISOString()
      })
      .select();

    if (profileError) {
      console.error('❌ فشل إنشاء الملف الشخصي:', profileError);
      return false;
    }
    console.log('✅ تم إنشاء الملف الشخصي:', profileData);

    // 3. اختبار قراءة الملف الشخصي
    console.log('3️⃣ اختبار قراءة الملف الشخصي...');
    const { data: readProfile, error: readError } = await supabase
      .from('profiles')
      .select('*')
      .eq('id', testUserId)
      .single();

    if (readError) {
      console.error('❌ فشل قراءة الملف الشخصي:', readError);
      return false;
    }
    console.log('✅ تم قراءة الملف الشخصي:', readProfile);

    // 4. اختبار إنشاء إشعار
    console.log('4️⃣ اختبار إنشاء إشعار...');
    const { data: notificationData, error: notificationError } = await supabase
      .from('notifications')
      .insert({
        user_id: testUserId,
        title: 'اختبار النظام',
        message: 'هذا إشعار تجريبي لاختبار النظام',
        type: 'info'
      })
      .select();

    if (notificationError) {
      console.error('❌ فشل إنشاء الإشعار:', notificationError);
      return false;
    }
    console.log('✅ تم إنشاء الإشعار:', notificationData);

    // 5. تنظيف البيانات التجريبية
    console.log('5️⃣ تنظيف البيانات التجريبية...');
    await supabase.from('notifications').delete().eq('user_id', testUserId);
    await supabase.from('profiles').delete().eq('id', testUserId);
    console.log('✅ تم تنظيف البيانات التجريبية');

    console.log('🎉 جميع الاختبارات نجحت! النظام جاهز للاستخدام');
    return true;

  } catch (error) {
    console.error('❌ خطأ في اختبار النظام:', error);
    return false;
  }
};

// دالة اختبار تسجيل الدخول
export const testLogin = async (email: string, password: string) => {
  console.log('🔐 اختبار تسجيل الدخول...');
  
  try {
    const { data, error } = await supabase.auth.signInWithPassword({
      email,
      password,
    });

    if (error) {
      console.error('❌ فشل تسجيل الدخول:', error.message);
      return { success: false, error: error.message };
    }

    console.log('✅ تسجيل الدخول ناجح:', data.user?.email);
    return { success: true, user: data.user };
  } catch (error) {
    console.error('❌ خطأ غير متوقع:', error);
    return { success: false, error: 'خطأ غير متوقع' };
  }
};

// دالة اختبار إنشاء حساب جديد
export const testSignup = async (email: string, password: string, fullName: string) => {
  console.log('📝 اختبار إنشاء حساب جديد...');
  
  try {
    // التحقق من وجود المستخدم أولاً
    const { data: existingUser } = await supabase
      .from('profiles')
      .select('id, email')
      .eq('email', email)
      .single();

    if (existingUser) {
      console.log('❌ المستخدم موجود مسبقاً:', email);
      return { success: false, error: 'المستخدم موجود مسبقاً' };
    }

    const { data, error } = await supabase.auth.signUp({
      email,
      password,
      options: {
        data: {
          full_name: fullName,
        }
      }
    });

    if (error) {
      console.error('❌ فشل إنشاء الحساب:', error.message);
      return { success: false, error: error.message };
    }

    if (data.user) {
      // إنشاء الملف الشخصي
      const { data: profileData, error: profileError } = await supabase
        .from('profiles')
        .insert({
          id: data.user.id,
          email: data.user.email,
          full_name: fullName,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
        })
        .select()
        .single();

      if (profileError) {
        console.error('❌ فشل في إنشاء الملف الشخصي:', profileError);
        return { success: false, error: 'فشل في إنشاء الملف الشخصي' };
      }

      console.log('✅ تم إنشاء الحساب والملف الشخصي:', data.user.email);
      return { success: true, user: data.user, profile: profileData };
    }

    return { success: false, error: 'لم يتم إنشاء المستخدم' };
  } catch (error) {
    console.error('❌ خطأ غير متوقع:', error);
    return { success: false, error: 'خطأ غير متوقع' };
  }
};

// دالة اختبار تسجيل الخروج
export const testSignOut = async () => {
  console.log('🚪 اختبار تسجيل الخروج...');
  
  try {
    const { error } = await supabase.auth.signOut();
    
    if (error) {
      console.error('❌ فشل تسجيل الخروج:', error.message);
      return { success: false, error: error.message };
    }

    console.log('✅ تسجيل الخروج ناجح');
    return { success: true };
  } catch (error) {
    console.error('❌ خطأ غير متوقع:', error);
    return { success: false, error: 'خطأ غير متوقع' };
  }
};
