# 🏠 دليل قاعدة البيانات المحلية

## 📋 **نظرة عامة**

هذا الدليل يوضح كيفية استخدام قاعدة البيانات المحلية في منصة صحتي شفاء بدون الحاجة لـ Supabase.

---

## 🚀 **المزايا**

### **✅ المزايا:**
- 🏠 **محلي تماماً** - لا يحتاج اتصال بالإنترنت
- ⚡ **سريع جداً** - أداء عالي
- 🔒 **آمن** - البيانات محفوظة محلياً
- 💰 **مجاني** - لا توجد تكاليف خادم
- 🛠️ **سهل الإعداد** - لا يحتاج إعدادات معقدة
- 📱 **خفيف** - لا يستهلك موارد كثيرة

### **⚠️ القيود:**
- 📊 **محدود الحجم** - مناسب للتطوير والاختبار
- 👥 **مستخدم واحد** - لا يدعم عدة مستخدمين متزامنين
- 🔄 **لا مزامنة** - البيانات محلية فقط
- 📈 **لا تحليلات متقدمة** - ميزات محدودة

---

## 🛠️ **الإعداد**

### **1. تثبيت المكتبات المطلوبة**
```bash
npm install sqlite3 better-sqlite3 bcryptjs uuid
npm install @types/bcryptjs @types/uuid
```

### **2. إنشاء قاعدة البيانات**
```typescript
import { LocalDatabase } from './src/database/localDatabase';

// إنشاء قاعدة بيانات جديدة
const db = new LocalDatabase({
  dbPath: './database/sehaty-shifa.db',
  enableWAL: true,
  enableForeignKeys: true
});
```

### **3. استخدام API المحلي**
```typescript
import { localApi } from './src/api/localApi';

// تسجيل مستخدم جديد
const response = await localApi.registerUser({
  email: 'user@iq.com',
  password: 'password123',
  fullName: 'اسم المستخدم'
});
```

---

## 📱 **الاستخدام**

### **1. الوصول لقاعدة البيانات المحلية**
```
http://localhost:5173/local-database
```

**الميزات المتاحة:**
- ✅ عرض حالة قاعدة البيانات
- ✅ إحصائيات قاعدة البيانات
- ✅ إدارة قاعدة البيانات
- ✅ تصدير/استيراد البيانات

### **2. تسجيل الدخول المحلي**
```
http://localhost:5173/local-auth
```

**الميزات المتاحة:**
- ✅ تسجيل الدخول
- ✅ إنشاء حساب جديد
- ✅ التحقق من البريد الإلكتروني
- ✅ تشفير كلمات المرور

---

## 🗄️ **هيكل قاعدة البيانات**

### **الجداول المتاحة:**

#### **1. جدول المستخدمين (users)**
```sql
CREATE TABLE users (
  id TEXT PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  full_name TEXT NOT NULL,
  avatar_url TEXT,
  phone TEXT,
  date_of_birth TEXT,
  gender TEXT CHECK (gender IN ('male', 'female', 'other')),
  nationality TEXT,
  address TEXT,
  city TEXT,
  country TEXT DEFAULT 'SA',
  language TEXT DEFAULT 'ar',
  timezone TEXT DEFAULT 'Asia/Riyadh',
  medical_history TEXT,
  allergies TEXT,
  current_medications TEXT,
  emergency_contact_name TEXT,
  emergency_contact_phone TEXT,
  emergency_contact_relation TEXT,
  is_active BOOLEAN DEFAULT 1,
  is_verified BOOLEAN DEFAULT 0,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

#### **2. جدول الفحوصات الطبية (medical_tests)**
```sql
CREATE TABLE medical_tests (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL,
  test_name TEXT NOT NULL,
  test_type TEXT NOT NULL,
  test_category TEXT NOT NULL,
  description TEXT,
  status TEXT DEFAULT 'pending',
  scheduled_date DATETIME,
  completed_date DATETIME,
  lab_name TEXT,
  lab_address TEXT,
  cost REAL,
  payment_status TEXT DEFAULT 'pending',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

#### **3. جدول النتائج (test_results)**
```sql
CREATE TABLE test_results (
  id TEXT PRIMARY KEY,
  test_id TEXT NOT NULL,
  user_id TEXT NOT NULL,
  result_data TEXT NOT NULL,
  ai_analysis TEXT,
  recommendations TEXT,
  health_score INTEGER,
  risk_level TEXT,
  doctor_notes TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (test_id) REFERENCES medical_tests(id) ON DELETE CASCADE,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

#### **4. جدول المقاييس الصحية (health_metrics)**
```sql
CREATE TABLE health_metrics (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL,
  metric_name TEXT NOT NULL,
  metric_value REAL,
  metric_unit TEXT,
  recorded_date DATETIME DEFAULT CURRENT_TIMESTAMP,
  notes TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

#### **5. جدول الإشعارات (notifications)**
```sql
CREATE TABLE notifications (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL,
  title TEXT NOT NULL,
  message TEXT NOT NULL,
  type TEXT DEFAULT 'info',
  is_read BOOLEAN DEFAULT 0,
  action_url TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

#### **6. جدول الاشتراكات (subscriptions)**
```sql
CREATE TABLE subscriptions (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL,
  plan_name TEXT NOT NULL,
  plan_type TEXT NOT NULL,
  status TEXT DEFAULT 'active',
  start_date DATETIME DEFAULT CURRENT_TIMESTAMP,
  end_date DATETIME,
  price REAL,
  payment_method TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

---

## 🔧 **API المحلي**

### **المصادقة:**
```typescript
// تسجيل مستخدم جديد
const response = await localApi.registerUser({
  email: 'user@iq.com',
  password: 'password123',
  fullName: 'اسم المستخدم'
});

// تسجيل الدخول
const response = await localApi.loginUser('user@iq.com', 'password123');

// الحصول على بيانات المستخدم
const response = await localApi.getUser(userId);
```

### **الفحوصات الطبية:**
```typescript
// إنشاء فحص طبي
const response = await localApi.createMedicalTest(userId, {
  testName: 'فحص الدم الشامل',
  testType: 'blood',
  testCategory: 'routine',
  description: 'فحص روتيني للدم'
});

// الحصول على فحوصات المستخدم
const response = await localApi.getUserTests(userId);
```

### **النتائج:**
```typescript
// إنشاء نتيجة فحص
const response = await localApi.createTestResult(userId, {
  testId: 'test-id',
  resultData: { hemoglobin: 14.5, rbc: 4.2 },
  healthScore: 85,
  riskLevel: 'low'
});

// الحصول على نتائج المستخدم
const response = await localApi.getUserResults(userId);
```

### **الإشعارات:**
```typescript
// إنشاء إشعار
const response = await localApi.createNotification(userId, {
  title: 'نتيجة فحص جاهزة',
  message: 'تم الانتهاء من تحليل فحص الدم',
  type: 'success'
});

// الحصول على إشعارات المستخدم
const response = await localApi.getUserNotifications(userId);
```

---

## 🛠️ **أدوات الإدارة**

### **1. SQLite Browser**
- **الرابط**: https://sqlitebrowser.org/
- **الوصف**: أداة رسومية لإدارة قاعدة البيانات
- **المزايا**: واجهة سهلة، عرض البيانات، تنفيذ استعلامات

### **2. DB Browser for SQLite**
- **الرابط**: https://sqlitebrowser.org/
- **الوصف**: أداة مجانية ومفتوحة المصدر
- **المزايا**: متعددة المنصات، سهلة الاستخدام

### **3. SQLite Studio**
- **الرابط**: https://sqlitestudio.pl/
- **الوصف**: أداة متقدمة لإدارة SQLite
- **المزايا**: ميزات متقدمة، دعم الإضافات

---

## 📊 **الإحصائيات**

### **عرض الإحصائيات:**
```typescript
// الحصول على إحصائيات عامة
const stats = await localApi.getStats();
console.log(stats);
// {
//   users: 5,
//   tests: 12,
//   results: 8,
//   notifications: 15
// }
```

### **معلومات قاعدة البيانات:**
```typescript
// الحصول على معلومات قاعدة البيانات
const info = await localApi.getDatabaseInfo();
console.log(info);
// {
//   path: './database/sehaty-shifa.db',
//   size: 1024000,
//   lastModified: '2024-01-15T10:30:00.000Z'
// }
```

---

## 🔒 **الأمان**

### **تشفير كلمات المرور:**
- ✅ استخدام bcryptjs للتشفير
- ✅ salt rounds: 10
- ✅ hash آمن ومقاوم للكسر

### **التحقق من البيانات:**
- ✅ التحقق من صحة البريد الإلكتروني
- ✅ التحقق من قوة كلمة المرور
- ✅ التحقق من صحة البيانات المدخلة

### **حماية قاعدة البيانات:**
- ✅ المفاتيح الخارجية مفعلة
- ✅ فهارس محسنة للأداء
- ✅ WAL mode للأداء والموثوقية

---

## 🚀 **النشر**

### **للإنتاج:**
1. **استخدام PostgreSQL** - قاعدة بيانات أقوى
2. **نسخ احتياطية منتظمة** - حماية البيانات
3. **مراقبة الأداء** - تحسين الاستعلامات
4. **تحديثات أمنية** - حماية من الثغرات

### **للاختبار:**
1. **SQLite محلي** - سريع وخفيف
2. **بيانات تجريبية** - اختبار الميزات
3. **نسخ احتياطية** - استعادة البيانات

---

## 📞 **الدعم الفني**

### **للمساعدة:**
- 📧 البريد الإلكتروني: support@sehaty-shifa.com
- 📱 الهاتف: +966 11 123 4567
- 💬 الدردشة المباشرة: متاحة 24/7

### **الموارد المفيدة:**
- 📚 SQLite Documentation: https://sqlite.org/docs.html
- 🛠️ SQLite Browser: https://sqlitebrowser.org/
- 📖 SQLite Tutorial: https://sqlitetutorial.net/

---

## 🎯 **الخلاصة**

**قاعدة البيانات المحلية مثالية لـ:**
- 🧪 **التطوير والاختبار**
- 🏠 **الاستخدام الشخصي**
- 📱 **التطبيقات الصغيرة**
- 🔒 **البيانات الحساسة**

**النظام جاهز للاستخدام المحلي!** 🚀🏠
