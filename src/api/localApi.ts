// API محلي للتعامل مع قاعدة البيانات المحلية
import { localDB } from '../database/localDatabase';
import bcrypt from 'bcryptjs';
import { v4 as uuidv4 } from 'uuid';

export interface ApiResponse<T = any> {
  success: boolean;
  data?: T;
  error?: string;
  message?: string;
}

export class LocalApi {
  // تسجيل مستخدم جديد
  async registerUser(userData: {
    email: string;
    password: string;
    fullName: string;
    avatarUrl?: string;
    phone?: string;
  }): Promise<ApiResponse> {
    try {
      // التحقق من وجود المستخدم
      const existingUser = localDB.findUserByEmail(userData.email);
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
      localDB.createUser({
        id: userId,
        email: userData.email,
        passwordHash,
        fullName: userData.fullName,
        avatarUrl: userData.avatarUrl,
        phone: userData.phone
      });

      // إنشاء إشعار ترحيب
      localDB.createNotification({
        id: uuidv4(),
        userId,
        title: 'مرحباً بك في منصة صحتي شفاء',
        message: `نحن سعداء لانضمامك إلينا ${userData.fullName}. استكشف الميزات المتاحة وابدأ رحلتك الصحية.`,
        type: 'success',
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
      const user = localDB.findUserByEmail(email);
      if (!user) {
        return {
          success: false,
          error: 'البريد الإلكتروني غير مسجل'
        };
      }

      // التحقق من كلمة المرور
      const isValidPassword = await bcrypt.compare(password, user.password_hash);
      if (!isValidPassword) {
        return {
          success: false,
          error: 'كلمة المرور غير صحيحة'
        };
      }

      // إنشاء إشعار تسجيل الدخول
      localDB.createNotification({
        id: uuidv4(),
        userId: user.id,
        title: 'تم تسجيل الدخول بنجاح',
        message: `مرحباً ${user.full_name}، تم تسجيل دخولك بنجاح إلى منصة صحتي شفاء.`,
        type: 'info',
        actionUrl: '/dashboard'
      });

      return {
        success: true,
        data: {
          id: user.id,
          email: user.email,
          fullName: user.full_name,
          avatarUrl: user.avatar_url,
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
      const user = localDB.findUserById(userId);
      if (!user) {
        return {
          success: false,
          error: 'المستخدم غير موجود'
        };
      }

      // إزالة كلمة المرور من النتيجة
      const { password_hash, ...userData } = user;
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
      localDB.updateUser(userId, updates);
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
      const testId = uuidv4();
      localDB.createMedicalTest({
        id: testId,
        userId,
        ...testData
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
      const tests = localDB.getUserTests(userId);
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
      const resultId = uuidv4();
      localDB.createTestResult({
        id: resultId,
        testId: resultData.testId,
        userId,
        resultData: JSON.stringify(resultData.resultData),
        aiAnalysis: resultData.aiAnalysis ? JSON.stringify(resultData.aiAnalysis) : undefined,
        recommendations: resultData.recommendations ? JSON.stringify(resultData.recommendations) : undefined,
        healthScore: resultData.healthScore,
        riskLevel: resultData.riskLevel,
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
      const results = localDB.getUserResults(userId);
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
      const notificationId = uuidv4();
      localDB.createNotification({
        id: notificationId,
        userId,
        ...notificationData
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
      const notifications = localDB.getUserNotifications(userId);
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
      localDB.markNotificationAsRead(notificationId);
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
      const metricId = uuidv4();
      localDB.createHealthMetric({
        id: metricId,
        userId,
        ...metricData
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
      const metrics = localDB.getUserHealthMetrics(userId);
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
      const stats = localDB.getStats();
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
      const info = localDB.getDatabaseInfo();
      return {
        success: true,
        data: info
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
export const localApi = new LocalApi();
