// API محلي باستخدام localStorage
import { localStorageDB, User } from '../database/localStorage';
import { hashPassword, verifyPassword, generateId, generateNotificationId } from '../utils/browserCrypto';

export interface ApiResponse {
  success: boolean;
  data?: any;
  error?: string;
}

export interface LoginData {
  email: string;
  password: string;
}

export interface RegisterData {
  email: string;
  password: string;
  fullName: string;
  avatarUrl?: string;
  phone?: string;
}

// تسجيل مستخدم جديد
export const registerUser = async (userData: RegisterData): Promise<ApiResponse> => {
  try {
    console.log('بدء تسجيل مستخدم جديد:', userData.email);

    // التحقق من وجود المستخدم
    const existingUser = await localStorageDB.findUserByEmail(userData.email);
    if (existingUser) {
      return {
        success: false,
        error: 'البريد الإلكتروني مسجل مسبقاً'
      };
    }

    // تشفير كلمة المرور
    const passwordHash = await hashPassword(userData.password);

    // إنشاء معرف فريد
    const userId = generateId();

    // إنشاء بيانات المستخدم
    const newUser: Omit<User, 'createdAt' | 'updatedAt'> = {
      id: userId,
      email: userData.email,
      passwordHash,
      fullName: userData.fullName,
      avatarUrl: userData.avatarUrl || '',
      phone: userData.phone || '',
      isActive: true,
      isVerified: true,
    };

    // حفظ المستخدم
    await localStorageDB.createUser(newUser);

    // إنشاء إشعار ترحيب
    await localStorageDB.createNotification({
      id: generateNotificationId(),
      userId,
      title: 'مرحباً بك في منصة صحتي شفاء',
      message: `نحن سعداء لانضمامك إلينا ${userData.fullName}. استكشف الميزات المتاحة وابدأ رحلتك الصحية.`,
      type: 'success',
      isRead: false,
      actionUrl: '/dashboard'
    });

    console.log('تم إنشاء المستخدم بنجاح:', userId);

    return {
      success: true,
      data: {
        id: userId,
        email: userData.email,
        fullName: userData.fullName,
        avatarUrl: userData.avatarUrl,
        phone: userData.phone,
        isActive: true,
        isVerified: true,
      }
    };
  } catch (error: any) {
    console.error('خطأ في تسجيل المستخدم:', error);
    return {
      success: false,
      error: error.message || 'حدث خطأ غير متوقع في تسجيل المستخدم'
    };
  }
};

// تسجيل الدخول
export const loginUser = async (loginData: LoginData): Promise<ApiResponse> => {
  try {
    console.log('محاولة تسجيل الدخول:', loginData.email);

    // البحث عن المستخدم
    const user = await localStorageDB.findUserByEmail(loginData.email);
    if (!user) {
      return {
        success: false,
        error: 'البريد الإلكتروني غير مسجل في النظام'
      };
    }

    // التحقق من كلمة المرور
    const isPasswordValid = await verifyPassword(loginData.password, user.passwordHash);
    if (!isPasswordValid) {
      return {
        success: false,
        error: 'كلمة المرور غير صحيحة'
      };
    }

    // التحقق من حالة الحساب
    if (!user.isActive) {
      return {
        success: false,
        error: 'الحساب غير نشط'
      };
    }

    // إنشاء إشعار تسجيل الدخول
    await localStorageDB.createNotification({
      id: generateNotificationId(),
      userId: user.id,
      title: 'تم تسجيل الدخول بنجاح',
      message: `مرحباً ${user.fullName}، تم تسجيل دخولك بنجاح إلى منصة صحتي شفاء.`,
      type: 'info',
      isRead: false,
      actionUrl: '/dashboard'
    });

    console.log('تم تسجيل الدخول بنجاح:', user.email);

    return {
      success: true,
      data: {
        id: user.id,
        email: user.email,
        fullName: user.fullName,
        avatarUrl: user.avatarUrl,
        phone: user.phone,
        isActive: user.isActive,
        isVerified: user.isVerified,
      }
    };
  } catch (error: any) {
    console.error('خطأ في تسجيل الدخول:', error);
    return {
      success: false,
      error: error.message || 'حدث خطأ غير متوقع في تسجيل الدخول'
    };
  }
};

// الحصول على بيانات المستخدم
export const getUser = async (userId: string): Promise<ApiResponse> => {
  try {
    const user = await localStorageDB.findUserById(userId);
    if (!user) {
      return {
        success: false,
        error: 'المستخدم غير موجود'
      };
    }

    return {
      success: true,
      data: {
        id: user.id,
        email: user.email,
        fullName: user.fullName,
        avatarUrl: user.avatarUrl,
        phone: user.phone,
        isActive: user.isActive,
        isVerified: user.isVerified,
      }
    };
  } catch (error: any) {
    console.error('خطأ في الحصول على بيانات المستخدم:', error);
    return {
      success: false,
      error: error.message || 'حدث خطأ غير متوقع في الحصول على بيانات المستخدم'
    };
  }
};

// تحديث بيانات المستخدم
export const updateUser = async (userId: string, updates: Partial<User>): Promise<ApiResponse> => {
  try {
    await localStorageDB.updateUser(userId, updates);
    
    return {
      success: true,
      data: updates
    };
  } catch (error: any) {
    console.error('خطأ في تحديث بيانات المستخدم:', error);
    return {
      success: false,
      error: error.message || 'حدث خطأ غير متوقع في تحديث بيانات المستخدم'
    };
  }
};

// الحصول على إحصائيات قاعدة البيانات
export const getDatabaseStats = async (): Promise<ApiResponse> => {
  try {
    const stats = await localStorageDB.getStats();
    
    return {
      success: true,
      data: stats
    };
  } catch (error: any) {
    console.error('خطأ في الحصول على الإحصائيات:', error);
    return {
      success: false,
      error: error.message || 'حدث خطأ غير متوقع في الحصول على الإحصائيات'
    };
  }
};

// مسح جميع البيانات
export const clearAllData = async (): Promise<ApiResponse> => {
  try {
    localStorageDB.clearAllData();
    
    return {
      success: true,
      data: { message: 'تم مسح جميع البيانات بنجاح' }
    };
  } catch (error: any) {
    console.error('خطأ في مسح البيانات:', error);
    return {
      success: false,
      error: error.message || 'حدث خطأ غير متوقع في مسح البيانات'
    };
  }
};

// تصدير جميع الدوال كـ localStorageApi
export const localStorageApi = {
  registerUser,
  loginUser,
  getUser,
  updateUser,
  getDatabaseStats,
  clearAllData
};
