// نظام قاعدة البيانات المحلية باستخدام SQLite
import Database from 'better-sqlite3';
import path from 'path';
import fs from 'fs';

export interface LocalDatabaseConfig {
  dbPath: string;
  enableWAL: boolean;
  enableForeignKeys: boolean;
}

export class LocalDatabase {
  private db: Database.Database;
  private config: LocalDatabaseConfig;

  constructor(config: Partial<LocalDatabaseConfig> = {}) {
    this.config = {
      dbPath: config.dbPath || path.join(process.cwd(), 'database', 'sehaty-shifa.db'),
      enableWAL: config.enableWAL ?? true,
      enableForeignKeys: config.enableForeignKeys ?? true,
    };

    // إنشاء مجلد قاعدة البيانات إذا لم يكن موجوداً
    const dbDir = path.dirname(this.config.dbPath);
    if (!fs.existsSync(dbDir)) {
      fs.mkdirSync(dbDir, { recursive: true });
    }

    // إنشاء اتصال قاعدة البيانات
    this.db = new Database(this.config.dbPath);
    
    // تفعيل المفاتيح الخارجية
    if (this.config.enableForeignKeys) {
      this.db.pragma('foreign_keys = ON');
    }

    // تفعيل WAL mode للأداء
    if (this.config.enableWAL) {
      this.db.pragma('journal_mode = WAL');
    }

    // إنشاء الجداول
    this.initializeTables();
  }

  private initializeTables() {
    try {
      // إنشاء جدول المستخدمين
      this.db.exec(`
        CREATE TABLE IF NOT EXISTS users (
          id TEXT PRIMARY KEY,
          email TEXT UNIQUE NOT NULL,
          password_hash TEXT NOT NULL,
          full_name TEXT,
          is_active INTEGER DEFAULT 1,
          is_admin INTEGER DEFAULT 0,
          created_at TEXT DEFAULT (datetime('now')),
          updated_at TEXT DEFAULT (datetime('now')),
          timezone TEXT DEFAULT 'Asia/Baghdad',
          language TEXT DEFAULT 'ar'
        )
      `);

      // إنشاء جدول الفحوصات الطبية
      this.db.exec(`
        CREATE TABLE IF NOT EXISTS medical_tests (
          id TEXT PRIMARY KEY,
          user_id TEXT NOT NULL,
          test_name TEXT NOT NULL,
          test_type TEXT NOT NULL,
          test_category TEXT NOT NULL,
          description TEXT,
          status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'in_progress', 'completed', 'cancelled')),
          scheduled_date DATETIME,
          completed_date DATETIME,
          lab_name TEXT,
          lab_address TEXT,
          cost REAL,
          payment_status TEXT DEFAULT 'pending' CHECK (payment_status IN ('pending', 'paid', 'refunded')),
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
      `);

      // إنشاء جدول النتائج
      this.db.exec(`
        CREATE TABLE IF NOT EXISTS test_results (
          id TEXT PRIMARY KEY,
          test_id TEXT NOT NULL,
          user_id TEXT NOT NULL,
          result_data TEXT NOT NULL,
          ai_analysis TEXT,
          recommendations TEXT,
          health_score INTEGER CHECK (health_score >= 0 AND health_score <= 100),
          risk_level TEXT CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
          doctor_notes TEXT,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (test_id) REFERENCES medical_tests(id) ON DELETE CASCADE,
          FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
      `);

      // إنشاء جدول المقاييس الصحية
      this.db.exec(`
        CREATE TABLE IF NOT EXISTS health_metrics (
          id TEXT PRIMARY KEY,
          user_id TEXT NOT NULL,
          metric_name TEXT NOT NULL,
          metric_value REAL,
          metric_unit TEXT,
          recorded_date DATETIME DEFAULT CURRENT_TIMESTAMP,
          notes TEXT,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
      `);

      // إنشاء جدول الإشعارات
      this.db.exec(`
        CREATE TABLE IF NOT EXISTS notifications (
          id TEXT PRIMARY KEY,
          user_id TEXT NOT NULL,
          title TEXT NOT NULL,
          message TEXT NOT NULL,
          type TEXT DEFAULT 'info' CHECK (type IN ('info', 'success', 'warning', 'error')),
          is_read BOOLEAN DEFAULT 0,
          action_url TEXT,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
      `);

      // إنشاء جدول الاشتراكات
      this.db.exec(`
        CREATE TABLE IF NOT EXISTS subscriptions (
          id TEXT PRIMARY KEY,
          user_id TEXT NOT NULL,
          plan_name TEXT NOT NULL,
          plan_type TEXT NOT NULL,
          status TEXT DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'cancelled', 'expired')),
          start_date DATETIME DEFAULT CURRENT_TIMESTAMP,
          end_date DATETIME,
          price REAL,
          payment_method TEXT,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
      `);

      // إنشاء الفهارس
      this.createIndexes();

      console.log('✅ تم إنشاء قاعدة البيانات المحلية بنجاح');
    } catch (error) {
      console.error('❌ خطأ في إنشاء قاعدة البيانات:', error);
      throw error;
    }
  }

  private createIndexes() {
    const indexes = [
      'CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);',
      'CREATE INDEX IF NOT EXISTS idx_medical_tests_user_id ON medical_tests(user_id);',
      'CREATE INDEX IF NOT EXISTS idx_medical_tests_status ON medical_tests(status);',
      'CREATE INDEX IF NOT EXISTS idx_test_results_user_id ON test_results(user_id);',
      'CREATE INDEX IF NOT EXISTS idx_test_results_test_id ON test_results(test_id);',
      'CREATE INDEX IF NOT EXISTS idx_health_metrics_user_id ON health_metrics(user_id);',
      'CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON notifications(user_id);',
      'CREATE INDEX IF NOT EXISTS idx_notifications_created_at ON notifications(created_at);',
      'CREATE INDEX IF NOT EXISTS idx_notifications_is_read ON notifications(is_read);',
      'CREATE INDEX IF NOT EXISTS idx_subscriptions_user_id ON subscriptions(user_id);',
      'CREATE INDEX IF NOT EXISTS idx_subscriptions_status ON subscriptions(status);'
    ];

    indexes.forEach(index => {
      this.db.exec(index);
    });
  }

  // إنشاء مستخدم جديد
  createUser(userData: {
    id: string;
    email: string;
    passwordHash: string;
    fullName: string;
    avatarUrl?: string;
    phone?: string;
  }) {
    const stmt = this.db.prepare(`
      INSERT INTO users (id, email, password_hash, full_name, avatar_url, phone)
      VALUES (?, ?, ?, ?, ?, ?)
    `);
    
    return stmt.run(
      userData.id,
      userData.email,
      userData.passwordHash,
      userData.fullName,
      userData.avatarUrl || null,
      userData.phone || null
    );
  }

  // البحث عن مستخدم بالبريد الإلكتروني
  findUserByEmail(email: string) {
    const stmt = this.db.prepare('SELECT * FROM users WHERE email = ?');
    return stmt.get(email);
  }

  // البحث عن مستخدم بالمعرف
  findUserById(id: string) {
    const stmt = this.db.prepare('SELECT * FROM users WHERE id = ?');
    return stmt.get(id);
  }

  // تحديث مستخدم
  updateUser(id: string, updates: Partial<{
    fullName: string;
    avatarUrl: string;
    phone: string;
    dateOfBirth: string;
    gender: string;
    address: string;
    city: string;
    medicalHistory: string;
    allergies: string;
    currentMedications: string;
    emergencyContactName: string;
    emergencyContactPhone: string;
  }>) {
    const fields = Object.keys(updates).map(key => `${key} = ?`).join(', ');
    const values = Object.values(updates);
    values.push(id);

    const stmt = this.db.prepare(`
      UPDATE users 
      SET ${fields}, updated_at = CURRENT_TIMESTAMP 
      WHERE id = ?
    `);
    
    return stmt.run(...values);
  }

  // إنشاء فحص طبي
  createMedicalTest(testData: {
    id: string;
    userId: string;
    testName: string;
    testType: string;
    testCategory: string;
    description?: string;
    scheduledDate?: string;
    labName?: string;
    labAddress?: string;
    cost?: number;
  }) {
    const stmt = this.db.prepare(`
      INSERT INTO medical_tests (
        id, user_id, test_name, test_type, test_category, description,
        scheduled_date, lab_name, lab_address, cost
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    `);
    
    return stmt.run(
      testData.id,
      testData.userId,
      testData.testName,
      testData.testType,
      testData.testCategory,
      testData.description || null,
      testData.scheduledDate || null,
      testData.labName || null,
      testData.labAddress || null,
      testData.cost || null
    );
  }

  // الحصول على فحوصات المستخدم
  getUserTests(userId: string) {
    const stmt = this.db.prepare(`
      SELECT * FROM medical_tests 
      WHERE user_id = ? 
      ORDER BY created_at DESC
    `);
    return stmt.all(userId);
  }

  // إنشاء نتيجة فحص
  createTestResult(resultData: {
    id: string;
    testId: string;
    userId: string;
    resultData: string;
    aiAnalysis?: string;
    recommendations?: string;
    healthScore?: number;
    riskLevel?: string;
    doctorNotes?: string;
  }) {
    const stmt = this.db.prepare(`
      INSERT INTO test_results (
        id, test_id, user_id, result_data, ai_analysis, recommendations,
        health_score, risk_level, doctor_notes
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    `);
    
    return stmt.run(
      resultData.id,
      resultData.testId,
      resultData.userId,
      resultData.resultData,
      resultData.aiAnalysis || null,
      resultData.recommendations || null,
      resultData.healthScore || null,
      resultData.riskLevel || null,
      resultData.doctorNotes || null
    );
  }

  // الحصول على نتائج المستخدم
  getUserResults(userId: string) {
    const stmt = this.db.prepare(`
      SELECT tr.*, mt.test_name, mt.test_type 
      FROM test_results tr
      JOIN medical_tests mt ON tr.test_id = mt.id
      WHERE tr.user_id = ? 
      ORDER BY tr.created_at DESC
    `);
    return stmt.all(userId);
  }

  // إنشاء إشعار
  createNotification(notificationData: {
    id: string;
    userId: string;
    title: string;
    message: string;
    type?: string;
    actionUrl?: string;
  }) {
    const stmt = this.db.prepare(`
      INSERT INTO notifications (id, user_id, title, message, type, action_url)
      VALUES (?, ?, ?, ?, ?, ?)
    `);
    
    return stmt.run(
      notificationData.id,
      notificationData.userId,
      notificationData.title,
      notificationData.message,
      notificationData.type || 'info',
      notificationData.actionUrl || null
    );
  }

  // الحصول على إشعارات المستخدم
  getUserNotifications(userId: string) {
    const stmt = this.db.prepare(`
      SELECT * FROM notifications 
      WHERE user_id = ? 
      ORDER BY created_at DESC
    `);
    return stmt.all(userId);
  }

  // تحديث حالة الإشعار
  markNotificationAsRead(notificationId: string) {
    const stmt = this.db.prepare(`
      UPDATE notifications 
      SET is_read = 1 
      WHERE id = ?
    `);
    return stmt.run(notificationId);
  }

  // إنشاء مقياس صحي
  createHealthMetric(metricData: {
    id: string;
    userId: string;
    metricName: string;
    metricValue: number;
    metricUnit?: string;
    notes?: string;
  }) {
    const stmt = this.db.prepare(`
      INSERT INTO health_metrics (id, user_id, metric_name, metric_value, metric_unit, notes)
      VALUES (?, ?, ?, ?, ?, ?)
    `);
    
    return stmt.run(
      metricData.id,
      metricData.userId,
      metricData.metricName,
      metricData.metricValue,
      metricData.metricUnit || null,
      metricData.notes || null
    );
  }

  // الحصول على مقاييس المستخدم
  getUserHealthMetrics(userId: string) {
    const stmt = this.db.prepare(`
      SELECT * FROM health_metrics 
      WHERE user_id = ? 
      ORDER BY recorded_date DESC
    `);
    return stmt.all(userId);
  }

  // إحصائيات عامة
  getStats() {
    const userCount = this.db.prepare('SELECT COUNT(*) as count FROM users').get();
    const testCount = this.db.prepare('SELECT COUNT(*) as count FROM medical_tests').get();
    const resultCount = this.db.prepare('SELECT COUNT(*) as count FROM test_results').get();
    const notificationCount = this.db.prepare('SELECT COUNT(*) as count FROM notifications').get();

    return {
      users: userCount.count,
      tests: testCount.count,
      results: resultCount.count,
      notifications: notificationCount.count
    };
  }

  // إغلاق قاعدة البيانات
  close() {
    this.db.close();
  }

  // الحصول على معلومات قاعدة البيانات
  getDatabaseInfo() {
    return {
      path: this.config.dbPath,
      size: fs.statSync(this.config.dbPath).size,
      lastModified: fs.statSync(this.config.dbPath).mtime
    };
  }
}

// إنشاء instance عام
export const localDB = new LocalDatabase();
