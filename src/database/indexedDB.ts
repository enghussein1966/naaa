// نظام قاعدة البيانات المحلية باستخدام IndexedDB
// يعمل في المتصفح بدون الحاجة لـ Node.js

export interface IndexedDBConfig {
  dbName: string;
  version: number;
}

export interface User {
  id: string;
  email: string;
  passwordHash: string;
  fullName: string;
  avatarUrl?: string;
  phone?: string;
  dateOfBirth?: string;
  gender?: string;
  address?: string;
  city?: string;
  medicalHistory?: string;
  allergies?: string;
  currentMedications?: string;
  emergencyContactName?: string;
  emergencyContactPhone?: string;
  isActive: boolean;
  isVerified: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface MedicalTest {
  id: string;
  userId: string;
  testName: string;
  testType: string;
  testCategory: string;
  description?: string;
  status: 'pending' | 'in_progress' | 'completed' | 'cancelled';
  scheduledDate?: string;
  completedDate?: string;
  labName?: string;
  labAddress?: string;
  cost?: number;
  paymentStatus: 'pending' | 'paid' | 'refunded';
  createdAt: string;
  updatedAt: string;
}

export interface TestResult {
  id: string;
  testId: string;
  userId: string;
  resultData: any;
  aiAnalysis?: any;
  recommendations?: string[];
  healthScore?: number;
  riskLevel?: 'low' | 'medium' | 'high' | 'critical';
  doctorNotes?: string;
  createdAt: string;
  updatedAt: string;
}

export interface HealthMetric {
  id: string;
  userId: string;
  metricName: string;
  metricValue: number;
  metricUnit?: string;
  recordedDate: string;
  notes?: string;
  createdAt: string;
}

export interface Notification {
  id: string;
  userId: string;
  title: string;
  message: string;
  type: 'info' | 'success' | 'warning' | 'error';
  isRead: boolean;
  actionUrl?: string;
  createdAt: string;
}

export interface Subscription {
  id: string;
  userId: string;
  planName: string;
  planType: string;
  status: 'active' | 'inactive' | 'cancelled' | 'expired';
  startDate: string;
  endDate?: string;
  price?: number;
  paymentMethod?: string;
  createdAt: string;
  updatedAt: string;
}

export class IndexedDBDatabase {
  private db: IDBDatabase | null = null;
  private config: IndexedDBConfig;

  constructor(config: Partial<IndexedDBConfig> = {}) {
    this.config = {
      dbName: config.dbName || 'SehatyShifaDB',
      version: config.version || 1,
    };
  }

  async initialize(): Promise<void> {
    return new Promise((resolve, reject) => {
      const request = indexedDB.open(this.config.dbName, this.config.version);

      request.onerror = () => {
        reject(new Error('فشل في فتح قاعدة البيانات'));
      };

      request.onsuccess = () => {
        this.db = request.result;
        resolve();
      };

      request.onupgradeneeded = (event) => {
        const db = (event.target as IDBOpenDBRequest).result;
        
        // إنشاء جداول البيانات
        this.createObjectStores(db);
      };
    });
  }

  private createObjectStores(db: IDBDatabase): void {
    // جدول المستخدمين
    if (!db.objectStoreNames.contains('users')) {
      const userStore = db.createObjectStore('users', { keyPath: 'id' });
      userStore.createIndex('email', 'email', { unique: true });
      userStore.createIndex('isActive', 'isActive');
    }

    // جدول الفحوصات الطبية
    if (!db.objectStoreNames.contains('medical_tests')) {
      const testStore = db.createObjectStore('medical_tests', { keyPath: 'id' });
      testStore.createIndex('userId', 'userId');
      testStore.createIndex('status', 'status');
      testStore.createIndex('createdAt', 'createdAt');
    }

    // جدول النتائج
    if (!db.objectStoreNames.contains('test_results')) {
      const resultStore = db.createObjectStore('test_results', { keyPath: 'id' });
      resultStore.createIndex('testId', 'testId');
      resultStore.createIndex('userId', 'userId');
      resultStore.createIndex('createdAt', 'createdAt');
    }

    // جدول المقاييس الصحية
    if (!db.objectStoreNames.contains('health_metrics')) {
      const metricStore = db.createObjectStore('health_metrics', { keyPath: 'id' });
      metricStore.createIndex('userId', 'userId');
      metricStore.createIndex('metricName', 'metricName');
      metricStore.createIndex('recordedDate', 'recordedDate');
    }

    // جدول الإشعارات
    if (!db.objectStoreNames.contains('notifications')) {
      const notificationStore = db.createObjectStore('notifications', { keyPath: 'id' });
      notificationStore.createIndex('userId', 'userId');
      notificationStore.createIndex('isRead', 'isRead');
      notificationStore.createIndex('createdAt', 'createdAt');
    }

    // جدول الاشتراكات
    if (!db.objectStoreNames.contains('subscriptions')) {
      const subscriptionStore = db.createObjectStore('subscriptions', { keyPath: 'id' });
      subscriptionStore.createIndex('userId', 'userId');
      subscriptionStore.createIndex('status', 'status');
      subscriptionStore.createIndex('createdAt', 'createdAt');
    }
  }

  // إنشاء مستخدم جديد
  async createUser(userData: Omit<User, 'createdAt' | 'updatedAt'>): Promise<void> {
    if (!this.db) throw new Error('قاعدة البيانات غير متصلة');

    const user: User = {
      ...userData,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    };

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['users'], 'readwrite');
      const store = transaction.objectStore('users');
      const request = store.add(user);

      request.onsuccess = () => resolve();
      request.onerror = () => reject(new Error('فشل في إنشاء المستخدم'));
    });
  }

  // البحث عن مستخدم بالبريد الإلكتروني
  async findUserByEmail(email: string): Promise<User | null> {
    if (!this.db) throw new Error('قاعدة البيانات غير متصلة');

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['users'], 'readonly');
      const store = transaction.objectStore('users');
      const index = store.index('email');
      const request = index.get(email);

      request.onsuccess = () => {
        resolve(request.result || null);
      };
      request.onerror = () => reject(new Error('فشل في البحث عن المستخدم'));
    });
  }

  // البحث عن مستخدم بالمعرف
  async findUserById(id: string): Promise<User | null> {
    if (!this.db) throw new Error('قاعدة البيانات غير متصلة');

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['users'], 'readonly');
      const store = transaction.objectStore('users');
      const request = store.get(id);

      request.onsuccess = () => {
        resolve(request.result || null);
      };
      request.onerror = () => reject(new Error('فشل في البحث عن المستخدم'));
    });
  }

  // تحديث مستخدم
  async updateUser(id: string, updates: Partial<User>): Promise<void> {
    if (!this.db) throw new Error('قاعدة البيانات غير متصلة');

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['users'], 'readwrite');
      const store = transaction.objectStore('users');
      const getRequest = store.get(id);

      getRequest.onsuccess = () => {
        const user = getRequest.result;
        if (user) {
          const updatedUser = { ...user, ...updates, updatedAt: new Date().toISOString() };
          const putRequest = store.put(updatedUser);
          putRequest.onsuccess = () => resolve();
          putRequest.onerror = () => reject(new Error('فشل في تحديث المستخدم'));
        } else {
          reject(new Error('المستخدم غير موجود'));
        }
      };
      getRequest.onerror = () => reject(new Error('فشل في الحصول على المستخدم'));
    });
  }

  // إنشاء فحص طبي
  async createMedicalTest(testData: Omit<MedicalTest, 'createdAt' | 'updatedAt'>): Promise<void> {
    if (!this.db) throw new Error('قاعدة البيانات غير متصلة');

    const test: MedicalTest = {
      ...testData,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    };

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['medical_tests'], 'readwrite');
      const store = transaction.objectStore('medical_tests');
      const request = store.add(test);

      request.onsuccess = () => resolve();
      request.onerror = () => reject(new Error('فشل في إنشاء الفحص'));
    });
  }

  // الحصول على فحوصات المستخدم
  async getUserTests(userId: string): Promise<MedicalTest[]> {
    if (!this.db) throw new Error('قاعدة البيانات غير متصلة');

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['medical_tests'], 'readonly');
      const store = transaction.objectStore('medical_tests');
      const index = store.index('userId');
      const request = index.getAll(userId);

      request.onsuccess = () => {
        const tests = request.result.sort((a, b) => 
          new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime()
        );
        resolve(tests);
      };
      request.onerror = () => reject(new Error('فشل في الحصول على الفحوصات'));
    });
  }

  // إنشاء نتيجة فحص
  async createTestResult(resultData: Omit<TestResult, 'createdAt' | 'updatedAt'>): Promise<void> {
    if (!this.db) throw new Error('قاعدة البيانات غير متصلة');

    const result: TestResult = {
      ...resultData,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    };

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['test_results'], 'readwrite');
      const store = transaction.objectStore('test_results');
      const request = store.add(result);

      request.onsuccess = () => resolve();
      request.onerror = () => reject(new Error('فشل في إنشاء النتيجة'));
    });
  }

  // الحصول على نتائج المستخدم
  async getUserResults(userId: string): Promise<TestResult[]> {
    if (!this.db) throw new Error('قاعدة البيانات غير متصلة');

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['test_results'], 'readonly');
      const store = transaction.objectStore('test_results');
      const index = store.index('userId');
      const request = index.getAll(userId);

      request.onsuccess = () => {
        const results = request.result.sort((a, b) => 
          new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime()
        );
        resolve(results);
      };
      request.onerror = () => reject(new Error('فشل في الحصول على النتائج'));
    });
  }

  // إنشاء إشعار
  async createNotification(notificationData: Omit<Notification, 'createdAt'>): Promise<void> {
    if (!this.db) throw new Error('قاعدة البيانات غير متصلة');

    const notification: Notification = {
      ...notificationData,
      createdAt: new Date().toISOString(),
    };

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['notifications'], 'readwrite');
      const store = transaction.objectStore('notifications');
      const request = store.add(notification);

      request.onsuccess = () => resolve();
      request.onerror = () => reject(new Error('فشل في إنشاء الإشعار'));
    });
  }

  // الحصول على إشعارات المستخدم
  async getUserNotifications(userId: string): Promise<Notification[]> {
    if (!this.db) throw new Error('قاعدة البيانات غير متصلة');

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['notifications'], 'readonly');
      const store = transaction.objectStore('notifications');
      const index = store.index('userId');
      const request = index.getAll(userId);

      request.onsuccess = () => {
        const notifications = request.result.sort((a, b) => 
          new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime()
        );
        resolve(notifications);
      };
      request.onerror = () => reject(new Error('فشل في الحصول على الإشعارات'));
    });
  }

  // تحديث حالة الإشعار
  async markNotificationAsRead(notificationId: string): Promise<void> {
    if (!this.db) throw new Error('قاعدة البيانات غير متصلة');

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['notifications'], 'readwrite');
      const store = transaction.objectStore('notifications');
      const getRequest = store.get(notificationId);

      getRequest.onsuccess = () => {
        const notification = getRequest.result;
        if (notification) {
          notification.isRead = true;
          const putRequest = store.put(notification);
          putRequest.onsuccess = () => resolve();
          putRequest.onerror = () => reject(new Error('فشل في تحديث الإشعار'));
        } else {
          reject(new Error('الإشعار غير موجود'));
        }
      };
      getRequest.onerror = () => reject(new Error('فشل في الحصول على الإشعار'));
    });
  }

  // إنشاء مقياس صحي
  async createHealthMetric(metricData: Omit<HealthMetric, 'createdAt'>): Promise<void> {
    if (!this.db) throw new Error('قاعدة البيانات غير متصلة');

    const metric: HealthMetric = {
      ...metricData,
      createdAt: new Date().toISOString(),
    };

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['health_metrics'], 'readwrite');
      const store = transaction.objectStore('health_metrics');
      const request = store.add(metric);

      request.onsuccess = () => resolve();
      request.onerror = () => reject(new Error('فشل في إنشاء المقياس'));
    });
  }

  // الحصول على مقاييس المستخدم
  async getUserHealthMetrics(userId: string): Promise<HealthMetric[]> {
    if (!this.db) throw new Error('قاعدة البيانات غير متصلة');

    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['health_metrics'], 'readonly');
      const store = transaction.objectStore('health_metrics');
      const index = store.index('userId');
      const request = index.getAll(userId);

      request.onsuccess = () => {
        const metrics = request.result.sort((a, b) => 
          new Date(b.recordedDate).getTime() - new Date(a.recordedDate).getTime()
        );
        resolve(metrics);
      };
      request.onerror = () => reject(new Error('فشل في الحصول على المقاييس'));
    });
  }

  // إحصائيات عامة
  async getStats(): Promise<{
    users: number;
    tests: number;
    results: number;
    notifications: number;
  }> {
    if (!this.db) throw new Error('قاعدة البيانات غير متصلة');

    const [users, tests, results, notifications] = await Promise.all([
      this.getCount('users'),
      this.getCount('medical_tests'),
      this.getCount('test_results'),
      this.getCount('notifications')
    ]);

    return { users, tests, results, notifications };
  }

  private async getCount(storeName: string): Promise<number> {
    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction([storeName], 'readonly');
      const store = transaction.objectStore(storeName);
      const request = store.count();

      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(new Error(`فشل في الحصول على عدد ${storeName}`));
    });
  }

  // إغلاق قاعدة البيانات
  close(): void {
    if (this.db) {
      this.db.close();
      this.db = null;
    }
  }
}

// إنشاء instance عام
export const indexedDB = new IndexedDBDatabase();
