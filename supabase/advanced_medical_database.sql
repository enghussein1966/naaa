-- =============================================
-- قاعدة بيانات طبية متقدمة وشاملة
-- منصة صحتي شفاء - نظام طبي متكامل مع الذكاء الاصطناعي
-- =============================================

-- =============================================
-- 1. إدارة المستخدمين المتقدمة
-- =============================================

-- جدول الملفات الشخصية المتقدم
CREATE TABLE IF NOT EXISTS public.profiles (
    id UUID REFERENCES auth.users(id) ON DELETE CASCADE PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    first_name TEXT,
    last_name TEXT,
    middle_name TEXT,
    avatar_url TEXT,
    phone TEXT,
    phone_verified BOOLEAN DEFAULT false,
    alternative_phone TEXT,
    date_of_birth DATE,
    gender TEXT CHECK (gender IN ('male', 'female', 'other')),
    nationality TEXT,
    national_id TEXT,
    passport_number TEXT,
    address TEXT,
    city TEXT,
    state TEXT,
    country TEXT DEFAULT 'SA',
    postal_code TEXT,
    language TEXT DEFAULT 'ar',
    timezone TEXT DEFAULT 'Asia/Riyadh',
    timezone_offset INTEGER DEFAULT 3,
    
    -- معلومات طبية متقدمة
    medical_history JSONB DEFAULT '{}',
    family_medical_history JSONB DEFAULT '{}',
    allergies JSONB DEFAULT '[]',
    current_medications JSONB DEFAULT '[]',
    chronic_conditions JSONB DEFAULT '[]',
    surgical_history JSONB DEFAULT '[]',
    immunization_history JSONB DEFAULT '[]',
    
    -- معلومات الطوارئ
    emergency_contact_name TEXT,
    emergency_contact_phone TEXT,
    emergency_contact_relation TEXT,
    emergency_contact_address TEXT,
    
    -- معلومات طبية أساسية
    blood_type TEXT CHECK (blood_type IN ('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-')),
    rh_factor TEXT CHECK (rh_factor IN ('positive', 'negative')),
    height_cm DECIMAL(5,2),
    weight_kg DECIMAL(5,2),
    bmi DECIMAL(4,2),
    smoking_status TEXT CHECK (smoking_status IN ('never', 'former', 'current')),
    alcohol_consumption TEXT CHECK (alcohol_consumption IN ('none', 'light', 'moderate', 'heavy')),
    exercise_frequency TEXT CHECK (exercise_frequency IN ('none', 'light', 'moderate', 'intense')),
    
    -- إعدادات الخصوصية
    privacy_level TEXT DEFAULT 'standard' CHECK (privacy_level IN ('public', 'standard', 'private', 'confidential')),
    data_sharing_consent BOOLEAN DEFAULT false,
    research_participation BOOLEAN DEFAULT false,
    
    -- معلومات التحقق
    is_verified BOOLEAN DEFAULT false,
    verification_code TEXT,
    verification_expires_at TIMESTAMP WITH TIME ZONE,
    last_login TIMESTAMP WITH TIME ZONE,
    login_count INTEGER DEFAULT 0,
    failed_login_attempts INTEGER DEFAULT 0,
    account_locked_until TIMESTAMP WITH TIME ZONE,
    
    -- معلومات إضافية
    preferred_communication TEXT DEFAULT 'email' CHECK (preferred_communication IN ('email', 'sms', 'phone', 'app')),
    marketing_consent BOOLEAN DEFAULT false,
    terms_accepted_at TIMESTAMP WITH TIME ZONE,
    privacy_policy_accepted_at TIMESTAMP WITH TIME ZONE,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول التخصصات الطبية المتقدم
CREATE TABLE IF NOT EXISTS public.medical_specialties (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name_ar TEXT NOT NULL,
    name_en TEXT NOT NULL,
    description TEXT,
    category TEXT NOT NULL CHECK (category IN ('internal_medicine', 'surgery', 'pediatrics', 'obstetrics_gynecology', 'psychiatry', 'radiology', 'pathology', 'emergency', 'anesthesia', 'other')),
    icon TEXT,
    color TEXT,
    is_active BOOLEAN DEFAULT true,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول التخصصات الفرعية
CREATE TABLE IF NOT EXISTS public.medical_subspecialties (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    specialty_id UUID REFERENCES public.medical_specialties(id) ON DELETE CASCADE,
    name_ar TEXT NOT NULL,
    name_en TEXT NOT NULL,
    description TEXT,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول الأطباء المتقدم
CREATE TABLE IF NOT EXISTS public.doctors (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    license_number TEXT UNIQUE NOT NULL,
    medical_license_expiry DATE,
    specialty_id UUID REFERENCES public.medical_specialties(id),
    subspecialty_id UUID REFERENCES public.medical_subspecialties(id),
    years_experience INTEGER,
    education JSONB DEFAULT '[]',
    certifications JSONB DEFAULT '[]',
    languages TEXT[],
    consultation_fee DECIMAL(10,2),
    consultation_duration_minutes INTEGER DEFAULT 30,
    is_available BOOLEAN DEFAULT true,
    availability_schedule JSONB DEFAULT '{}',
    rating DECIMAL(3,2),
    review_count INTEGER DEFAULT 0,
    total_consultations INTEGER DEFAULT 0,
    success_rate DECIMAL(5,2),
    is_verified BOOLEAN DEFAULT false,
    verification_documents JSONB DEFAULT '[]',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول أدوار المستخدمين المتقدم
CREATE TABLE IF NOT EXISTS public.user_roles (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    role TEXT NOT NULL CHECK (role IN ('patient', 'doctor', 'nurse', 'lab_technician', 'pharmacist', 'admin', 'super_admin', 'researcher', 'medical_student')),
    permissions JSONB DEFAULT '{}',
    assigned_by UUID REFERENCES public.profiles(id),
    assigned_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 2. النظام الطبي المتقدم
-- =============================================

-- جدول أنواع الفحوصات الطبية المتقدم
CREATE TABLE IF NOT EXISTS public.test_categories (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name_ar TEXT NOT NULL,
    name_en TEXT NOT NULL,
    description TEXT,
    category_type TEXT NOT NULL CHECK (category_type IN ('laboratory', 'imaging', 'cardiac', 'neurological', 'genetic', 'functional', 'screening')),
    icon TEXT,
    color TEXT,
    is_active BOOLEAN DEFAULT true,
    sort_order INTEGER DEFAULT 0,
    requires_fasting BOOLEAN DEFAULT false,
    preparation_instructions TEXT,
    normal_values JSONB DEFAULT '{}',
    critical_values JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول الفحوصات الطبية المتقدم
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
    contraindications TEXT[],
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'scheduled', 'in_progress', 'completed', 'cancelled', 'failed', 'rescheduled')),
    priority TEXT DEFAULT 'normal' CHECK (priority IN ('low', 'normal', 'high', 'urgent', 'critical')),
    scheduled_date TIMESTAMP WITH TIME ZONE,
    completed_date TIMESTAMP WITH TIME ZONE,
    
    -- معلومات المختبر
    lab_id UUID REFERENCES public.labs(id),
    lab_name TEXT,
    lab_address TEXT,
    lab_phone TEXT,
    lab_email TEXT,
    
    -- معلومات الطبيب
    doctor_id UUID REFERENCES public.doctors(id),
    doctor_name TEXT,
    doctor_phone TEXT,
    doctor_notes TEXT,
    
    -- معلومات التكلفة والدفع
    cost DECIMAL(10,2),
    currency TEXT DEFAULT 'SAR',
    payment_status TEXT DEFAULT 'pending' CHECK (payment_status IN ('pending', 'paid', 'refunded', 'failed', 'partial')),
    payment_method TEXT,
    payment_reference TEXT,
    payment_gateway TEXT,
    
    -- معلومات التأمين
    insurance_covered BOOLEAN DEFAULT false,
    insurance_company TEXT,
    insurance_number TEXT,
    insurance_approval_number TEXT,
    insurance_coverage_percentage DECIMAL(5,2),
    
    -- معلومات إضافية
    notes TEXT,
    attachments JSONB DEFAULT '[]',
    metadata JSONB DEFAULT '{}',
    is_urgent BOOLEAN DEFAULT false,
    requires_follow_up BOOLEAN DEFAULT false,
    follow_up_date TIMESTAMP WITH TIME ZONE,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول نتائج الفحوصات المتقدم
CREATE TABLE IF NOT EXISTS public.test_results (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    test_id UUID REFERENCES public.medical_tests(id) ON DELETE CASCADE,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    result_data JSONB NOT NULL,
    raw_data JSONB,
    
    -- تحليل الذكاء الاصطناعي
    ai_analysis JSONB,
    ai_confidence DECIMAL(3,2),
    ai_model_version TEXT,
    ai_processing_time_ms INTEGER,
    
    -- التوصيات والتحليلات
    recommendations TEXT[],
    health_score INTEGER CHECK (health_score >= 0 AND health_score <= 100),
    risk_level TEXT CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
    risk_factors JSONB DEFAULT '[]',
    
    -- مراجعة طبية
    doctor_notes TEXT,
    doctor_reviewed BOOLEAN DEFAULT false,
    doctor_reviewed_at TIMESTAMP WITH TIME ZONE,
    doctor_id UUID REFERENCES public.doctors(id),
    doctor_recommendations TEXT[],
    
    -- إعدادات الخصوصية
    is_confidential BOOLEAN DEFAULT true,
    is_urgent BOOLEAN DEFAULT false,
    requires_immediate_attention BOOLEAN DEFAULT false,
    
    -- متابعة
    follow_up_required BOOLEAN DEFAULT false,
    follow_up_date TIMESTAMP WITH TIME ZONE,
    follow_up_notes TEXT,
    
    -- حالة النتيجة
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'reviewed', 'approved', 'rejected', 'needs_clarification')),
    quality_score DECIMAL(3,2),
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول المؤشرات الصحية المتقدم
CREATE TABLE IF NOT EXISTS public.health_metrics (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    metric_name TEXT NOT NULL,
    metric_name_en TEXT,
    metric_value DECIMAL(10,2),
    metric_unit TEXT,
    metric_category TEXT CHECK (metric_category IN ('vital_signs', 'laboratory', 'imaging', 'functional', 'behavioral')),
    
    -- القيم المرجعية
    normal_range_min DECIMAL(10,2),
    normal_range_max DECIMAL(10,2),
    critical_low DECIMAL(10,2),
    critical_high DECIMAL(10,2),
    
    -- معلومات القياس
    measurement_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    source TEXT DEFAULT 'manual' CHECK (source IN ('manual', 'device', 'lab', 'ai', 'imported', 'calculated')),
    device_name TEXT,
    device_model TEXT,
    test_result_id UUID REFERENCES public.test_results(id),
    
    -- تحليل الاتجاهات
    is_trending_up BOOLEAN,
    is_trending_down BOOLEAN,
    trend_data JSONB,
    trend_analysis JSONB,
    
    -- معلومات إضافية
    notes TEXT,
    quality_score DECIMAL(3,2),
    is_verified BOOLEAN DEFAULT false,
    verified_by UUID REFERENCES public.profiles(id),
    verified_at TIMESTAMP WITH TIME ZONE,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 3. نظام الذكاء الاصطناعي المتقدم
-- =============================================

-- جدول نماذج الذكاء الاصطناعي
CREATE TABLE IF NOT EXISTS public.ai_models (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name TEXT NOT NULL,
    version TEXT NOT NULL,
    model_type TEXT NOT NULL CHECK (model_type IN ('classification', 'regression', 'clustering', 'nlp', 'image_analysis', 'time_series')),
    description TEXT,
    input_schema JSONB,
    output_schema JSONB,
    accuracy_score DECIMAL(3,2),
    training_data_size INTEGER,
    last_trained_at TIMESTAMP WITH TIME ZONE,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول تحليلات الذكاء الاصطناعي المتقدم
CREATE TABLE IF NOT EXISTS public.ai_analyses (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    test_result_id UUID REFERENCES public.test_results(id),
    model_id UUID REFERENCES public.ai_models(id),
    analysis_type TEXT NOT NULL CHECK (analysis_type IN ('health_assessment', 'risk_prediction', 'recommendation', 'pattern_analysis', 'anomaly_detection', 'prognosis')),
    input_data JSONB NOT NULL,
    analysis_result JSONB NOT NULL,
    confidence_score DECIMAL(3,2),
    accuracy_score DECIMAL(3,2),
    processing_time_ms INTEGER,
    status TEXT DEFAULT 'completed' CHECK (status IN ('pending', 'processing', 'completed', 'failed', 'timeout')),
    error_message TEXT,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول التوصيات الطبية المتقدم
CREATE TABLE IF NOT EXISTS public.medical_recommendations (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    ai_analysis_id UUID REFERENCES public.ai_analyses(id),
    recommendation_type TEXT NOT NULL CHECK (recommendation_type IN ('lifestyle', 'medication', 'exercise', 'diet', 'follow_up', 'urgent_care', 'preventive', 'therapeutic')),
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    priority TEXT DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high', 'urgent', 'critical')),
    category TEXT CHECK (category IN ('prevention', 'treatment', 'monitoring', 'lifestyle', 'medication')),
    
    -- معلومات التوصية
    evidence_level TEXT CHECK (evidence_level IN ('A', 'B', 'C', 'D')),
    source_references TEXT[],
    expected_outcome TEXT,
    timeline TEXT,
    
    -- موافقة طبية
    is_ai_generated BOOLEAN DEFAULT true,
    doctor_approved BOOLEAN DEFAULT false,
    doctor_id UUID REFERENCES public.doctors(id),
    approved_at TIMESTAMP WITH TIME ZONE,
    doctor_notes TEXT,
    
    -- متابعة التوصية
    is_followed BOOLEAN DEFAULT false,
    followed_at TIMESTAMP WITH TIME ZONE,
    effectiveness_rating INTEGER CHECK (effectiveness_rating >= 1 AND effectiveness_rating <= 5),
    patient_feedback TEXT,
    
    -- معلومات إضافية
    is_active BOOLEAN DEFAULT true,
    expires_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول تتبع الصحة المتقدم
CREATE TABLE IF NOT EXISTS public.health_tracking (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    tracking_type TEXT NOT NULL CHECK (tracking_type IN ('weight', 'blood_pressure', 'glucose', 'heart_rate', 'sleep', 'exercise', 'mood', 'pain', 'energy', 'stress')),
    value DECIMAL(10,2),
    unit TEXT,
    measurement_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- معلومات القياس
    measurement_method TEXT,
    device_name TEXT,
    notes TEXT,
    
    -- تقييمات إضافية
    mood_rating INTEGER CHECK (mood_rating >= 1 AND mood_rating <= 5),
    pain_level INTEGER CHECK (pain_level >= 0 AND pain_level <= 10),
    energy_level INTEGER CHECK (energy_level >= 1 AND energy_level <= 5),
    stress_level INTEGER CHECK (stress_level >= 1 AND stress_level <= 5),
    
    -- معلومات النوم
    sleep_hours DECIMAL(3,1),
    sleep_quality INTEGER CHECK (sleep_quality >= 1 AND sleep_quality <= 5),
    sleep_notes TEXT,
    
    -- معلومات التمرين
    exercise_minutes INTEGER,
    exercise_type TEXT,
    exercise_intensity TEXT CHECK (exercise_intensity IN ('light', 'moderate', 'vigorous')),
    calories_burned INTEGER,
    
    -- تحليل الاتجاهات
    trend_analysis JSONB,
    anomaly_detected BOOLEAN DEFAULT false,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 4. نظام الإشعارات المتقدم
-- =============================================

-- جدول الإشعارات المتقدم
CREATE TABLE IF NOT EXISTS public.notifications (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    message TEXT NOT NULL,
    type TEXT DEFAULT 'info' CHECK (type IN ('info', 'warning', 'error', 'success', 'reminder', 'alert', 'urgent', 'critical')),
    category TEXT CHECK (category IN ('test_result', 'appointment', 'medication', 'health_alert', 'system', 'promotion', 'emergency', 'follow_up')),
    priority TEXT DEFAULT 'normal' CHECK (priority IN ('low', 'normal', 'high', 'urgent', 'critical')),
    
    -- محتوى الإشعار
    content JSONB DEFAULT '{}',
    action_url TEXT,
    action_button_text TEXT,
    action_data JSONB DEFAULT '{}',
    
    -- حالة الإشعار
    is_read BOOLEAN DEFAULT false,
    read_at TIMESTAMP WITH TIME ZONE,
    is_archived BOOLEAN DEFAULT false,
    archived_at TIMESTAMP WITH TIME ZONE,
    
    -- جدولة الإشعار
    scheduled_for TIMESTAMP WITH TIME ZONE,
    sent_at TIMESTAMP WITH TIME ZONE,
    expires_at TIMESTAMP WITH TIME ZONE,
    
    -- معلومات إضافية
    metadata JSONB DEFAULT '{}',
    source TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول إعدادات الإشعارات المتقدم
CREATE TABLE IF NOT EXISTS public.notification_settings (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    notification_type TEXT NOT NULL,
    is_enabled BOOLEAN DEFAULT true,
    
    -- قنوات الإشعار
    email_enabled BOOLEAN DEFAULT true,
    sms_enabled BOOLEAN DEFAULT false,
    push_enabled BOOLEAN DEFAULT true,
    in_app_enabled BOOLEAN DEFAULT true,
    
    -- توقيت الإشعارات
    frequency TEXT DEFAULT 'immediate' CHECK (frequency IN ('immediate', 'daily', 'weekly', 'monthly', 'never')),
    quiet_hours_start TIME,
    quiet_hours_end TIME,
    timezone TEXT DEFAULT 'Asia/Riyadh',
    
    -- إعدادات إضافية
    language TEXT DEFAULT 'ar',
    sound_enabled BOOLEAN DEFAULT true,
    vibration_enabled BOOLEAN DEFAULT true,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 5. نظام الدفع والاشتراكات المتقدم
-- =============================================

-- جدول خطط الاشتراك المتقدم
CREATE TABLE IF NOT EXISTS public.subscription_plans (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name_ar TEXT NOT NULL,
    name_en TEXT NOT NULL,
    description TEXT,
    plan_type TEXT NOT NULL CHECK (plan_type IN ('basic', 'premium', 'enterprise', 'family', 'student', 'senior')),
    price DECIMAL(10,2) NOT NULL,
    currency TEXT DEFAULT 'SAR',
    billing_cycle TEXT DEFAULT 'monthly' CHECK (billing_cycle IN ('monthly', 'quarterly', 'yearly', 'lifetime')),
    
    -- الميزات والحدود
    features JSONB DEFAULT '[]',
    limits JSONB DEFAULT '{}',
    restrictions JSONB DEFAULT '{}',
    
    -- إعدادات الخطة
    is_active BOOLEAN DEFAULT true,
    is_popular BOOLEAN DEFAULT false,
    sort_order INTEGER DEFAULT 0,
    trial_days INTEGER DEFAULT 0,
    
    -- معلومات إضافية
    target_audience TEXT,
    age_restrictions JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول الاشتراكات المتقدم
CREATE TABLE IF NOT EXISTS public.subscriptions (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    plan_id UUID REFERENCES public.subscription_plans(id),
    plan_name TEXT NOT NULL,
    plan_type TEXT NOT NULL CHECK (plan_type IN ('basic', 'premium', 'enterprise', 'family', 'student', 'senior')),
    
    -- حالة الاشتراك
    status TEXT DEFAULT 'active' CHECK (status IN ('active', 'cancelled', 'expired', 'suspended', 'pending', 'trial')),
    start_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    end_date TIMESTAMP WITH TIME ZONE,
    next_billing_date TIMESTAMP WITH TIME ZONE,
    
    -- معلومات الدفع
    price DECIMAL(10,2),
    currency TEXT DEFAULT 'SAR',
    payment_method TEXT,
    payment_reference TEXT,
    auto_renew BOOLEAN DEFAULT true,
    
    -- إلغاء الاشتراك
    cancelled_at TIMESTAMP WITH TIME ZONE,
    cancellation_reason TEXT,
    cancellation_feedback TEXT,
    
    -- معلومات إضافية
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول المعاملات المالية المتقدم
CREATE TABLE IF NOT EXISTS public.transactions (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    subscription_id UUID REFERENCES public.subscriptions(id),
    transaction_type TEXT NOT NULL CHECK (transaction_type IN ('subscription', 'test_payment', 'consultation', 'refund', 'credit', 'penalty', 'bonus')),
    amount DECIMAL(10,2) NOT NULL,
    currency TEXT DEFAULT 'SAR',
    
    -- معلومات الدفع
    payment_method TEXT,
    payment_gateway TEXT,
    gateway_transaction_id TEXT,
    gateway_response JSONB,
    
    -- حالة المعاملة
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'completed', 'failed', 'refunded', 'cancelled', 'disputed')),
    description TEXT,
    metadata JSONB DEFAULT '{}',
    
    -- تواريخ المعاملة
    processed_at TIMESTAMP WITH TIME ZONE,
    failed_at TIMESTAMP WITH TIME ZONE,
    failure_reason TEXT,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 6. نظام المواعيد والاستشارات المتقدم
-- =============================================

-- جدول المواعيد المتقدم
CREATE TABLE IF NOT EXISTS public.appointments (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    doctor_id UUID REFERENCES public.doctors(id),
    appointment_type TEXT NOT NULL CHECK (appointment_type IN ('consultation', 'follow_up', 'emergency', 'routine', 'screening', 'procedure')),
    status TEXT DEFAULT 'scheduled' CHECK (status IN ('scheduled', 'confirmed', 'in_progress', 'completed', 'cancelled', 'no_show', 'rescheduled')),
    
    -- توقيت الموعد
    scheduled_date TIMESTAMP WITH TIME ZONE NOT NULL,
    duration_minutes INTEGER DEFAULT 30,
    timezone TEXT DEFAULT 'Asia/Riyadh',
    
    -- معلومات الموعد
    notes TEXT,
    symptoms TEXT[],
    medical_history TEXT,
    current_medications TEXT[],
    vital_signs JSONB DEFAULT '{}',
    
    -- معلومات التكلفة
    consultation_fee DECIMAL(10,2),
    payment_status TEXT DEFAULT 'pending' CHECK (payment_status IN ('pending', 'paid', 'refunded', 'waived')),
    
    -- معلومات الاستشارة
    meeting_link TEXT,
    meeting_id TEXT,
    meeting_password TEXT,
    meeting_platform TEXT,
    
    -- معلومات إضافية
    is_urgent BOOLEAN DEFAULT false,
    requires_follow_up BOOLEAN DEFAULT false,
    follow_up_notes TEXT,
    metadata JSONB DEFAULT '{}',
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول الاستشارات المتقدم
CREATE TABLE IF NOT EXISTS public.consultations (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    appointment_id UUID REFERENCES public.appointments(id),
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    doctor_id UUID REFERENCES public.doctors(id),
    
    -- نوع الاستشارة
    consultation_type TEXT NOT NULL CHECK (consultation_type IN ('video', 'audio', 'chat', 'in_person', 'hybrid')),
    status TEXT DEFAULT 'active' CHECK (status IN ('active', 'completed', 'cancelled', 'interrupted')),
    
    -- توقيت الاستشارة
    started_at TIMESTAMP WITH TIME ZONE,
    ended_at TIMESTAMP WITH TIME ZONE,
    duration_minutes INTEGER,
    
    -- محتوى الاستشارة
    notes TEXT,
    diagnosis TEXT,
    diagnosis_code TEXT,
    prescription TEXT,
    prescription_medications JSONB DEFAULT '[]',
    
    -- متابعة
    follow_up_required BOOLEAN DEFAULT false,
    follow_up_date TIMESTAMP WITH TIME ZONE,
    follow_up_notes TEXT,
    
    -- تقييم الاستشارة
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    feedback TEXT,
    doctor_rating INTEGER CHECK (doctor_rating >= 1 AND doctor_rating <= 5),
    
    -- معلومات إضافية
    recording_url TEXT,
    transcript TEXT,
    metadata JSONB DEFAULT '{}',
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 7. نظام المختبرات والشركاء المتقدم
-- =============================================

-- جدول المختبرات المتقدم
CREATE TABLE IF NOT EXISTS public.labs (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name TEXT NOT NULL,
    name_en TEXT,
    license_number TEXT UNIQUE,
    license_expiry DATE,
    
    -- معلومات الاتصال
    address TEXT NOT NULL,
    city TEXT,
    state TEXT,
    country TEXT DEFAULT 'SA',
    postal_code TEXT,
    phone TEXT,
    email TEXT,
    website TEXT,
    
    -- الخدمات
    services TEXT[],
    specializations TEXT[],
    certifications TEXT[],
    accreditations TEXT[],
    
    -- معلومات العمل
    working_hours JSONB DEFAULT '{}',
    is_24_hours BOOLEAN DEFAULT false,
    emergency_services BOOLEAN DEFAULT false,
    
    -- التقييمات
    rating DECIMAL(3,2),
    review_count INTEGER DEFAULT 0,
    is_partner BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true,
    
    -- معلومات إضافية
    description TEXT,
    facilities JSONB DEFAULT '[]',
    equipment JSONB DEFAULT '[]',
    staff_count INTEGER,
    established_year INTEGER,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول عينات الفحوصات المتقدم
CREATE TABLE IF NOT EXISTS public.test_samples (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    test_id UUID REFERENCES public.medical_tests(id) ON DELETE CASCADE,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    lab_id UUID REFERENCES public.labs(id),
    
    -- نوع العينة
    sample_type TEXT NOT NULL CHECK (sample_type IN ('blood', 'urine', 'saliva', 'stool', 'tissue', 'hair', 'nail', 'other')),
    sample_quantity DECIMAL(8,2),
    sample_unit TEXT,
    
    -- جمع العينة
    collection_date TIMESTAMP WITH TIME ZONE,
    collection_location TEXT,
    collector_name TEXT,
    collector_license TEXT,
    collection_method TEXT,
    collection_notes TEXT,
    
    -- حالة العينة
    status TEXT DEFAULT 'collected' CHECK (status IN ('collected', 'in_transit', 'received', 'processing', 'completed', 'rejected', 'expired')),
    tracking_number TEXT,
    storage_conditions JSONB DEFAULT '{}',
    expiry_date TIMESTAMP WITH TIME ZONE,
    
    -- معلومات إضافية
    quality_score DECIMAL(3,2),
    contamination_risk TEXT CHECK (contamination_risk IN ('low', 'medium', 'high')),
    special_handling TEXT[],
    notes TEXT,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 8. نظام الصيدلة والأدوية
-- =============================================

-- جدول الأدوية
CREATE TABLE IF NOT EXISTS public.medications (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name_ar TEXT NOT NULL,
    name_en TEXT NOT NULL,
    generic_name TEXT,
    brand_name TEXT,
    medication_type TEXT CHECK (medication_type IN ('prescription', 'otc', 'supplement', 'herbal')),
    category TEXT,
    dosage_form TEXT CHECK (dosage_form IN ('tablet', 'capsule', 'syrup', 'injection', 'cream', 'drops', 'inhaler', 'patch')),
    strength TEXT,
    unit TEXT,
    manufacturer TEXT,
    country_of_origin TEXT,
    is_active BOOLEAN DEFAULT true,
    requires_prescription BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول الوصفات الطبية
CREATE TABLE IF NOT EXISTS public.prescriptions (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    doctor_id UUID REFERENCES public.doctors(id),
    consultation_id UUID REFERENCES public.consultations(id),
    
    -- معلومات الوصفة
    prescription_number TEXT UNIQUE,
    issue_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expiry_date TIMESTAMP WITH TIME ZONE,
    status TEXT DEFAULT 'active' CHECK (status IN ('active', 'filled', 'cancelled', 'expired')),
    
    -- معلومات إضافية
    notes TEXT,
    instructions TEXT,
    total_cost DECIMAL(10,2),
    insurance_covered BOOLEAN DEFAULT false,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول أدوية الوصفة
CREATE TABLE IF NOT EXISTS public.prescription_medications (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    prescription_id UUID REFERENCES public.prescriptions(id) ON DELETE CASCADE,
    medication_id UUID REFERENCES public.medications(id),
    
    -- معلومات الدواء
    dosage TEXT,
    frequency TEXT,
    duration TEXT,
    quantity INTEGER,
    instructions TEXT,
    
    -- معلومات إضافية
    is_substituted BOOLEAN DEFAULT false,
    substitution_reason TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 9. نظام الطوارئ والرعاية الحرجة
-- =============================================

-- جدول حالات الطوارئ
CREATE TABLE IF NOT EXISTS public.emergency_cases (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    case_number TEXT UNIQUE,
    
    -- معلومات الحالة
    emergency_type TEXT NOT NULL CHECK (emergency_type IN ('medical', 'trauma', 'cardiac', 'respiratory', 'neurological', 'psychiatric', 'other')),
    severity_level TEXT NOT NULL CHECK (severity_level IN ('low', 'medium', 'high', 'critical', 'life_threatening')),
    description TEXT,
    symptoms TEXT[],
    vital_signs JSONB DEFAULT '{}',
    
    -- معلومات الموقع
    location TEXT,
    coordinates JSONB,
    is_remote BOOLEAN DEFAULT false,
    
    -- حالة الحالة
    status TEXT DEFAULT 'active' CHECK (status IN ('active', 'stabilized', 'transferred', 'resolved', 'fatal')),
    assigned_to UUID REFERENCES public.doctors(id),
    assigned_at TIMESTAMP WITH TIME ZONE,
    
    -- معلومات إضافية
    response_time_minutes INTEGER,
    treatment_notes TEXT,
    outcome TEXT,
    metadata JSONB DEFAULT '{}',
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 10. نظام البحث والتحليلات الطبية
-- =============================================

-- جدول الدراسات البحثية
CREATE TABLE IF NOT EXISTS public.research_studies (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT,
    study_type TEXT CHECK (study_type IN ('observational', 'interventional', 'clinical_trial', 'survey', 'case_study')),
    status TEXT DEFAULT 'planning' CHECK (status IN ('planning', 'recruiting', 'active', 'completed', 'cancelled')),
    start_date DATE,
    end_date DATE,
    principal_investigator UUID REFERENCES public.doctors(id),
    research_team JSONB DEFAULT '[]',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول المشاركين في البحث
CREATE TABLE IF NOT EXISTS public.research_participants (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    study_id UUID REFERENCES public.research_studies(id) ON DELETE CASCADE,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    consent_given BOOLEAN DEFAULT false,
    consent_date TIMESTAMP WITH TIME ZONE,
    status TEXT DEFAULT 'enrolled' CHECK (status IN ('enrolled', 'active', 'withdrawn', 'completed')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 11. نظام الإدارة والتحليلات المتقدم
-- =============================================

-- جدول إحصائيات النظام المتقدم
CREATE TABLE IF NOT EXISTS public.system_stats (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    stat_date DATE NOT NULL,
    stat_type TEXT NOT NULL CHECK (stat_type IN ('daily', 'weekly', 'monthly', 'yearly')),
    
    -- إحصائيات المستخدمين
    total_users INTEGER DEFAULT 0,
    active_users INTEGER DEFAULT 0,
    new_registrations INTEGER DEFAULT 0,
    returning_users INTEGER DEFAULT 0,
    
    -- إحصائيات طبية
    total_tests INTEGER DEFAULT 0,
    completed_tests INTEGER DEFAULT 0,
    pending_tests INTEGER DEFAULT 0,
    urgent_tests INTEGER DEFAULT 0,
    
    -- إحصائيات مالية
    total_revenue DECIMAL(12,2) DEFAULT 0,
    subscription_revenue DECIMAL(12,2) DEFAULT 0,
    test_revenue DECIMAL(12,2) DEFAULT 0,
    consultation_revenue DECIMAL(12,2) DEFAULT 0,
    
    -- إحصائيات الأداء
    average_response_time_ms INTEGER DEFAULT 0,
    system_uptime_percentage DECIMAL(5,2) DEFAULT 0,
    error_rate DECIMAL(5,2) DEFAULT 0,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول سجل الأنشطة المتقدم
CREATE TABLE IF NOT EXISTS public.activity_logs (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id),
    activity_type TEXT NOT NULL,
    activity_description TEXT NOT NULL,
    activity_category TEXT,
    metadata JSONB DEFAULT '{}',
    ip_address INET,
    user_agent TEXT,
    session_id TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 12. نظام الدعم الفني المتقدم
-- =============================================

-- جدول تذاكر الدعم المتقدم
CREATE TABLE IF NOT EXISTS public.support_tickets (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    ticket_number TEXT UNIQUE NOT NULL,
    subject TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('technical', 'billing', 'medical', 'general', 'bug_report', 'feature_request', 'security')),
    priority TEXT DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high', 'urgent', 'critical')),
    status TEXT DEFAULT 'open' CHECK (status IN ('open', 'in_progress', 'resolved', 'closed', 'escalated')),
    
    -- تعيين التذكرة
    assigned_to UUID REFERENCES public.profiles(id),
    assigned_at TIMESTAMP WITH TIME ZONE,
    escalated_to UUID REFERENCES public.profiles(id),
    escalated_at TIMESTAMP WITH TIME ZONE,
    
    -- حل التذكرة
    resolution TEXT,
    resolution_category TEXT,
    resolution_time_hours DECIMAL(8,2),
    satisfaction_rating INTEGER CHECK (satisfaction_rating >= 1 AND satisfaction_rating <= 5),
    
    -- تواريخ
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    resolved_at TIMESTAMP WITH TIME ZONE,
    closed_at TIMESTAMP WITH TIME ZONE
);

-- جدول رسائل الدعم المتقدم
CREATE TABLE IF NOT EXISTS public.support_messages (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    ticket_id UUID REFERENCES public.support_tickets(id) ON DELETE CASCADE,
    sender_id UUID REFERENCES public.profiles(id),
    message TEXT NOT NULL,
    message_type TEXT DEFAULT 'text' CHECK (message_type IN ('text', 'image', 'file', 'system')),
    is_internal BOOLEAN DEFAULT false,
    attachments JSONB DEFAULT '[]',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- 13. إنشاء الفهارس المتقدمة
-- =============================================

-- فهارس الملفات الشخصية
CREATE INDEX IF NOT EXISTS idx_profiles_email ON public.profiles(email);
CREATE INDEX IF NOT EXISTS idx_profiles_phone ON public.profiles(phone);
CREATE INDEX IF NOT EXISTS idx_profiles_national_id ON public.profiles(national_id);
CREATE INDEX IF NOT EXISTS idx_profiles_created_at ON public.profiles(created_at);
CREATE INDEX IF NOT EXISTS idx_profiles_blood_type ON public.profiles(blood_type);
CREATE INDEX IF NOT EXISTS idx_profiles_city ON public.profiles(city);

-- فهارس الأطباء
CREATE INDEX IF NOT EXISTS idx_doctors_license ON public.doctors(license_number);
CREATE INDEX IF NOT EXISTS idx_doctors_specialty ON public.doctors(specialty_id);
CREATE INDEX IF NOT EXISTS idx_doctors_rating ON public.doctors(rating);
CREATE INDEX IF NOT EXISTS idx_doctors_available ON public.doctors(is_available);

-- فهارس الفحوصات الطبية
CREATE INDEX IF NOT EXISTS idx_medical_tests_user_id ON public.medical_tests(user_id);
CREATE INDEX IF NOT EXISTS idx_medical_tests_status ON public.medical_tests(status);
CREATE INDEX IF NOT EXISTS idx_medical_tests_scheduled_date ON public.medical_tests(scheduled_date);
CREATE INDEX IF NOT EXISTS idx_medical_tests_category ON public.medical_tests(test_category_id);
CREATE INDEX IF NOT EXISTS idx_medical_tests_priority ON public.medical_tests(priority);
CREATE INDEX IF NOT EXISTS idx_medical_tests_lab ON public.medical_tests(lab_id);

-- فهارس النتائج
CREATE INDEX IF NOT EXISTS idx_test_results_user_id ON public.test_results(user_id);
CREATE INDEX IF NOT EXISTS idx_test_results_test_id ON public.test_results(test_id);
CREATE INDEX IF NOT EXISTS idx_test_results_risk_level ON public.test_results(risk_level);
CREATE INDEX IF NOT EXISTS idx_test_results_health_score ON public.test_results(health_score);
CREATE INDEX IF NOT EXISTS idx_test_results_doctor_reviewed ON public.test_results(doctor_reviewed);

-- فهارس المؤشرات الصحية
CREATE INDEX IF NOT EXISTS idx_health_metrics_user_id ON public.health_metrics(user_id);
CREATE INDEX IF NOT EXISTS idx_health_metrics_measurement_date ON public.health_metrics(measurement_date);
CREATE INDEX IF NOT EXISTS idx_health_metrics_metric_name ON public.health_metrics(metric_name);
CREATE INDEX IF NOT EXISTS idx_health_metrics_category ON public.health_metrics(metric_category);

-- فهارس الإشعارات
CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON public.notifications(user_id);
CREATE INDEX IF NOT EXISTS idx_notifications_is_read ON public.notifications(is_read);
CREATE INDEX IF NOT EXISTS idx_notifications_type ON public.notifications(type);
CREATE INDEX IF NOT EXISTS idx_notifications_category ON public.notifications(category);
CREATE INDEX IF NOT EXISTS idx_notifications_priority ON public.notifications(priority);
CREATE INDEX IF NOT EXISTS idx_notifications_created_at ON public.notifications(created_at);

-- فهارس الاشتراكات
CREATE INDEX IF NOT EXISTS idx_subscriptions_user_id ON public.subscriptions(user_id);
CREATE INDEX IF NOT EXISTS idx_subscriptions_status ON public.subscriptions(status);
CREATE INDEX IF NOT EXISTS idx_subscriptions_plan_type ON public.subscriptions(plan_type);
CREATE INDEX IF NOT EXISTS idx_subscriptions_end_date ON public.subscriptions(end_date);

-- فهارس المواعيد
CREATE INDEX IF NOT EXISTS idx_appointments_user_id ON public.appointments(user_id);
CREATE INDEX IF NOT EXISTS idx_appointments_doctor_id ON public.appointments(doctor_id);
CREATE INDEX IF NOT EXISTS idx_appointments_scheduled_date ON public.appointments(scheduled_date);
CREATE INDEX IF NOT EXISTS idx_appointments_status ON public.appointments(status);
CREATE INDEX IF NOT EXISTS idx_appointments_type ON public.appointments(appointment_type);

-- فهارس المعاملات
CREATE INDEX IF NOT EXISTS idx_transactions_user_id ON public.transactions(user_id);
CREATE INDEX IF NOT EXISTS idx_transactions_status ON public.transactions(status);
CREATE INDEX IF NOT EXISTS idx_transactions_type ON public.transactions(transaction_type);
CREATE INDEX IF NOT EXISTS idx_transactions_created_at ON public.transactions(created_at);

-- فهارس سجل الأنشطة
CREATE INDEX IF NOT EXISTS idx_activity_logs_user_id ON public.activity_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_activity_logs_activity_type ON public.activity_logs(activity_type);
CREATE INDEX IF NOT EXISTS idx_activity_logs_category ON public.activity_logs(activity_category);
CREATE INDEX IF NOT EXISTS idx_activity_logs_created_at ON public.activity_logs(created_at);

-- فهارس تذاكر الدعم
CREATE INDEX IF NOT EXISTS idx_support_tickets_user_id ON public.support_tickets(user_id);
CREATE INDEX IF NOT EXISTS idx_support_tickets_status ON public.support_tickets(status);
CREATE INDEX IF NOT EXISTS idx_support_tickets_priority ON public.support_tickets(priority);
CREATE INDEX IF NOT EXISTS idx_support_tickets_category ON public.support_tickets(category);
CREATE INDEX IF NOT EXISTS idx_support_tickets_assigned_to ON public.support_tickets(assigned_to);

-- =============================================
-- 14. إنشاء الدوال المتقدمة
-- =============================================

-- دالة تحديث updated_at
CREATE OR REPLACE FUNCTION public.handle_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- دالة إنشاء ملف شخصي متقدم
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
    -- إنشاء الملف الشخصي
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
        (NEW.id, 'promotion', false),
        (NEW.id, 'emergency', true);
    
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

-- دالة حساب مؤشر كتلة الجسم
CREATE OR REPLACE FUNCTION public.calculate_bmi(weight_kg DECIMAL, height_cm DECIMAL)
RETURNS DECIMAL AS $$
BEGIN
    IF weight_kg IS NULL OR height_cm IS NULL OR height_cm = 0 THEN
        RETURN NULL;
    END IF;
    
    RETURN ROUND((weight_kg / POWER(height_cm / 100, 2))::DECIMAL, 2);
END;
$$ LANGUAGE plpgsql;

-- دالة تحديث مؤشر كتلة الجسم
CREATE OR REPLACE FUNCTION public.update_bmi()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.weight_kg IS NOT NULL AND NEW.height_cm IS NOT NULL THEN
        NEW.bmi = public.calculate_bmi(NEW.weight_kg, NEW.height_cm);
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- =============================================
-- 15. إنشاء الـ Triggers المتقدمة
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

-- Trigger لحساب مؤشر كتلة الجسم
CREATE TRIGGER update_bmi_trigger
    BEFORE INSERT OR UPDATE ON public.profiles
    FOR EACH ROW EXECUTE FUNCTION public.update_bmi();

-- =============================================
-- 16. تفعيل Row Level Security المتقدم
-- =============================================

ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.medical_specialties ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.medical_subspecialties ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.doctors ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.medical_tests ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.test_results ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.health_metrics ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.ai_models ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.ai_analyses ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.medical_recommendations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.health_tracking ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.notification_settings ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.subscriptions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.transactions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.appointments ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.consultations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.labs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.test_samples ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.medications ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.prescriptions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.prescription_medications ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.emergency_cases ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.research_studies ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.research_participants ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.system_stats ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.activity_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.support_tickets ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.support_messages ENABLE ROW LEVEL SECURITY;

-- =============================================
-- 17. إنشاء سياسات الأمان المتقدمة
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

-- سياسات النتائج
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
-- 18. إدراج البيانات التجريبية المتقدمة
-- =============================================

-- إدراج التخصصات الطبية
INSERT INTO public.medical_specialties (name_ar, name_en, description, category, icon, color, sort_order) VALUES
('الطب الباطني', 'Internal Medicine', 'تشخيص وعلاج الأمراض الداخلية', 'internal_medicine', '🫀', '#e74c3c', 1),
('الجراحة العامة', 'General Surgery', 'العمليات الجراحية العامة', 'surgery', '⚕️', '#c0392b', 2),
('طب الأطفال', 'Pediatrics', 'رعاية الأطفال والمراهقين', 'pediatrics', '👶', '#f39c12', 3),
('أمراض النساء والولادة', 'Obstetrics & Gynecology', 'صحة المرأة والحمل', 'obstetrics_gynecology', '👩', '#e91e63', 4),
('الطب النفسي', 'Psychiatry', 'الصحة النفسية والعقلية', 'psychiatry', '🧠', '#9c27b0', 5),
('الأشعة', 'Radiology', 'التشخيص بالأشعة', 'radiology', '📷', '#673ab7', 6),
('الطب الطوارئ', 'Emergency Medicine', 'الرعاية الطبية الطارئة', 'emergency', '🚨', '#f44336', 7),
('التخدير', 'Anesthesiology', 'التخدير والرعاية الحرجة', 'anesthesia', '💉', '#795548', 8);

-- إدراج التخصصات الفرعية
INSERT INTO public.medical_subspecialties (specialty_id, name_ar, name_en, description) VALUES
((SELECT id FROM public.medical_specialties WHERE name_ar = 'الطب الباطني'), 'أمراض القلب', 'Cardiology', 'تخصص في أمراض القلب والأوعية الدموية'),
((SELECT id FROM public.medical_specialties WHERE name_ar = 'الطب الباطني'), 'أمراض الكلى', 'Nephrology', 'تخصص في أمراض الكلى'),
((SELECT id FROM public.medical_specialties WHERE name_ar = 'الطب الباطني'), 'أمراض الجهاز الهضمي', 'Gastroenterology', 'تخصص في أمراض الجهاز الهضمي'),
((SELECT id FROM public.medical_specialties WHERE name_ar = 'الجراحة العامة'), 'جراحة القلب', 'Cardiac Surgery', 'جراحة القلب والأوعية الدموية'),
((SELECT id FROM public.medical_specialties WHERE name_ar = 'الجراحة العامة'), 'جراحة المخ والأعصاب', 'Neurosurgery', 'جراحة الجهاز العصبي'),
((SELECT id FROM public.medical_specialties WHERE name_ar = 'طب الأطفال'), 'أمراض الأطفال القلبية', 'Pediatric Cardiology', 'أمراض القلب عند الأطفال');

-- إدراج أنواع الفحوصات المتقدمة
INSERT INTO public.test_categories (name_ar, name_en, description, category_type, icon, color, sort_order, requires_fasting, preparation_instructions) VALUES
('فحوصات الدم الشاملة', 'Complete Blood Count', 'فحص شامل لمكونات الدم', 'laboratory', '🩸', '#e74c3c', 1, true, 'الصيام 8-12 ساعة قبل الفحص'),
('فحوصات الكيمياء الحيوية', 'Biochemistry Tests', 'فحوصات وظائف الأعضاء', 'laboratory', '🧪', '#c0392b', 2, true, 'الصيام 12 ساعة قبل الفحص'),
('فحوصات الهرمونات', 'Hormone Tests', 'فحوصات الهرمونات والغدد', 'laboratory', '⚕️', '#f39c12', 3, false, 'لا يتطلب صيام'),
('فحوصات القلب', 'Cardiac Tests', 'فحوصات القلب والأوعية الدموية', 'cardiac', '❤️', '#e91e63', 4, false, 'تجنب الكافيين قبل الفحص'),
('فحوصات الأشعة', 'Imaging Tests', 'فحوصات التصوير الطبي', 'imaging', '📷', '#9c27b0', 5, false, 'إزالة المجوهرات والمعادن'),
('فحوصات الجينات', 'Genetic Tests', 'فحوصات الوراثة والجينات', 'genetic', '🧬', '#673ab7', 6, false, 'لا يتطلب تحضير خاص');

-- إدراج خطط الاشتراك المتقدمة
INSERT INTO public.subscription_plans (name_ar, name_en, description, plan_type, price, features, limits, target_audience) VALUES
('الخطة الأساسية', 'Basic Plan', 'خطة أساسية للاستخدام الشخصي', 'basic', 99.00, 
 '["فحوصات أساسية", "نتائج فورية", "تخزين 3 أشهر", "دعم فني", "تطبيق الهاتف"]', 
 '{"tests_per_month": 5, "storage_gb": 1, "ai_analysis": false, "consultations": 0}', 'individuals'),

('الخطة المميزة', 'Premium Plan', 'خطة شاملة مع الذكاء الاصطناعي', 'premium', 199.00, 
 '["جميع الفحوصات", "تحليل ذكي", "تخزين 12 شهر", "استشارات طبية", "تتبع الصحة", "تذكيرات ذكية"]', 
 '{"tests_per_month": 20, "storage_gb": 5, "ai_analysis": true, "consultations": 2}', 'health_conscious'),

('الخطة العائلية', 'Family Plan', 'خطة للعائلة مع حسابات متعددة', 'family', 299.00, 
 '["حسابات متعددة", "مراقبة الأطفال", "تخزين غير محدود", "دعم أولوية", "تقارير عائلية"]', 
 '{"family_members": 6, "tests_per_month": 50, "storage_gb": 10, "ai_analysis": true, "consultations": 5}', 'families'),

('خطة الطلاب', 'Student Plan', 'خطة مخصصة للطلاب', 'student', 49.00, 
 '["فحوصات أساسية", "تخزين 6 أشهر", "دعم تعليمي", "موارد طبية"]', 
 '{"tests_per_month": 3, "storage_gb": 2, "ai_analysis": false, "consultations": 0}', 'students'),

('خطة كبار السن', 'Senior Plan', 'خطة مخصصة لكبار السن', 'senior', 149.00, 
 '["فحوصات شاملة", "مراقبة مستمرة", "تذكيرات الأدوية", "دعم مخصص"]', 
 '{"tests_per_month": 15, "storage_gb": 3, "ai_analysis": true, "consultations": 1}', 'seniors');

-- إدراج مختبرات متقدمة
INSERT INTO public.labs (name, name_en, address, city, phone, email, services, specializations, certifications, is_partner, rating, established_year) VALUES
('مختبرات النخبة الطبية', 'Elite Medical Labs', 'شارع الملك فهد، الرياض', 'الرياض', '+966112345678', 'info@elite-medical.com', 
 '["فحوصات الدم", "فحوصات القلب", "فحوصات الكبد", "فحوصات الهرمونات"]', 
 '["أمراض القلب", "أمراض الكبد", "الغدد الصماء"]', 
 '["ISO 15189", "CAP", "JCI"]', true, 4.8, 2010),

('مختبرات الشفاء المتقدمة', 'Advanced Healing Labs', 'شارع التحلية، جدة', 'جدة', '+966123456789', 'contact@healing-labs.com', 
 '["فحوصات الهرمونات", "فحوصات المناعة", "فحوصات الجينات", "فحوصات السرطان"]', 
 '["علم الوراثة", "علم المناعة", "علم الأورام"]', 
 '["ISO 15189", "CAP", "AABB"]', true, 4.6, 2015),

('مختبرات الصحة الشاملة', 'Comprehensive Health Labs', 'شارع العليا، الدمام', 'الدمام', '+966134567890', 'support@health-labs.com', 
 '["فحوصات شاملة", "فحوصات الأطفال", "فحوصات كبار السن", "فحوصات ما قبل الزواج"]', 
 '["طب الأطفال", "طب الشيخوخة", "الطب الوقائي"]', 
 '["ISO 15189", "CAP", "CLIA"]', true, 4.7, 2012);

-- إدراج أدوية أساسية
INSERT INTO public.medications (name_ar, name_en, generic_name, brand_name, medication_type, category, dosage_form, strength, manufacturer, country_of_origin, requires_prescription) VALUES
('باراسيتامول', 'Paracetamol', 'Acetaminophen', 'Panadol', 'otc', 'مسكنات', 'tablet', '500mg', 'GSK', 'UK', false),
('أيبوبروفين', 'Ibuprofen', 'Ibuprofen', 'Advil', 'otc', 'مضادات الالتهاب', 'tablet', '400mg', 'Pfizer', 'USA', false),
('أوميبرازول', 'Omeprazole', 'Omeprazole', 'Losec', 'prescription', 'مثبطات مضخة البروتون', 'capsule', '20mg', 'AstraZeneca', 'UK', true),
('ميتفورمين', 'Metformin', 'Metformin', 'Glucophage', 'prescription', 'مضادات السكري', 'tablet', '500mg', 'Merck', 'USA', true),
('أسبيرين', 'Aspirin', 'Acetylsalicylic acid', 'Aspirin', 'otc', 'مضادات التجلط', 'tablet', '100mg', 'Bayer', 'Germany', false);

-- =============================================
-- 19. رسالة نجاح الإعداد المتقدم
-- =============================================

DO $$
BEGIN
    RAISE NOTICE '🎉 تم إعداد قاعدة البيانات الطبية المتقدمة بنجاح!';
    RAISE NOTICE '📊 تم إنشاء % جدول متقدم', (SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public');
    RAISE NOTICE '🔐 تم تفعيل جميع سياسات الأمان المتقدمة';
    RAISE NOTICE '🤖 تم إعداد نظام الذكاء الاصطناعي المتقدم';
    RAISE NOTICE '🏥 تم إعداد النظام الطبي الشامل';
    RAISE NOTICE '💊 تم إعداد نظام الصيدلة والأدوية';
    RAISE NOTICE '🚨 تم إعداد نظام الطوارئ والرعاية الحرجة';
    RAISE NOTICE '🔬 تم إعداد نظام البحث والدراسات الطبية';
    RAISE NOTICE '📈 تم إعداد نظام التحليلات والإحصائيات المتقدم';
    RAISE NOTICE '✅ النظام الطبي المتقدم جاهز للاستخدام الكامل!';
END $$;
