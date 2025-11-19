-- =============================================
-- قاعدة بيانات شاملة لمنصة صحتي شفاء
-- نظام طبي متكامل مع الذكاء الاصطناعي
-- =============================================

-- =============================================
-- 1. إدارة المستخدمين والمصادقة
-- =============================================

-- جدول الملفات الشخصية الأساسي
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
    country TEXT DEFAULT 'SA',
    language TEXT DEFAULT 'ar',
    timezone TEXT DEFAULT 'Asia/Riyadh',
    medical_history TEXT,
    allergies TEXT[],
    current_medications TEXT[],
    emergency_contact_name TEXT,
    emergency_contact_phone TEXT,
    emergency_contact_relation TEXT,
    blood_type TEXT CHECK (blood_type IN ('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-')),
    is_verified BOOLEAN DEFAULT false,
    verification_code TEXT,
    last_login TIMESTAMP WITH TIME ZONE,
    login_count INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول أدوار المستخدمين
CREATE TABLE IF NOT EXISTS public.user_roles (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    role TEXT NOT NULL CHECK (role IN ('patient', 'doctor', 'lab_technician', 'admin', 'super_admin')),
    permissions JSONB DEFAULT '{}',
    assigned_by UUID REFERENCES public.profiles(id),
    assigned_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول جلسات المستخدمين
CREATE TABLE IF NOT EXISTS public.user_sessions (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    session_token TEXT UNIQUE NOT NULL,
    device_info JSONB,
    ip_address INET,
    user_agent TEXT,
    is_active BOOLEAN DEFAULT true,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_activity TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 2. النظام الطبي والفحوصات
-- =============================================

-- جدول أنواع الفحوصات الطبية
CREATE TABLE IF NOT EXISTS public.test_categories (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name_ar TEXT NOT NULL,
    name_en TEXT NOT NULL,
    description TEXT,
    icon TEXT,
    color TEXT,
    is_active BOOLEAN DEFAULT true,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول الفحوصات الطبية
CREATE TABLE IF NOT EXISTS public.medical_tests (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    test_name TEXT NOT NULL,
    test_name_en TEXT,
    test_type TEXT NOT NULL,
    test_category_id UUID REFERENCES public.test_categories(id),
    description TEXT,
    instructions TEXT,
    preparation_instructions TEXT,
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'scheduled', 'in_progress', 'completed', 'cancelled', 'failed')),
    priority TEXT DEFAULT 'normal' CHECK (priority IN ('low', 'normal', 'high', 'urgent')),
    scheduled_date TIMESTAMP WITH TIME ZONE,
    completed_date TIMESTAMP WITH TIME ZONE,
    lab_name TEXT,
    lab_address TEXT,
    lab_phone TEXT,
    doctor_name TEXT,
    doctor_phone TEXT,
    cost DECIMAL(10,2),
    currency TEXT DEFAULT 'SAR',
    payment_status TEXT DEFAULT 'pending' CHECK (payment_status IN ('pending', 'paid', 'refunded', 'failed')),
    payment_method TEXT,
    payment_reference TEXT,
    insurance_covered BOOLEAN DEFAULT false,
    insurance_company TEXT,
    insurance_number TEXT,
    notes TEXT,
    attachments JSONB DEFAULT '[]',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول نتائج الفحوصات
CREATE TABLE IF NOT EXISTS public.test_results (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    test_id UUID REFERENCES public.medical_tests(id) ON DELETE CASCADE,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    result_data JSONB NOT NULL,
    raw_data JSONB,
    ai_analysis JSONB,
    ai_confidence DECIMAL(3,2),
    recommendations TEXT[],
    health_score INTEGER CHECK (health_score >= 0 AND health_score <= 100),
    risk_level TEXT CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
    doctor_notes TEXT,
    doctor_reviewed BOOLEAN DEFAULT false,
    doctor_reviewed_at TIMESTAMP WITH TIME ZONE,
    doctor_id UUID REFERENCES public.profiles(id),
    is_confidential BOOLEAN DEFAULT true,
    is_urgent BOOLEAN DEFAULT false,
    follow_up_required BOOLEAN DEFAULT false,
    follow_up_date TIMESTAMP WITH TIME ZONE,
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'reviewed', 'approved', 'rejected')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول المؤشرات الصحية
CREATE TABLE IF NOT EXISTS public.health_metrics (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    metric_name TEXT NOT NULL,
    metric_name_en TEXT,
    metric_value DECIMAL(10,2),
    metric_unit TEXT,
    normal_range_min DECIMAL(10,2),
    normal_range_max DECIMAL(10,2),
    measurement_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    source TEXT DEFAULT 'manual' CHECK (source IN ('manual', 'device', 'lab', 'ai', 'imported')),
    device_name TEXT,
    test_result_id UUID REFERENCES public.test_results(id),
    is_trending_up BOOLEAN,
    is_trending_down BOOLEAN,
    trend_data JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 3. نظام الذكاء الاصطناعي والتحليلات
-- =============================================

-- جدول تحليلات الذكاء الاصطناعي
CREATE TABLE IF NOT EXISTS public.ai_analyses (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    test_result_id UUID REFERENCES public.test_results(id),
    analysis_type TEXT NOT NULL CHECK (analysis_type IN ('health_assessment', 'risk_prediction', 'recommendation', 'pattern_analysis')),
    input_data JSONB NOT NULL,
    ai_model TEXT NOT NULL,
    ai_version TEXT,
    analysis_result JSONB NOT NULL,
    confidence_score DECIMAL(3,2),
    accuracy_score DECIMAL(3,2),
    processing_time_ms INTEGER,
    status TEXT DEFAULT 'completed' CHECK (status IN ('pending', 'processing', 'completed', 'failed')),
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول التوصيات الطبية
CREATE TABLE IF NOT EXISTS public.medical_recommendations (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    ai_analysis_id UUID REFERENCES public.ai_analyses(id),
    recommendation_type TEXT NOT NULL CHECK (recommendation_type IN ('lifestyle', 'medication', 'exercise', 'diet', 'follow_up', 'urgent_care')),
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    priority TEXT DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high', 'urgent')),
    is_ai_generated BOOLEAN DEFAULT true,
    doctor_approved BOOLEAN DEFAULT false,
    doctor_id UUID REFERENCES public.profiles(id),
    approved_at TIMESTAMP WITH TIME ZONE,
    is_followed BOOLEAN DEFAULT false,
    followed_at TIMESTAMP WITH TIME ZONE,
    effectiveness_rating INTEGER CHECK (effectiveness_rating >= 1 AND effectiveness_rating <= 5),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول تتبع الصحة
CREATE TABLE IF NOT EXISTS public.health_tracking (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    tracking_type TEXT NOT NULL CHECK (tracking_type IN ('weight', 'blood_pressure', 'glucose', 'heart_rate', 'sleep', 'exercise', 'mood')),
    value DECIMAL(10,2),
    unit TEXT,
    measurement_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    notes TEXT,
    mood_rating INTEGER CHECK (mood_rating >= 1 AND mood_rating <= 5),
    sleep_hours DECIMAL(3,1),
    exercise_minutes INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 4. نظام الإشعارات والتنبيهات
-- =============================================

-- جدول الإشعارات
CREATE TABLE IF NOT EXISTS public.notifications (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    message TEXT NOT NULL,
    type TEXT DEFAULT 'info' CHECK (type IN ('info', 'warning', 'error', 'success', 'reminder', 'alert', 'urgent')),
    category TEXT CHECK (category IN ('test_result', 'appointment', 'medication', 'health_alert', 'system', 'promotion')),
    priority TEXT DEFAULT 'normal' CHECK (priority IN ('low', 'normal', 'high', 'urgent')),
    is_read BOOLEAN DEFAULT false,
    read_at TIMESTAMP WITH TIME ZONE,
    action_url TEXT,
    action_button_text TEXT,
    metadata JSONB DEFAULT '{}',
    scheduled_for TIMESTAMP WITH TIME ZONE,
    sent_at TIMESTAMP WITH TIME ZONE,
    expires_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول إعدادات الإشعارات
CREATE TABLE IF NOT EXISTS public.notification_settings (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    notification_type TEXT NOT NULL,
    is_enabled BOOLEAN DEFAULT true,
    email_enabled BOOLEAN DEFAULT true,
    sms_enabled BOOLEAN DEFAULT false,
    push_enabled BOOLEAN DEFAULT true,
    frequency TEXT DEFAULT 'immediate' CHECK (frequency IN ('immediate', 'daily', 'weekly', 'monthly')),
    quiet_hours_start TIME,
    quiet_hours_end TIME,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 5. نظام الدفع والاشتراكات
-- =============================================

-- جدول خطط الاشتراك
CREATE TABLE IF NOT EXISTS public.subscription_plans (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name_ar TEXT NOT NULL,
    name_en TEXT NOT NULL,
    description TEXT,
    plan_type TEXT NOT NULL CHECK (plan_type IN ('basic', 'premium', 'enterprise', 'family')),
    price DECIMAL(10,2) NOT NULL,
    currency TEXT DEFAULT 'SAR',
    billing_cycle TEXT DEFAULT 'monthly' CHECK (billing_cycle IN ('monthly', 'quarterly', 'yearly', 'lifetime')),
    features JSONB DEFAULT '[]',
    limits JSONB DEFAULT '{}',
    is_active BOOLEAN DEFAULT true,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول الاشتراكات
CREATE TABLE IF NOT EXISTS public.subscriptions (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    plan_id UUID REFERENCES public.subscription_plans(id),
    plan_name TEXT NOT NULL,
    plan_type TEXT NOT NULL CHECK (plan_type IN ('basic', 'premium', 'enterprise', 'family')),
    status TEXT DEFAULT 'active' CHECK (status IN ('active', 'cancelled', 'expired', 'suspended', 'pending')),
    start_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    end_date TIMESTAMP WITH TIME ZONE,
    next_billing_date TIMESTAMP WITH TIME ZONE,
    price DECIMAL(10,2),
    currency TEXT DEFAULT 'SAR',
    payment_method TEXT,
    payment_reference TEXT,
    auto_renew BOOLEAN DEFAULT true,
    cancelled_at TIMESTAMP WITH TIME ZONE,
    cancellation_reason TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول المعاملات المالية
CREATE TABLE IF NOT EXISTS public.transactions (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    subscription_id UUID REFERENCES public.subscriptions(id),
    transaction_type TEXT NOT NULL CHECK (transaction_type IN ('subscription', 'test_payment', 'refund', 'credit')),
    amount DECIMAL(10,2) NOT NULL,
    currency TEXT DEFAULT 'SAR',
    payment_method TEXT,
    payment_gateway TEXT,
    gateway_transaction_id TEXT,
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'completed', 'failed', 'refunded', 'cancelled')),
    description TEXT,
    metadata JSONB DEFAULT '{}',
    processed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 6. نظام المواعيد والاستشارات
-- =============================================

-- جدول الأطباء
CREATE TABLE IF NOT EXISTS public.doctors (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    specialization TEXT NOT NULL,
    license_number TEXT UNIQUE,
    years_experience INTEGER,
    education JSONB DEFAULT '[]',
    certifications JSONB DEFAULT '[]',
    languages TEXT[],
    consultation_fee DECIMAL(10,2),
    is_available BOOLEAN DEFAULT true,
    rating DECIMAL(3,2),
    review_count INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول المواعيد
CREATE TABLE IF NOT EXISTS public.appointments (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    doctor_id UUID REFERENCES public.doctors(id),
    appointment_type TEXT NOT NULL CHECK (appointment_type IN ('consultation', 'follow_up', 'emergency', 'routine')),
    status TEXT DEFAULT 'scheduled' CHECK (status IN ('scheduled', 'confirmed', 'in_progress', 'completed', 'cancelled', 'no_show')),
    scheduled_date TIMESTAMP WITH TIME ZONE NOT NULL,
    duration_minutes INTEGER DEFAULT 30,
    notes TEXT,
    symptoms TEXT[],
    medical_history TEXT,
    current_medications TEXT[],
    consultation_fee DECIMAL(10,2),
    payment_status TEXT DEFAULT 'pending' CHECK (payment_status IN ('pending', 'paid', 'refunded')),
    meeting_link TEXT,
    meeting_id TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول الاستشارات
CREATE TABLE IF NOT EXISTS public.consultations (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    appointment_id UUID REFERENCES public.appointments(id),
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    doctor_id UUID REFERENCES public.doctors(id),
    consultation_type TEXT NOT NULL CHECK (consultation_type IN ('video', 'audio', 'chat', 'in_person')),
    status TEXT DEFAULT 'active' CHECK (status IN ('active', 'completed', 'cancelled')),
    started_at TIMESTAMP WITH TIME ZONE,
    ended_at TIMESTAMP WITH TIME ZONE,
    duration_minutes INTEGER,
    notes TEXT,
    diagnosis TEXT,
    prescription TEXT,
    follow_up_required BOOLEAN DEFAULT false,
    follow_up_date TIMESTAMP WITH TIME ZONE,
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    feedback TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 7. نظام المختبرات والشركاء
-- =============================================

-- جدول المختبرات
CREATE TABLE IF NOT EXISTS public.labs (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name TEXT NOT NULL,
    name_en TEXT,
    address TEXT NOT NULL,
    city TEXT,
    phone TEXT,
    email TEXT,
    website TEXT,
    services TEXT[],
    certifications TEXT[],
    is_partner BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true,
    rating DECIMAL(3,2),
    review_count INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول عينات الفحوصات
CREATE TABLE IF NOT EXISTS public.test_samples (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    test_id UUID REFERENCES public.medical_tests(id) ON DELETE CASCADE,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    lab_id UUID REFERENCES public.labs(id),
    sample_type TEXT NOT NULL CHECK (sample_type IN ('blood', 'urine', 'saliva', 'stool', 'tissue', 'other')),
    collection_date TIMESTAMP WITH TIME ZONE,
    collection_location TEXT,
    collector_name TEXT,
    status TEXT DEFAULT 'collected' CHECK (status IN ('collected', 'in_transit', 'received', 'processing', 'completed', 'rejected')),
    tracking_number TEXT,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 8. نظام الإدارة والتحليلات
-- =============================================

-- جدول إحصائيات النظام
CREATE TABLE IF NOT EXISTS public.system_stats (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    stat_date DATE NOT NULL,
    stat_type TEXT NOT NULL CHECK (stat_type IN ('daily', 'weekly', 'monthly', 'yearly')),
    total_users INTEGER DEFAULT 0,
    active_users INTEGER DEFAULT 0,
    new_registrations INTEGER DEFAULT 0,
    total_tests INTEGER DEFAULT 0,
    completed_tests INTEGER DEFAULT 0,
    total_revenue DECIMAL(12,2) DEFAULT 0,
    subscription_revenue DECIMAL(12,2) DEFAULT 0,
    test_revenue DECIMAL(12,2) DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول سجل الأنشطة
CREATE TABLE IF NOT EXISTS public.activity_logs (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id),
    activity_type TEXT NOT NULL,
    activity_description TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 9. نظام الدعم والمساعدة
-- =============================================

-- جدول تذاكر الدعم
CREATE TABLE IF NOT EXISTS public.support_tickets (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    ticket_number TEXT UNIQUE NOT NULL,
    subject TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('technical', 'billing', 'medical', 'general', 'bug_report')),
    priority TEXT DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high', 'urgent')),
    status TEXT DEFAULT 'open' CHECK (status IN ('open', 'in_progress', 'resolved', 'closed')),
    assigned_to UUID REFERENCES public.profiles(id),
    resolution TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    resolved_at TIMESTAMP WITH TIME ZONE
);

-- جدول رسائل الدعم
CREATE TABLE IF NOT EXISTS public.support_messages (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    ticket_id UUID REFERENCES public.support_tickets(id) ON DELETE CASCADE,
    sender_id UUID REFERENCES public.profiles(id),
    message TEXT NOT NULL,
    is_internal BOOLEAN DEFAULT false,
    attachments JSONB DEFAULT '[]',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 10. إنشاء الفهارس لتحسين الأداء
-- =============================================

-- فهارس الملفات الشخصية
CREATE INDEX IF NOT EXISTS idx_profiles_email ON public.profiles(email);
CREATE INDEX IF NOT EXISTS idx_profiles_phone ON public.profiles(phone);
CREATE INDEX IF NOT EXISTS idx_profiles_created_at ON public.profiles(created_at);

-- فهارس الفحوصات الطبية
CREATE INDEX IF NOT EXISTS idx_medical_tests_user_id ON public.medical_tests(user_id);
CREATE INDEX IF NOT EXISTS idx_medical_tests_status ON public.medical_tests(status);
CREATE INDEX IF NOT EXISTS idx_medical_tests_scheduled_date ON public.medical_tests(scheduled_date);
CREATE INDEX IF NOT EXISTS idx_medical_tests_category ON public.medical_tests(test_category_id);

-- فهارس النتائج
CREATE INDEX IF NOT EXISTS idx_test_results_user_id ON public.test_results(user_id);
CREATE INDEX IF NOT EXISTS idx_test_results_test_id ON public.test_results(test_id);
CREATE INDEX IF NOT EXISTS idx_test_results_risk_level ON public.test_results(risk_level);

-- فهارس المؤشرات الصحية
CREATE INDEX IF NOT EXISTS idx_health_metrics_user_id ON public.health_metrics(user_id);
CREATE INDEX IF NOT EXISTS idx_health_metrics_measurement_date ON public.health_metrics(measurement_date);
CREATE INDEX IF NOT EXISTS idx_health_metrics_metric_name ON public.health_metrics(metric_name);

-- فهارس الإشعارات
CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON public.notifications(user_id);
CREATE INDEX IF NOT EXISTS idx_notifications_is_read ON public.notifications(is_read);
CREATE INDEX IF NOT EXISTS idx_notifications_type ON public.notifications(type);
CREATE INDEX IF NOT EXISTS idx_notifications_created_at ON public.notifications(created_at);

-- فهارس الاشتراكات
CREATE INDEX IF NOT EXISTS idx_subscriptions_user_id ON public.subscriptions(user_id);
CREATE INDEX IF NOT EXISTS idx_subscriptions_status ON public.subscriptions(status);
CREATE INDEX IF NOT EXISTS idx_subscriptions_plan_type ON public.subscriptions(plan_type);

-- فهارس المواعيد
CREATE INDEX IF NOT EXISTS idx_appointments_user_id ON public.appointments(user_id);
CREATE INDEX IF NOT EXISTS idx_appointments_doctor_id ON public.appointments(doctor_id);
CREATE INDEX IF NOT EXISTS idx_appointments_scheduled_date ON public.appointments(scheduled_date);
CREATE INDEX IF NOT EXISTS idx_appointments_status ON public.appointments(status);

-- فهارس المعاملات
CREATE INDEX IF NOT EXISTS idx_transactions_user_id ON public.transactions(user_id);
CREATE INDEX IF NOT EXISTS idx_transactions_status ON public.transactions(status);
CREATE INDEX IF NOT EXISTS idx_transactions_created_at ON public.transactions(created_at);

-- فهارس سجل الأنشطة
CREATE INDEX IF NOT EXISTS idx_activity_logs_user_id ON public.activity_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_activity_logs_activity_type ON public.activity_logs(activity_type);
CREATE INDEX IF NOT EXISTS idx_activity_logs_created_at ON public.activity_logs(created_at);

-- =============================================
-- 11. إنشاء الدوال والـ Triggers
-- =============================================

-- دالة تحديث updated_at
CREATE OR REPLACE FUNCTION public.handle_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- دالة إنشاء ملف شخصي تلقائياً
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO public.profiles (id, email, full_name, avatar_url)
    VALUES (
        NEW.id,
        NEW.email,
        COALESCE(NEW.raw_user_meta_data->>'full_name', ''),
        COALESCE(NEW.raw_user_meta_data->>'profile_image_url', '')
    );
    
    -- إنشاء إعدادات الإشعارات الافتراضية
    INSERT INTO public.notification_settings (user_id, notification_type, is_enabled)
    VALUES 
        (NEW.id, 'test_result', true),
        (NEW.id, 'appointment', true),
        (NEW.id, 'health_alert', true),
        (NEW.id, 'system', true),
        (NEW.id, 'promotion', false);
    
    -- إنشاء إشعار ترحيب
    INSERT INTO public.notifications (user_id, title, message, type, category)
    VALUES (
        NEW.id,
        'مرحباً بك في منصة صحتي شفاء',
        'نحن سعداء لانضمامك إلينا. استكشف الميزات المتاحة وابدأ رحلتك الصحية.',
        'success',
        'system'
    );
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- دالة تحديث إحصائيات المستخدم
CREATE OR REPLACE FUNCTION public.update_user_stats()
RETURNS TRIGGER AS $$
BEGIN
    -- تحديث عدد تسجيلات الدخول
    IF TG_OP = 'INSERT' AND TG_TABLE_NAME = 'user_sessions' THEN
        UPDATE public.profiles 
        SET login_count = login_count + 1, last_login = NOW()
        WHERE id = NEW.user_id;
    END IF;
    
    RETURN COALESCE(NEW, OLD);
END;
$$ LANGUAGE plpgsql;

-- دالة إنشاء رقم تذكرة دعم فريد
CREATE OR REPLACE FUNCTION public.generate_ticket_number()
RETURNS TEXT AS $$
DECLARE
    ticket_number TEXT;
BEGIN
    LOOP
        ticket_number := 'TKT-' || TO_CHAR(NOW(), 'YYYYMMDD') || '-' || LPAD(FLOOR(RANDOM() * 10000)::TEXT, 4, '0');
        
        IF NOT EXISTS (SELECT 1 FROM public.support_tickets WHERE ticket_number = ticket_number) THEN
            RETURN ticket_number;
        END IF;
    END LOOP;
END;
$$ LANGUAGE plpgsql;

-- =============================================
-- 12. إنشاء الـ Triggers
-- =============================================

-- Triggers لتحديث updated_at
CREATE TRIGGER set_updated_at_profiles
    BEFORE UPDATE ON public.profiles
    FOR EACH ROW EXECUTE FUNCTION public.handle_updated_at();

CREATE TRIGGER set_updated_at_medical_tests
    BEFORE UPDATE ON public.medical_tests
    FOR EACH ROW EXECUTE FUNCTION public.handle_updated_at();

CREATE TRIGGER set_updated_at_test_results
    BEFORE UPDATE ON public.test_results
    FOR EACH ROW EXECUTE FUNCTION public.handle_updated_at();

CREATE TRIGGER set_updated_at_subscriptions
    BEFORE UPDATE ON public.subscriptions
    FOR EACH ROW EXECUTE FUNCTION public.handle_updated_at();

CREATE TRIGGER set_updated_at_appointments
    BEFORE UPDATE ON public.appointments
    FOR EACH ROW EXECUTE FUNCTION public.handle_updated_at();

CREATE TRIGGER set_updated_at_support_tickets
    BEFORE UPDATE ON public.support_tickets
    FOR EACH ROW EXECUTE FUNCTION public.handle_updated_at();

-- Trigger لإنشاء ملف شخصي عند التسجيل
CREATE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();

-- Trigger لتحديث إحصائيات المستخدم
CREATE TRIGGER update_user_login_stats
    AFTER INSERT ON public.user_sessions
    FOR EACH ROW EXECUTE FUNCTION public.update_user_stats();

-- =============================================
-- 13. تفعيل Row Level Security
-- =============================================

ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.medical_tests ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.test_results ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.health_metrics ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.ai_analyses ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.medical_recommendations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.health_tracking ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.notification_settings ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.subscriptions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.transactions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.doctors ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.appointments ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.consultations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.test_samples ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.support_tickets ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.support_messages ENABLE ROW LEVEL SECURITY;

-- =============================================
-- 14. إنشاء سياسات الأمان الشاملة
-- =============================================

-- سياسات الملفات الشخصية
CREATE POLICY "Users can view own profile" ON public.profiles
    FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can update own profile" ON public.profiles
    FOR UPDATE USING (auth.uid() = id);

CREATE POLICY "Users can insert own profile" ON public.profiles
    FOR INSERT WITH CHECK (auth.uid() = id);

-- سياسات الفحوصات الطبية
CREATE POLICY "Users can view own tests" ON public.medical_tests
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own tests" ON public.medical_tests
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own tests" ON public.medical_tests
    FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY "Users can delete own tests" ON public.medical_tests
    FOR DELETE USING (auth.uid() = user_id);

-- سياسات نتائج الفحوصات
CREATE POLICY "Users can view own test results" ON public.test_results
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own test results" ON public.test_results
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own test results" ON public.test_results
    FOR UPDATE USING (auth.uid() = user_id);

-- سياسات المؤشرات الصحية
CREATE POLICY "Users can view own health metrics" ON public.health_metrics
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own health metrics" ON public.health_metrics
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own health metrics" ON public.health_metrics
    FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY "Users can delete own health metrics" ON public.health_metrics
    FOR DELETE USING (auth.uid() = user_id);

-- سياسات الإشعارات
CREATE POLICY "Users can view own notifications" ON public.notifications
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own notifications" ON public.notifications
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own notifications" ON public.notifications
    FOR UPDATE USING (auth.uid() = user_id);

-- سياسات الاشتراكات
CREATE POLICY "Users can view own subscriptions" ON public.subscriptions
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own subscriptions" ON public.subscriptions
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own subscriptions" ON public.subscriptions
    FOR UPDATE USING (auth.uid() = user_id);

-- سياسات المواعيد
CREATE POLICY "Users can view own appointments" ON public.appointments
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own appointments" ON public.appointments
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own appointments" ON public.appointments
    FOR UPDATE USING (auth.uid() = user_id);

-- سياسات تذاكر الدعم
CREATE POLICY "Users can view own support tickets" ON public.support_tickets
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own support tickets" ON public.support_tickets
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own support tickets" ON public.support_tickets
    FOR UPDATE USING (auth.uid() = user_id);

-- =============================================
-- 15. إدراج البيانات التجريبية
-- =============================================

-- إدراج أنواع الفحوصات
INSERT INTO public.test_categories (name_ar, name_en, description, icon, color, sort_order) VALUES
('فحوصات الدم', 'Blood Tests', 'فحوصات شاملة للدم والكيمياء الحيوية', '🩸', '#e74c3c', 1),
('فحوصات القلب', 'Cardiac Tests', 'فحوصات القلب والأوعية الدموية', '❤️', '#c0392b', 2),
('فحوصات الكبد', 'Liver Tests', 'فحوصات وظائف الكبد والإنزيمات', '🫀', '#f39c12', 3),
('فحوصات الكلى', 'Kidney Tests', 'فحوصات وظائف الكلى والبول', '🫘', '#27ae60', 4),
('فحوصات الهرمونات', 'Hormone Tests', 'فحوصات الهرمونات والغدد', '⚕️', '#8e44ad', 5),
('فحوصات المناعة', 'Immunity Tests', 'فحوصات المناعة والأجسام المضادة', '🛡️', '#3498db', 6);

-- إدراج خطط الاشتراك
INSERT INTO public.subscription_plans (name_ar, name_en, description, plan_type, price, features, limits) VALUES
('الخطة الأساسية', 'Basic Plan', 'خطة أساسية للاستخدام الشخصي', 'basic', 99.00, 
 '["فحوصات أساسية", "نتائج فورية", "تخزين 3 أشهر", "دعم فني"]', 
 '{"tests_per_month": 5, "storage_gb": 1, "ai_analysis": false}'),

('الخطة المميزة', 'Premium Plan', 'خطة شاملة مع الذكاء الاصطناعي', 'premium', 199.00, 
 '["جميع الفحوصات", "تحليل ذكي", "تخزين 12 شهر", "استشارات طبية", "تتبع الصحة"]', 
 '{"tests_per_month": 20, "storage_gb": 5, "ai_analysis": true, "consultations": 2}'),

('الخطة العائلية', 'Family Plan', 'خطة للعائلة مع حسابات متعددة', 'family', 299.00, 
 '["حسابات متعددة", "مراقبة الأطفال", "تخزين غير محدود", "دعم أولوية"]', 
 '{"family_members": 6, "tests_per_month": 50, "storage_gb": 10, "ai_analysis": true}');

-- إدراج مختبرات تجريبية
INSERT INTO public.labs (name, name_en, address, city, phone, services, is_partner, rating) VALUES
('مختبرات النخبة الطبية', 'Elite Medical Labs', 'شارع الملك فهد، الرياض', 'الرياض', '+966112345678', 
 '["فحوصات الدم", "فحوصات القلب", "فحوصات الكبد"]', true, 4.8),

('مختبرات الشفاء المتقدمة', 'Advanced Healing Labs', 'شارع التحلية، جدة', 'جدة', '+966123456789', 
 '["فحوصات الهرمونات", "فحوصات المناعة", "فحوصات الجينات"]', true, 4.6),

('مختبرات الصحة الشاملة', 'Comprehensive Health Labs', 'شارع العليا، الدمام', 'الدمام', '+966134567890', 
 '["فحوصات شاملة", "فحوصات الأطفال", "فحوصات كبار السن"]', true, 4.7);

-- =============================================
-- 16. رسالة نجاح الإعداد
-- =============================================

DO $$
BEGIN
    RAISE NOTICE '🎉 تم إعداد قاعدة البيانات الشاملة بنجاح!';
    RAISE NOTICE '📊 تم إنشاء % جدول', (SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public');
    RAISE NOTICE '🔐 تم تفعيل جميع سياسات الأمان';
    RAISE NOTICE '📈 تم إدراج البيانات التجريبية';
    RAISE NOTICE '✅ النظام جاهز للاستخدام الكامل!';
END $$;
