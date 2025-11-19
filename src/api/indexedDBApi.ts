// API محلي للتعامل مع IndexedDB
import { indexedDB } from '../database/indexedDB';
import bcrypt from 'bcryptjs';
import { v4 as uuidv4 } from 'uuid';

export interface ApiResponse<T = any> {
  success: boolean;
  data?: T;
  error?: string;
  message?: string;
}

export class IndexedDBApi {
  private initialized = false;

  private async ensureInitialized(): Promise<void> {
    if (!this.initialized) {
      await indexedDB.initialize();
      this.initialized = true;
    }
  }

  // تسجيل مستخدم جديد
  async registerUser(userData: {
    email: string;
    password: string;
    fullName: string;
    avatarUrl?: string;
    phone?: string;
  }): Promise<ApiResponse> {
    try {
      await this.ensureInitialized();

      // التحقق من وجود المستخدم
      const existingUser = await indexedDB.findUserByEmail(userData.email);
      if (existingUser) {
        return {
          success: false,
          error: 'البريد الإلكتروني مسجل مسبقاً'
        };
      }

      // تشفير كلمة المرور
      const passwordHash = await bcrypt.hash(userData.password, 10);

      // إنشاء المستخدم
      const userId = uuidv4();
      await indexedDB.createUser({
        id: userId,
        email: userData.email,
        passwordHash,
        fullName: userData.fullName,
        avatarUrl: userData.avatarUrl,
        phone: userData.phone,
        isActive: true,
        isVerified: false
      });

      // إنشاء إشعار ترحيب
      await indexedDB.createNotification({
        id: uuidv4(),
        userId,
        title: 'مرحباً بك في منصة صحتي شفاء',
        message: `نحن سعداء لانضمامك إلينا ${userData.fullName}. استكشف الميزات المتاحة وابدأ رحلتك الصحية.`,
        type: 'success',
        isRead: false,
        actionUrl: '/dashboard'
      });

      return {
        success: true,
        data: { id: userId, email: userData.email, fullName: userData.fullName },
        message: 'تم إنشاء الحساب بنجاح'
      };
    } catch (error) {
      return {
        success: false,
        error: `خطأ في إنشاء الحساب: ${error}`
      };
    }
  }

  // تسجيل الدخول
  async loginUser(email: string, password: string): Promise<ApiResponse> {
    try {
      await this.ensureInitialized();

      const user = await indexedDB.findUserByEmail(email);
      if (!user) {
        return {
          success: false,
          error: 'البريد الإلكتروني غير مسجل'
        };
      }

      // التحقق من كلمة المرور
      const isValidPassword = await bcrypt.compare(password, user.passwordHash);
      if (!isValidPassword) {
        return {
          success: false,
          error: 'كلمة المرور غير صحيحة'
        };
      }

      // إنشاء إشعار تسجيل الدخول
      await indexedDB.createNotification({
        id: uuidv4(),
        userId: user.id,
        title: 'تم تسجيل الدخول بنجاح',
        message: `مرحباً ${user.fullName}، تم تسجيل دخولك بنجاح إلى منصة صحتي شفاء.`,
        type: 'info',
        isRead: false,
        actionUrl: '/dashboard'
      });

      return {
        success: true,
        data: {
          id: user.id,
          email: user.email,
          fullName: user.fullName,
          avatarUrl: user.avatarUrl,
          phone: user.phone
        },
        message: 'تم تسجيل الدخول بنجاح'
      };
    } catch (error) {
      return {
        success: false,
        error: `خطأ في تسجيل الدخول: ${error}`
      };
    }
  }

  // الحصول على بيانات المستخدم
  async getUser(userId: string): Promise<ApiResponse> {
    try {
      await this.ensureInitialized();

      const user = await indexedDB.findUserById(userId);
      if (!user) {
        return {
          success: false,
          error: 'المستخدم غير موجود'
        };
      }

      // إزالة كلمة المرور من النتيجة
      const { passwordHash, ...userData } = user;
      return {
        success: true,
        data: userData
      };
    } catch (error) {
      return {
        success: false,
        error: `خطأ في الحصول على بيانات المستخدم: ${error}`
      };
    }
  }

  // تحديث بيانات المستخدم
  async updateUser(userId: string, updates: any): Promise<ApiResponse> {
    try {
      await this.ensureInitialized();

      await indexedDB.updateUser(userId, updates);
      return {
        success: true,
        message: 'تم تحديث البيانات بنجاح'
      };
    } catch (error) {
      return {
        success: false,
        error: `خطأ في تحديث البيانات: ${error}`
      };
    }
  }

  // إنشاء فحص طبي
  async createMedicalTest(userId: string, testData: {
    testName: string;
    testType: string;
    testCategory: string;
    description?: string;
    scheduledDate?: string;
    labName?: string;
    labAddress?: string;
    cost?: number;
  }): Promise<ApiResponse> {
    try {
      await this.ensureInitialized();

      const testId = uuidv4();
      await indexedDB.createMedicalTest({
        id: testId,
        userId,
        ...testData,
        status: 'pending',
        paymentStatus: 'pending'
      });

      return {
        success: true,
        data: { id: testId },
        message: 'تم إنشاء الفحص بنجاح'
      };
    } catch (error) {
      return {
        success: false,
        error: `خطأ في إنشاء الفحص: ${error}`
      };
    }
  }

  // الحصول على فحوصات المستخدم
  async getUserTests(userId: string): Promise<ApiResponse> {
    try {
      await this.ensureInitialized();

      const tests = await indexedDB.getUserTests(userId);
      return {
        success: true,
        data: tests
      };
    } catch (error) {
      return {
        success: false,
        error: `خطأ في الحصول على الفحوصات: ${error}`
      };
    }
  }

  // إنشاء نتيجة فحص
  async createTestResult(userId: string, resultData: {
    testId: string;
    resultData: any;
    aiAnalysis?: any;
    recommendations?: string[];
    healthScore?: number;
    riskLevel?: string;
    doctorNotes?: string;
  }): Promise<ApiResponse> {
    try {
      await this.ensureInitialized();

      const resultId = uuidv4();
      await indexedDB.createTestResult({
        id: resultId,
        testId: resultData.testId,
        userId,
        resultData: resultData.resultData,
        aiAnalysis: resultData.aiAnalysis,
        recommendations: resultData.recommendations,
        healthScore: resultData.healthScore,
        riskLevel: resultData.riskLevel as any,
        doctorNotes: resultData.doctorNotes
      });

      return {
        success: true,
        data: { id: resultId },
        message: 'تم حفظ النتيجة بنجاح'
      };
    } catch (error) {
      return {
        success: false,
        error: `خطأ في حفظ النتيجة: ${error}`
      };
    }
  }

  // الحصول على نتائج المستخدم
  async getUserResults(userId: string): Promise<ApiResponse> {
    try {
      await this.ensureInitialized();

      const results = await indexedDB.getUserResults(userId);
      return {
        success: true,
        data: results
      };
    } catch (error) {
      return {
        success: false,
        error: `خطأ في الحصول على النتائج: ${error}`
      };
    }
  }

  // إنشاء إشعار
  async createNotification(userId: string, notificationData: {
    title: string;
    message: string;
    type?: string;
    actionUrl?: string;
  }): Promise<ApiResponse> {
    try {
      await this.ensureInitialized();

      const notificationId = uuidv4();
      await indexedDB.createNotification({
        id: notificationId,
        userId,
        ...notificationData,
        isRead: false
      });

      return {
        success: true,
        data: { id: notificationId },
        message: 'تم إنشاء الإشعار بنجاح'
      };
    } catch (error) {
      return {
        success: false,
        error: `خطأ في إنشاء الإشعار: ${error}`
      };
    }
  }

  // الحصول على إشعارات المستخدم
  async getUserNotifications(userId: string): Promise<ApiResponse> {
    try {
      await this.ensureInitialized();

      const notifications = await indexedDB.getUserNotifications(userId);
      return {
        success: true,
        data: notifications
      };
    } catch (error) {
      return {
        success: false,
        error: `خطأ في الحصول على الإشعارات: ${error}`
      };
    }
  }

  // تحديث حالة الإشعار
  async markNotificationAsRead(notificationId: string): Promise<ApiResponse> {
    try {
      await this.ensureInitialized();

      await indexedDB.markNotificationAsRead(notificationId);
      return {
        success: true,
        message: 'تم تحديث حالة الإشعار'
      };
    } catch (error) {
      return {
        success: false,
        error: `خطأ في تحديث الإشعار: ${error}`
      };
    }
  }

  // إنشاء مقياس صحي
  async createHealthMetric(userId: string, metricData: {
    metricName: string;
    metricValue: number;
    metricUnit?: string;
    notes?: string;
  }): Promise<ApiResponse> {
    try {
      await this.ensureInitialized();

      const metricId = uuidv4();
      await indexedDB.createHealthMetric({
        id: metricId,
        userId,
        ...metricData,
        recordedDate: new Date().toISOString()
      });

      return {
        success: true,
        data: { id: metricId },
        message: 'تم حفظ المقياس بنجاح'
      };
    } catch (error) {
      return {
        success: false,
        error: `خطأ في حفظ المقياس: ${error}`
      };
    }
  }

  // الحصول على مقاييس المستخدم
  async getUserHealthMetrics(userId: string): Promise<ApiResponse> {
    try {
      await this.ensureInitialized();

      const metrics = await indexedDB.getUserHealthMetrics(userId);
      return {
        success: true,
        data: metrics
      };
    } catch (error) {
      return {
        success: false,
        error: `خطأ في الحصول على المقاييس: ${error}`
      };
    }
  }

  // الحصول على إحصائيات عامة
  async getStats(): Promise<ApiResponse> {
    try {
      await this.ensureInitialized();

      const stats = await indexedDB.getStats();
      return {
        success: true,
        data: stats
      };
    } catch (error) {
      return {
        success: false,
        error: `خطأ في الحصول على الإحصائيات: ${error}`
      };
    }
  }

  // الحصول على معلومات قاعدة البيانات
  async getDatabaseInfo(): Promise<ApiResponse> {
    try {
      return {
        success: true,
        data: {
          type: 'IndexedDB',
          name: 'SehatyShifaDB',
          version: 1,
          location: 'Browser Local Storage',
          size: 'Dynamic',
          lastModified: new Date().toISOString()
        }
      };
    } catch (error) {
      return {
        success: false,
        error: `خطأ في الحصول على معلومات قاعدة البيانات: ${error}`
      };
    }
  }
}

// إنشاء instance عام
export const indexedDBApi = new IndexedDBApi();
