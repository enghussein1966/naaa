#!/usr/bin/env node

/**
 * إعداد قاعدة البيانات المحلية
 * سكريبت لإعداد قاعدة البيانات المحلية بدون Supabase
 */

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

console.log('🚀 بدء إعداد قاعدة البيانات المحلية...\n');

// إنشاء مجلد قاعدة البيانات
const dbDir = path.join(process.cwd(), 'database');
if (!fs.existsSync(dbDir)) {
  fs.mkdirSync(dbDir, { recursive: true });
  console.log('✅ تم إنشاء مجلد قاعدة البيانات');
}

// إنشاء ملف قاعدة البيانات
const dbPath = path.join(dbDir, 'sehaty-shifa.db');
if (!fs.existsSync(dbPath)) {
  // إنشاء ملف قاعدة البيانات فارغ
  fs.writeFileSync(dbPath, '');
  console.log('✅ تم إنشاء ملف قاعدة البيانات');
}

// إنشاء ملف إعدادات
const configPath = path.join(dbDir, 'config.json');
const config = {
  database: {
    type: 'sqlite',
    path: dbPath,
    enableWAL: true,
    enableForeignKeys: true
  },
  auth: {
    bcryptRounds: 10,
    sessionTimeout: 24 * 60 * 60 * 1000 // 24 ساعة
  },
  features: {
    enableNotifications: true,
    enableHealthMetrics: true,
    enableTestResults: true,
    enableSubscriptions: true
  },
  created: new Date().toISOString(),
  version: '1.0.0'
};

fs.writeFileSync(configPath, JSON.stringify(config, null, 2));
console.log('✅ تم إنشاء ملف الإعدادات');

// إنشاء ملف README
const readmePath = path.join(dbDir, 'README.md');
const readmeContent = `# قاعدة البيانات المحلية

## معلومات قاعدة البيانات
- **النوع**: SQLite 3
- **الموقع**: ${dbPath}
- **الحالة**: نشط
- **تاريخ الإنشاء**: ${new Date().toLocaleString('ar-IQ')}

## الجداول المتاحة
- \`users\` - المستخدمين
- \`medical_tests\` - الفحوصات الطبية
- \`test_results\` - نتائج الفحوصات
- \`health_metrics\` - المقاييس الصحية
- \`notifications\` - الإشعارات
- \`subscriptions\` - الاشتراكات

## الأدوات الموصى بها
- [DB Browser for SQLite](https://sqlitebrowser.org/)
- [SQLite Studio](https://sqlitestudio.pl/)

## النسخ الاحتياطية
يُنصح بإنشاء نسخ احتياطية منتظمة من ملف قاعدة البيانات.

## الدعم
للحصول على المساعدة، راجع ملف LOCAL_DATABASE_GUIDE.md
`;

fs.writeFileSync(readmePath, readmeContent);
console.log('✅ تم إنشاء ملف README');

// إنشاء ملف بيانات تجريبية
const sampleDataPath = path.join(dbDir, 'sample_data.sql');
const sampleDataContent = `-- بيانات تجريبية لقاعدة البيانات المحلية
-- يمكن تشغيل هذا الملف في SQLite Browser

-- إدراج مستخدم تجريبي
INSERT INTO users (id, email, password_hash, full_name, is_active, is_verified) VALUES
('00000000-0000-0000-0000-000000000001', 'admin@iq.com', '$2a$10$example_hash', 'مدير النظام', 1, 1),
('00000000-0000-0000-0000-000000000002', 'doctor@iq.com', '$2a$10$example_hash', 'د. أحمد محمد', 1, 1),
('00000000-0000-0000-0000-000000000003', 'patient@iq.com', '$2a$10$example_hash', 'مريض تجريبي', 1, 1);

-- إدراج فحص طبي تجريبي
INSERT INTO medical_tests (id, user_id, test_name, test_type, test_category, status) VALUES
('test-001', '00000000-0000-0000-0000-000000000003', 'فحص الدم الشامل', 'blood', 'routine', 'completed'),
('test-002', '00000000-0000-0000-0000-000000000003', 'فحص البول', 'urine', 'routine', 'pending');

-- إدراج نتيجة تجريبية
INSERT INTO test_results (id, test_id, user_id, result_data, health_score, risk_level) VALUES
('result-001', 'test-001', '00000000-0000-0000-0000-000000000003', 
 '{"hemoglobin": 14.5, "rbc": 4.2, "wbc": 7000}', 85, 'low');

-- إدراج إشعار تجريبي
INSERT INTO notifications (id, user_id, title, message, type) VALUES
('notif-001', '00000000-0000-0000-0000-000000000003', 'نتيجة فحص جاهزة', 
 'تم الانتهاء من تحليل فحص الدم الشامل', 'success');

-- إدراج مقياس صحي تجريبي
INSERT INTO health_metrics (id, user_id, metric_name, metric_value, metric_unit) VALUES
('metric-001', '00000000-0000-0000-0000-000000000003', 'الوزن', 70.5, 'kg'),
('metric-002', '00000000-0000-0000-0000-000000000003', 'الطول', 175, 'cm');
`;

fs.writeFileSync(sampleDataPath, sampleDataContent);
console.log('✅ تم إنشاء ملف البيانات التجريبية');

console.log('\n🎉 تم إعداد قاعدة البيانات المحلية بنجاح!');
console.log('\n📁 الملفات المنشأة:');
console.log(`   - ${dbPath}`);
console.log(`   - ${configPath}`);
console.log(`   - ${readmePath}`);
console.log(`   - ${sampleDataPath}`);

console.log('\n🚀 الخطوات التالية:');
console.log('   1. اذهب إلى http://localhost:5173/local-database');
console.log('   2. تحقق من حالة قاعدة البيانات');
console.log('   3. اذهب إلى http://localhost:5173/local-auth');
console.log('   4. أنشئ حساب جديد أو سجل الدخول');

console.log('\n📚 للمزيد من المعلومات:');
console.log('   - راجع ملف LOCAL_DATABASE_GUIDE.md');
console.log('   - استخدم DB Browser for SQLite لإدارة قاعدة البيانات');

console.log('\n✅ النظام جاهز للاستخدام المحلي!');
