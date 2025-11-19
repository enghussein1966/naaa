# 🔧 دليل إصلاح قاعدة البيانات

## 📋 **نظرة عامة**

هذا الدليل يوضح كيفية تشخيص وإصلاح مشاكل قاعدة البيانات في منصة صحتي شفاء.

---

## 🚨 **المشاكل الشائعة**

### **1. مشاكل الاتصال**
- ❌ **المشكلة**: فشل الاتصال بقاعدة البيانات
- 🔍 **التشخيص**: تحقق من إعدادات Supabase في `client.ts`
- ✅ **الحل**: 
  ```typescript
  const SUPABASE_URL = "https://your-project.supabase.co";
  const SUPABASE_ANON_KEY = "your-anon-key";
  ```

### **2. جداول مفقودة**
- ❌ **المشكلة**: الجداول المطلوبة غير موجودة
- 🔍 **التشخيص**: خطأ `PGRST116` عند الوصول للجداول
- ✅ **الحل**: تطبيق ملف `setup_database.sql` في Supabase Dashboard

### **3. مشاكل RLS (Row Level Security)**
- ❌ **المشكلة**: رفض الوصول للبيانات
- 🔍 **التشخيص**: خطأ `permission denied`
- ✅ **الحل**: إعداد سياسات RLS المناسبة

### **4. مشاكل المصادقة**
- ❌ **المشكلة**: فشل في تسجيل الدخول/التسجيل
- 🔍 **التشخيص**: خطأ في `auth.users`
- ✅ **الحل**: التحقق من إعدادات Supabase Auth

---

## 🛠️ **أدوات الإصلاح**

### **1. تشخيص قاعدة البيانات**
```bash
# الوصول لصفحة التشخيص
http://localhost:5173/database-diagnosis
```

**الميزات:**
- ✅ فحص الاتصال
- ✅ فحص الجداول المطلوبة
- ✅ اختبار إنشاء البيانات
- ✅ اختبار المصادقة

### **2. إصلاح قاعدة البيانات**
```bash
# الوصول لصفحة الإصلاح
http://localhost:5173/database-fix
```

**الميزات:**
- ✅ إصلاح سريع
- ✅ إصلاح شامل
- ✅ أوامر SQL جاهزة
- ✅ تقارير مفصلة

---

## 📝 **أوامر SQL للإصلاح**

### **1. إنشاء الجداول الأساسية**

```sql
-- إنشاء جدول الملفات الشخصية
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
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- إنشاء جدول الفحوصات الطبية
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

-- إنشاء جدول النتائج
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

-- إنشاء جدول المقاييس الصحية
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

-- إنشاء جدول الإشعارات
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

-- إنشاء جدول الاشتراكات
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
```

### **2. إعداد سياسات RLS**

```sql
-- تفعيل RLS على جميع الجداول
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.medical_tests ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.test_results ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.health_metrics ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.subscriptions ENABLE ROW LEVEL SECURITY;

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

-- سياسات النتائج
CREATE POLICY "Users can view own results" ON public.test_results
  FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own results" ON public.test_results
  FOR INSERT WITH CHECK (auth.uid() = user_id);

-- سياسات المقاييس الصحية
CREATE POLICY "Users can view own metrics" ON public.health_metrics
  FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own metrics" ON public.health_metrics
  FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own metrics" ON public.health_metrics
  FOR UPDATE USING (auth.uid() = user_id);

-- سياسات الإشعارات
CREATE POLICY "Users can view own notifications" ON public.notifications
  FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can update own notifications" ON public.notifications
  FOR UPDATE USING (auth.uid() = user_id);

-- سياسات الاشتراكات
CREATE POLICY "Users can view own subscriptions" ON public.subscriptions
  FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own subscriptions" ON public.subscriptions
  FOR INSERT WITH CHECK (auth.uid() = user_id);
```

### **3. إنشاء الفهارس**

```sql
-- فهارس الأداء
CREATE INDEX IF NOT EXISTS idx_profiles_email ON public.profiles(email);
CREATE INDEX IF NOT EXISTS idx_medical_tests_user_id ON public.medical_tests(user_id);
CREATE INDEX IF NOT EXISTS idx_medical_tests_status ON public.medical_tests(status);
CREATE INDEX IF NOT EXISTS idx_test_results_user_id ON public.test_results(user_id);
CREATE INDEX IF NOT EXISTS idx_test_results_test_id ON public.test_results(test_id);
CREATE INDEX IF NOT EXISTS idx_health_metrics_user_id ON public.health_metrics(user_id);
CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON public.notifications(user_id);
CREATE INDEX IF NOT EXISTS idx_notifications_created_at ON public.notifications(created_at);
CREATE INDEX IF NOT EXISTS idx_notifications_is_read ON public.notifications(is_read);
CREATE INDEX IF NOT EXISTS idx_subscriptions_user_id ON public.subscriptions(user_id);
CREATE INDEX IF NOT EXISTS idx_subscriptions_status ON public.subscriptions(status);
```

### **4. إنشاء الدوال المساعدة**

```sql
-- دالة تحديث updated_at
CREATE OR REPLACE FUNCTION public.update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- تطبيق الدالة على الجداول
CREATE TRIGGER update_profiles_updated_at
  BEFORE UPDATE ON public.profiles
  FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();

CREATE TRIGGER update_medical_tests_updated_at
  BEFORE UPDATE ON public.medical_tests
  FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();

CREATE TRIGGER update_test_results_updated_at
  BEFORE UPDATE ON public.test_results
  FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();

CREATE TRIGGER update_subscriptions_updated_at
  BEFORE UPDATE ON public.subscriptions
  FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();
```

---

## 🔍 **خطوات التشخيص**

### **الخطوة 1: فحص الاتصال**
1. اذهب إلى `/database-diagnosis`
2. اضغط على "تشخيص المشاكل"
3. تحقق من نتائج الاتصال

### **الخطوة 2: فحص الجداول**
1. تحقق من وجود الجداول المطلوبة
2. إذا كانت مفقودة، استخدم أوامر SQL أعلاه

### **الخطوة 3: فحص RLS**
1. تحقق من تفعيل RLS
2. تطبيق السياسات المناسبة

### **الخطوة 4: اختبار شامل**
1. اذهب إلى `/database-fix`
2. اضغط على "إصلاح شامل"
3. اتبع التعليمات

---

## 🚀 **الإصلاح السريع**

### **للمشاكل البسيطة:**
1. اذهب إلى `/database-fix`
2. اضغط على "إصلاح سريع"
3. اتبع التعليمات

### **للمشاكل المعقدة:**
1. اذهب إلى `/database-diagnosis`
2. اضغط على "تشخيص المشاكل"
3. راجع التقرير المفصل
4. استخدم `/database-fix` للإصلاح

---

## 📞 **الدعم الفني**

### **إذا فشل الإصلاح التلقائي:**
1. **تحقق من Supabase Dashboard**
   - اذهب إلى https://supabase.com/dashboard
   - تحقق من حالة المشروع
   - راجع logs الأخطاء

2. **تحقق من الإعدادات**
   - URL صحيح
   - API Key صحيح
   - الصلاحيات مناسبة

3. **راجع التوثيق**
   - https://supabase.com/docs
   - دليل RLS
   - دليل المصادقة

### **للحصول على المساعدة:**
- 📧 البريد الإلكتروني: support@sehaty-shifa.com
- 📱 الهاتف: +966 11 123 4567
- 💬 الدردشة المباشرة: متاحة 24/7

---

## ✅ **التحقق من الإصلاح**

### **بعد الإصلاح، تحقق من:**
1. ✅ الاتصال يعمل
2. ✅ الجداول موجودة
3. ✅ RLS مفعل
4. ✅ المصادقة تعمل
5. ✅ البيانات قابلة للقراءة والكتابة

### **اختبار شامل:**
1. اذهب إلى `/database-diagnosis`
2. اضغط على "تشخيص المشاكل"
3. تأكد من نجاح جميع الاختبارات

---

## 🎯 **الخلاصة**

**أدوات الإصلاح متاحة في:**
- 🔍 **التشخيص**: `/database-diagnosis`
- 🔧 **الإصلاح**: `/database-fix`

**النظام جاهز للاستخدام بعد الإصلاح!** 🚀