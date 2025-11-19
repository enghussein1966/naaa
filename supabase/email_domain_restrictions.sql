-- =============================================
-- إعدادات تقييد امتدادات البريد الإلكتروني
-- منصة صحتي شفاء - نظام تقييد الامتدادات
-- =============================================

-- جدول إعدادات النظام
CREATE TABLE IF NOT EXISTS public.system_settings (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    setting_key TEXT UNIQUE NOT NULL,
    setting_value JSONB NOT NULL,
    description TEXT,
    is_active BOOLEAN DEFAULT true,
    created_by UUID REFERENCES public.profiles(id),
    updated_by UUID REFERENCES public.profiles(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول الامتدادات المسموحة
CREATE TABLE IF NOT EXISTS public.allowed_email_domains (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    domain TEXT UNIQUE NOT NULL,
    description TEXT,
    is_active BOOLEAN DEFAULT true,
    added_by UUID REFERENCES public.profiles(id),
    added_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول سجل تغييرات الامتدادات
CREATE TABLE IF NOT EXISTS public.domain_change_log (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    domain TEXT NOT NULL,
    action TEXT NOT NULL CHECK (action IN ('added', 'removed', 'activated', 'deactivated')),
    changed_by UUID REFERENCES public.profiles(id),
    reason TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =============================================
-- إدراج الامتدادات الافتراضية
-- =============================================

-- إدراج الامتدادات المسموحة الافتراضية
INSERT INTO public.allowed_email_domains (domain, description, added_by) VALUES
('iq.com', 'امتداد الشركة الرئيسي', NULL)
ON CONFLICT (domain) DO NOTHING;

-- إدراج إعدادات النظام
INSERT INTO public.system_settings (setting_key, setting_value, description) VALUES
('email_domain_restrictions', '{"enabled": true, "strict_mode": true}', 'إعدادات تقييد امتدادات البريد الإلكتروني'),
('allowed_domains', '["iq.com"]', 'قائمة الامتدادات المسموحة'),
('domain_validation', '{"case_sensitive": false, "allow_subdomains": false}', 'إعدادات التحقق من الامتدادات')
ON CONFLICT (setting_key) DO NOTHING;

-- =============================================
-- إنشاء الدوال المساعدة
-- =============================================

-- دالة التحقق من صحة امتداد البريد الإلكتروني
CREATE OR REPLACE FUNCTION public.validate_email_domain(email_address TEXT)
RETURNS JSONB AS $$
DECLARE
    domain_part TEXT;
    is_allowed BOOLEAN;
    result JSONB;
BEGIN
    -- استخراج جزء الامتداد من البريد الإلكتروني
    domain_part := LOWER(SPLIT_PART(email_address, '@', 2));
    
    -- التحقق من وجود الامتداد في القائمة المسموحة
    SELECT EXISTS(
        SELECT 1 FROM public.allowed_email_domains 
        WHERE LOWER(domain) = domain_part AND is_active = true
    ) INTO is_allowed;
    
    -- إنشاء النتيجة
    result := jsonb_build_object(
        'is_valid', is_allowed,
        'domain', domain_part,
        'message', CASE 
            WHEN is_allowed THEN 'الامتداد مسموح'
            ELSE 'الامتداد غير مسموح'
        END
    );
    
    RETURN result;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- دالة إضافة امتداد جديد
CREATE OR REPLACE FUNCTION public.add_email_domain(
    new_domain TEXT,
    description_text TEXT DEFAULT NULL,
    added_by_user UUID DEFAULT NULL
)
RETURNS JSONB AS $$
DECLARE
    result JSONB;
BEGIN
    -- إدراج الامتداد الجديد
    INSERT INTO public.allowed_email_domains (domain, description, added_by)
    VALUES (LOWER(new_domain), description_text, added_by_user);
    
    -- تسجيل العملية
    INSERT INTO public.domain_change_log (domain, action, changed_by, reason)
    VALUES (LOWER(new_domain), 'added', added_by_user, 'تم إضافة الامتداد من خلال النظام');
    
    result := jsonb_build_object(
        'success', true,
        'message', 'تم إضافة الامتداد بنجاح',
        'domain', LOWER(new_domain)
    );
    
    RETURN result;
EXCEPTION
    WHEN unique_violation THEN
        result := jsonb_build_object(
            'success', false,
            'message', 'الامتداد موجود مسبقاً',
            'domain', LOWER(new_domain)
        );
        RETURN result;
    WHEN OTHERS THEN
        result := jsonb_build_object(
            'success', false,
            'message', 'حدث خطأ في إضافة الامتداد',
            'domain', LOWER(new_domain)
        );
        RETURN result;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- دالة إزالة امتداد
CREATE OR REPLACE FUNCTION public.remove_email_domain(
    domain_to_remove TEXT,
    removed_by_user UUID DEFAULT NULL,
    reason_text TEXT DEFAULT NULL
)
RETURNS JSONB AS $$
DECLARE
    result JSONB;
    affected_rows INTEGER;
BEGIN
    -- حذف الامتداد
    UPDATE public.allowed_email_domains 
    SET is_active = false, updated_at = NOW()
    WHERE LOWER(domain) = LOWER(domain_to_remove);
    
    GET DIAGNOSTICS affected_rows = ROW_COUNT;
    
    IF affected_rows > 0 THEN
        -- تسجيل العملية
        INSERT INTO public.domain_change_log (domain, action, changed_by, reason)
        VALUES (LOWER(domain_to_remove), 'removed', removed_by_user, reason_text);
        
        result := jsonb_build_object(
            'success', true,
            'message', 'تم حذف الامتداد بنجاح',
            'domain', LOWER(domain_to_remove)
        );
    ELSE
        result := jsonb_build_object(
            'success', false,
            'message', 'الامتداد غير موجود',
            'domain', LOWER(domain_to_remove)
        );
    END IF;
    
    RETURN result;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- دالة الحصول على جميع الامتدادات المسموحة
CREATE OR REPLACE FUNCTION public.get_allowed_domains()
RETURNS TABLE(domain TEXT, description TEXT, added_at TIMESTAMP WITH TIME ZONE) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        ad.domain,
        ad.description,
        ad.added_at
    FROM public.allowed_email_domains ad
    WHERE ad.is_active = true
    ORDER BY ad.added_at DESC;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- =============================================
-- إنشاء الفهارس
-- =============================================

CREATE INDEX IF NOT EXISTS idx_allowed_email_domains_domain ON public.allowed_email_domains(domain);
CREATE INDEX IF NOT EXISTS idx_allowed_email_domains_active ON public.allowed_email_domains(is_active);
CREATE INDEX IF NOT EXISTS idx_domain_change_log_domain ON public.domain_change_log(domain);
CREATE INDEX IF NOT EXISTS idx_domain_change_log_action ON public.domain_change_log(action);
CREATE INDEX IF NOT EXISTS idx_domain_change_log_created_at ON public.domain_change_log(created_at);

-- =============================================
-- تفعيل Row Level Security
-- =============================================

ALTER TABLE public.system_settings ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.allowed_email_domains ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.domain_change_log ENABLE ROW LEVEL SECURITY;

-- =============================================
-- إنشاء سياسات الأمان
-- =============================================

-- سياسات إعدادات النظام (للمديرين فقط)
CREATE POLICY "Admins can manage system settings" ON public.system_settings
    FOR ALL USING (
        EXISTS (
            SELECT 1 FROM public.user_roles ur 
            WHERE ur.user_id = auth.uid() 
            AND ur.role IN ('admin', 'super_admin')
            AND ur.is_active = true
        )
    );

-- سياسات الامتدادات المسموحة (للمديرين فقط)
CREATE POLICY "Admins can manage allowed domains" ON public.allowed_email_domains
    FOR ALL USING (
        EXISTS (
            SELECT 1 FROM public.user_roles ur 
            WHERE ur.user_id = auth.uid() 
            AND ur.role IN ('admin', 'super_admin')
            AND ur.is_active = true
        )
    );

-- سياسات سجل التغييرات (للمديرين فقط)
CREATE POLICY "Admins can view domain change log" ON public.domain_change_log
    FOR SELECT USING (
        EXISTS (
            SELECT 1 FROM public.user_roles ur 
            WHERE ur.user_id = auth.uid() 
            AND ur.role IN ('admin', 'super_admin')
            AND ur.is_active = true
        )
    );

-- =============================================
-- إنشاء Triggers
-- =============================================

-- Trigger لتحديث updated_at
CREATE TRIGGER set_updated_at_system_settings
    BEFORE UPDATE ON public.system_settings
    FOR EACH ROW EXECUTE FUNCTION public.handle_updated_at();

CREATE TRIGGER set_updated_at_allowed_email_domains
    BEFORE UPDATE ON public.allowed_email_domains
    FOR EACH ROW EXECUTE FUNCTION public.handle_updated_at();

-- =============================================
-- رسالة نجاح الإعداد
-- =============================================

DO $$
BEGIN
    RAISE NOTICE '🎉 تم إعداد نظام تقييد الامتدادات بنجاح!';
    RAISE NOTICE '📧 تم إضافة % امتداد مسموح', (SELECT COUNT(*) FROM public.allowed_email_domains);
    RAISE NOTICE '🔐 تم تفعيل جميع سياسات الأمان';
    RAISE NOTICE '✅ نظام تقييد الامتدادات جاهز للاستخدام!';
END $$;
