// نظام قاعدة البيانات المحلية باستخدام localStorage
// يعمل في جميع المتصفحات بدون مشاكل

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

export class LocalStorageDatabase {
  private dbName: string;

  constructor(dbName: string = 'SehatyShifaDB') {
    this.dbName = dbName;
  }

  // إنشاء مستخدم جديد
  async createUser(userData: Omit<User, 'createdAt' | 'updatedAt'>): Promise<void> {
    const user: User = {
      ...userData,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    };

    const users = this.getUsers();
    
    // التحقق من عدم وجود مستخدم بنفس البريد الإلكتروني
    const existingUser = users.find(u => u.email === user.email);
    if (existingUser) {
      throw new Error('البريد الإلكتروني مسجل مسبقاً');
    }

    users.push(user);
    this.saveUsers(users);
  }

  // البحث عن مستخدم بالبريد الإلكتروني
  async findUserByEmail(email: string): Promise<User | null> {
    const users = this.getUsers();
    return users.find(user => user.email === email) || null;
  }

  // البحث عن مستخدم بالمعرف
  async findUserById(id: string): Promise<User | null> {
    const users = this.getUsers();
    return users.find(user => user.id === id) || null;
  }

  // تحديث مستخدم
  async updateUser(id: string, updates: Partial<User>): Promise<void> {
    const users = this.getUsers();
    const userIndex = users.findIndex(user => user.id === id);
    
    if (userIndex === -1) {
      throw new Error('المستخدم غير موجود');
    }

    users[userIndex] = {
      ...users[userIndex],
      ...updates,
      updatedAt: new Date().toISOString(),
    };

    this.saveUsers(users);
  }

  // إنشاء فحص طبي
  async createMedicalTest(testData: Omit<MedicalTest, 'createdAt' | 'updatedAt'>): Promise<void> {
    const test: MedicalTest = {
      ...testData,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    };

    const tests = this.getMedicalTests();
    tests.push(test);
    this.saveMedicalTests(tests);
  }

  // الحصول على فحوصات المستخدم
  async getUserTests(userId: string): Promise<MedicalTest[]> {
    const tests = this.getMedicalTests();
    return tests
      .filter(test => test.userId === userId)
      .sort((a, b) => new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime());
  }

  // إنشاء نتيجة فحص
  async createTestResult(resultData: Omit<TestResult, 'createdAt' | 'updatedAt'>): Promise<void> {
    const result: TestResult = {
      ...resultData,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    };

    const results = this.getTestResults();
    results.push(result);
    this.saveTestResults(results);
  }

  // الحصول على نتائج المستخدم
  async getUserResults(userId: string): Promise<TestResult[]> {
    const results = this.getTestResults();
    return results
      .filter(result => result.userId === userId)
      .sort((a, b) => new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime());
  }

  // إنشاء إشعار
  async createNotification(notificationData: Omit<Notification, 'createdAt'>): Promise<void> {
    const notification: Notification = {
      ...notificationData,
      createdAt: new Date().toISOString(),
    };

    const notifications = this.getNotifications();
    notifications.push(notification);
    this.saveNotifications(notifications);
  }

  // الحصول على إشعارات المستخدم
  async getUserNotifications(userId: string): Promise<Notification[]> {
    const notifications = this.getNotifications();
    return notifications
      .filter(notification => notification.userId === userId)
      .sort((a, b) => new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime());
  }

  // تحديث حالة الإشعار
  async markNotificationAsRead(notificationId: string): Promise<void> {
    const notifications = this.getNotifications();
    const notification = notifications.find(n => n.id === notificationId);
    
    if (notification) {
      notification.isRead = true;
      this.saveNotifications(notifications);
    }
  }

  // إنشاء مقياس صحي
  async createHealthMetric(metricData: Omit<HealthMetric, 'createdAt'>): Promise<void> {
    const metric: HealthMetric = {
      ...metricData,
      createdAt: new Date().toISOString(),
    };

    const metrics = this.getHealthMetrics();
    metrics.push(metric);
    this.saveHealthMetrics(metrics);
  }

  // الحصول على مقاييس المستخدم
  async getUserHealthMetrics(userId: string): Promise<HealthMetric[]> {
    const metrics = this.getHealthMetrics();
    return metrics
      .filter(metric => metric.userId === userId)
      .sort((a, b) => new Date(b.recordedDate).getTime() - new Date(a.recordedDate).getTime());
  }

  // إحصائيات عامة
  async getStats(): Promise<{
    users: number;
    tests: number;
    results: number;
    notifications: number;
  }> {
    return {
      users: this.getUsers().length,
      tests: this.getMedicalTests().length,
      results: this.getTestResults().length,
      notifications: this.getNotifications().length,
    };
  }

  // دوال مساعدة للتعامل مع localStorage
  private getUsers(): User[] {
    const data = localStorage.getItem(`${this.dbName}_users`);
    return data ? JSON.parse(data) : [];
  }

  private saveUsers(users: User[]): void {
    localStorage.setItem(`${this.dbName}_users`, JSON.stringify(users));
  }

  private getMedicalTests(): MedicalTest[] {
    const data = localStorage.getItem(`${this.dbName}_medical_tests`);
    return data ? JSON.parse(data) : [];
  }

  private saveMedicalTests(tests: MedicalTest[]): void {
    localStorage.setItem(`${this.dbName}_medical_tests`, JSON.stringify(tests));
  }

  private getTestResults(): TestResult[] {
    const data = localStorage.getItem(`${this.dbName}_test_results`);
    return data ? JSON.parse(data) : [];
  }

  private saveTestResults(results: TestResult[]): void {
    localStorage.setItem(`${this.dbName}_test_results`, JSON.stringify(results));
  }

  private getNotifications(): Notification[] {
    const data = localStorage.getItem(`${this.dbName}_notifications`);
    return data ? JSON.parse(data) : [];
  }

  private saveNotifications(notifications: Notification[]): void {
    localStorage.setItem(`${this.dbName}_notifications`, JSON.stringify(notifications));
  }

  private getHealthMetrics(): HealthMetric[] {
    const data = localStorage.getItem(`${this.dbName}_health_metrics`);
    return data ? JSON.parse(data) : [];
  }

  private saveHealthMetrics(metrics: HealthMetric[]): void {
    localStorage.setItem(`${this.dbName}_health_metrics`, JSON.stringify(metrics));
  }

  // مسح جميع البيانات
  clearAllData(): void {
    const keys = [
      `${this.dbName}_users`,
      `${this.dbName}_medical_tests`,
      `${this.dbName}_test_results`,
      `${this.dbName}_notifications`,
      `${this.dbName}_health_metrics`,
    ];

    keys.forEach(key => localStorage.removeItem(key));
  }
}

// إنشاء instance عام
export const localStorageDB = new LocalStorageDatabase();
