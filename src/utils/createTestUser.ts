// إنشاء حساب تجريبي كامل مع ربطه بجميع ميزات البرنامج
import { supabase } from '@/integrations/supabase/client';

export interface TestUserData {
  email: string;
  password: string;
  fullName: string;
  phone: string;
  dateOfBirth: string;
  gender: 'male' | 'female' | 'other';
  medicalHistory: string;
  emergencyContact: {
    name: string;
    phone: string;
  };
}

export const createCompleteTestUser = async (): Promise<{
  success: boolean;
  user?: any;
  profile?: any;
  error?: string;
}> => {
  try {
    console.log('🚀 بدء إنشاء حساب تجريبي كامل...');

    // بيانات المستخدم التجريبي
    const testUserData: TestUserData = {
      email: 'test.user@sihti-shifa.com',
      password: 'TestUser123!',
      fullName: 'أحمد محمد علي',
      phone: '+966501234567',
      dateOfBirth: '1990-05-15',
      gender: 'male',
      medicalHistory: 'لا توجد أمراض مزمنة معروفة',
      emergencyContact: {
        name: 'فاطمة محمد علي',
        phone: '+966501234568'
      }
    };

    // 1. التحقق من وجود المستخدم مسبقاً
    console.log('🔍 التحقق من وجود المستخدم...');
    const { data: existingUser } = await supabase
      .from('profiles')
      .select('id, email')
      .eq('email', testUserData.email)
      .single();

    if (existingUser) {
      console.log('⚠️ المستخدم موجود مسبقاً، سيتم حذفه وإنشاء حساب جديد');
      // حذف المستخدم الموجود
      await supabase.auth.admin.deleteUser(existingUser.id);
    }

    // 2. إنشاء حساب في Supabase Auth
    console.log('👤 إنشاء حساب في Supabase Auth...');
    const { data: authData, error: authError } = await supabase.auth.signUp({
      email: testUserData.email,
      password: testUserData.password,
      options: {
        data: {
          full_name: testUserData.fullName,
          phone: testUserData.phone
        }
      }
    });

    if (authError) {
      console.error('❌ خطأ في إنشاء الحساب:', authError);
      return {
        success: false,
        error: `خطأ في إنشاء الحساب: ${authError.message}`
      };
    }

    if (!authData.user) {
      return {
        success: false,
        error: 'لم يتم إنشاء المستخدم'
      };
    }

    console.log('✅ تم إنشاء الحساب:', authData.user.id);

    // 3. إنشاء الملف الشخصي الكامل
    console.log('📝 إنشاء الملف الشخصي الكامل...');
    const { data: profileData, error: profileError } = await supabase
      .from('profiles')
      .insert({
        id: authData.user.id,
        email: testUserData.email,
        full_name: testUserData.fullName,
        phone: testUserData.phone,
        date_of_birth: testUserData.dateOfBirth,
        gender: testUserData.gender,
        medical_history: testUserData.medicalHistory,
        emergency_contact_name: testUserData.emergencyContact.name,
        emergency_contact_phone: testUserData.emergencyContact.phone,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      })
      .select()
      .single();

    if (profileError) {
      console.error('❌ خطأ في إنشاء الملف الشخصي:', profileError);
      return {
        success: false,
        error: `خطأ في إنشاء الملف الشخصي: ${profileError.message}`
      };
    }

    console.log('✅ تم إنشاء الملف الشخصي:', profileData);

    // 4. إنشاء إشعارات ترحيب
    console.log('🔔 إنشاء إشعارات الترحيب...');
    const welcomeNotifications = [
      {
        user_id: authData.user.id,
        title: 'مرحباً بك في منصة صحتي شفاء',
        message: `أهلاً وسهلاً ${testUserData.fullName}! نحن سعداء لانضمامك إلينا. استكشف الميزات المتاحة وابدأ رحلتك الصحية.`,
        type: 'success',
        action_url: '/dashboard'
      },
      {
        user_id: authData.user.id,
        title: 'دليل الاستخدام',
        message: 'تعرف على كيفية استخدام المنصة من خلال دليل الاستخدام التفاعلي.',
        type: 'info',
        action_url: '/guide'
      },
      {
        user_id: authData.user.id,
        title: 'أمان البيانات',
        message: 'بياناتك الطبية محمية بأعلى معايير الأمان. يمكنك الوثوق بنا في حماية خصوصيتك.',
        type: 'info',
        action_url: '/privacy'
      }
    ];

    for (const notification of welcomeNotifications) {
      await supabase
        .from('notifications')
        .insert(notification);
    }

    console.log('✅ تم إنشاء إشعارات الترحيب');

    // 5. إنشاء اشتراك تجريبي
    console.log('💳 إنشاء اشتراك تجريبي...');
    const { data: subscriptionData, error: subscriptionError } = await supabase
      .from('subscriptions')
      .insert({
        user_id: authData.user.id,
        plan_name: 'الخطة التجريبية',
        plan_type: 'premium',
        status: 'active',
        start_date: new Date().toISOString(),
        end_date: new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toISOString(), // 30 يوم
        price: 0,
        payment_method: 'trial',
        auto_renew: false,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      })
      .select()
      .single();

    if (subscriptionError) {
      console.error('❌ خطأ في إنشاء الاشتراك:', subscriptionError);
    } else {
      console.log('✅ تم إنشاء الاشتراك التجريبي');
    }

    // 6. إنشاء بيانات تجريبية للفحوصات
    console.log('🧪 إنشاء بيانات تجريبية للفحوصات...');
    const testTests = [
      {
        user_id: authData.user.id,
        test_name: 'فحص الدم الشامل',
        test_type: 'blood_test',
        test_category: 'مختبري',
        description: 'فحص شامل لمكونات الدم',
        status: 'completed',
        scheduled_date: new Date(Date.now() - 7 * 24 * 60 * 60 * 1000).toISOString(),
        completed_date: new Date(Date.now() - 6 * 24 * 60 * 60 * 1000).toISOString(),
        lab_name: 'مختبر الصحة المتقدم',
        lab_address: 'الجمهورية العراقية ,الديوانية',
        cost: 150,
        payment_status: 'paid'
      },
      {
        user_id: authData.user.id,
        test_name: 'فحص السكر',
        test_type: 'glucose_test',
        test_category: 'مختبري',
        description: 'فحص مستوى السكر في الدم',
        status: 'pending',
        scheduled_date: new Date(Date.now() + 3 * 24 * 60 * 60 * 1000).toISOString(),
        lab_name: 'مختبر الصحة المتقدم',
        lab_address: 'الجمهورية العراقية ,الديوانية ',
        cost: 50,
        payment_status: 'pending'
      }
    ];

    for (const test of testTests) {
      const { data: testData, error: testError } = await supabase
        .from('medical_tests')
        .insert({
          ...test,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
        })
        .select()
        .single();

      if (testError) {
        console.error('❌ خطأ في إنشاء الفحص:', testError);
      } else {
        console.log('✅ تم إنشاء الفحص:', testData.test_name);
      }
    }

    // 7. إنشاء نتائج فحص تجريبية
    console.log('📊 إنشاء نتائج فحص تجريبية...');
    const { data: completedTest } = await supabase
      .from('medical_tests')
      .select('id')
      .eq('user_id', authData.user.id)
      .eq('status', 'completed')
      .single();

    if (completedTest) {
      const { data: resultData, error: resultError } = await supabase
        .from('test_results')
        .insert({
          test_id: completedTest.id,
          user_id: authData.user.id,
          result_data: {
            hemoglobin: 14.2,
            white_blood_cells: 7500,
            platelets: 250000,
            glucose: 95,
            cholesterol: 180
          },
          ai_analysis: {
            overall_health: 'جيد',
            recommendations: [
              'متابعة النظام الغذائي الحالي',
              'ممارسة الرياضة بانتظام',
              'فحص دوري كل 6 أشهر'
            ],
            risk_factors: []
          },
          recommendations: [
            'متابعة النظام الغذائي الحالي',
            'ممارسة الرياضة بانتظام',
            'فحص دوري كل 6 أشهر'
          ],
          health_score: 85,
          risk_level: 'low',
          doctor_notes: 'النتائج طبيعية، لا توجد مؤشرات على وجود مشاكل صحية',
          is_confidential: true,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
        })
        .select()
        .single();

      if (resultError) {
        console.error('❌ خطأ في إنشاء النتائج:', resultError);
      } else {
        console.log('✅ تم إنشاء نتائج الفحص');
      }
    }

    // 8. إنشاء مؤشرات صحية تجريبية
    console.log('📈 إنشاء مؤشرات صحية تجريبية...');
    const healthMetrics = [
      {
        user_id: authData.user.id,
        metric_name: 'الوزن',
        metric_value: 75.5,
        metric_unit: 'كيلوغرام',
        measurement_date: new Date().toISOString(),
        source: 'manual'
      },
      {
        user_id: authData.user.id,
        metric_name: 'الطول',
        metric_value: 175,
        metric_unit: 'سنتيمتر',
        measurement_date: new Date().toISOString(),
        source: 'manual'
      },
      {
        user_id: authData.user.id,
        metric_name: 'ضغط الدم',
        metric_value: 120,
        metric_unit: 'ملم زئبق',
        measurement_date: new Date().toISOString(),
        source: 'device'
      }
    ];

    for (const metric of healthMetrics) {
      await supabase
        .from('health_metrics')
        .insert({
          ...metric,
          created_at: new Date().toISOString(),
        });
    }

    console.log('✅ تم إنشاء المؤشرات الصحية');

    // 9. إنشاء إشعارات إضافية
    console.log('🔔 إنشاء إشعارات إضافية...');
    const additionalNotifications = [
      {
        user_id: authData.user.id,
        title: 'نتائج فحصك جاهزة',
        message: 'تم إكمال تحليل فحص الدم الشامل. يمكنك مراجعة النتائج الآن.',
        type: 'success',
        action_url: '/results'
      },
      {
        user_id: authData.user.id,
        title: 'موعد فحص قادم',
        message: 'لديك موعد فحص السكر خلال 3 أيام. لا تنسى الصيام لمدة 8 ساعات.',
        type: 'warning',
        action_url: '/scheduled-tests'
      }
    ];

    for (const notification of additionalNotifications) {
      await supabase
        .from('notifications')
        .insert(notification);
    }

    console.log('✅ تم إنشاء الإشعارات الإضافية');

    console.log('🎉 تم إنشاء الحساب التجريبي الكامل بنجاح!');
    
    return {
      success: true,
      user: authData.user,
      profile: profileData
    };

  } catch (error) {
    console.error('❌ خطأ في إنشاء الحساب التجريبي:', error);
    return {
      success: false,
      error: `خطأ غير متوقع: ${error}`
    };
  }
};

// دالة تسجيل الدخول بالحساب التجريبي
export const loginWithTestUser = async (): Promise<{
  success: boolean;
  user?: any;
  error?: string;
}> => {
  try {
    console.log('🔐 تسجيل الدخول بالحساب التجريبي...');
    
    const { data, error } = await supabase.auth.signInWithPassword({
      email: 'test.user@sihti-shifa.com',
      password: 'TestUser123!'
    });

    if (error) {
      console.error('❌ خطأ في تسجيل الدخول:', error);
      return {
        success: false,
        error: `خطأ في تسجيل الدخول: ${error.message}`
      };
    }

    console.log('✅ تم تسجيل الدخول بنجاح');
    return {
      success: true,
      user: data.user
    };

  } catch (error) {
    console.error('❌ خطأ غير متوقع في تسجيل الدخول:', error);
    return {
      success: false,
      error: `خطأ غير متوقع: ${error}`
    };
  }
};

// دالة حذف الحساب التجريبي
export const deleteTestUser = async (): Promise<{
  success: boolean;
  message?: string;
  error?: string;
}> => {
  try {
    console.log('🗑️ حذف الحساب التجريبي...');
    
    // البحث عن المستخدم
    const { data: profile } = await supabase
      .from('profiles')
      .select('id')
      .eq('email', 'test.user@sihti-shifa.com')
      .single();

    if (profile) {
      // حذف جميع البيانات المرتبطة
      await supabase.from('notifications').delete().eq('user_id', profile.id);
      await supabase.from('health_metrics').delete().eq('user_id', profile.id);
      await supabase.from('test_results').delete().eq('user_id', profile.id);
      await supabase.from('medical_tests').delete().eq('user_id', profile.id);
      await supabase.from('subscriptions').delete().eq('user_id', profile.id);
      await supabase.from('profiles').delete().eq('id', profile.id);
      
      console.log('✅ تم حذف جميع البيانات المرتبطة');
    }

    return {
      success: true,
      message: 'تم حذف الحساب التجريبي بنجاح'
    };

  } catch (error) {
    console.error('❌ خطأ في حذف الحساب التجريبي:', error);
    return {
      success: false,
      error: `خطأ في الحذف: ${error}`
    };
  }
};
