// دوال التحقق من صحة بيانات المصادقة المحلية
import { validateEmailDomain } from './emailDomainValidation';

export interface ValidationResult {
  isValid: boolean;
  message: string;
}

// التحقق من صحة البريد الإلكتروني مع تقييد الامتدادات
export const validateEmail = async (email: string): Promise<ValidationResult> => {
  if (!email.trim()) {
    return {
      isValid: false,
      message: "البريد الإلكتروني مطلوب"
    };
  }

  // استخدام دالة التحقق من الامتدادات
  const domainValidation = await validateEmailDomain(email.trim());
  return domainValidation;
};

// التحقق من صحة كلمة المرور
export const validatePassword = (password: string): ValidationResult => {
  if (!password) {
    return {
      isValid: false,
      message: "كلمة المرور مطلوبة"
    };
  }
  
  if (password.length < 6) {
    return {
      isValid: false,
      message: "كلمة المرور يجب أن تكون 6 أحرف على الأقل"
    };
  }
  
  if (password.length > 128) {
    return {
      isValid: false,
      message: "كلمة المرور طويلة جداً"
    };
  }
  
  return {
    isValid: true,
    message: "كلمة المرور صحيحة"
  };
};

// التحقق من صحة الاسم الكامل
export const validateFullName = (fullName: string): ValidationResult => {
  if (!fullName.trim()) {
    return {
      isValid: false,
      message: "الاسم الكامل مطلوب"
    };
  }
  
  if (fullName.trim().length < 2) {
    return {
      isValid: false,
      message: "الاسم الكامل قصير جداً"
    };
  }
  
  if (fullName.trim().length > 100) {
    return {
      isValid: false,
      message: "الاسم الكامل طويل جداً"
    };
  }
  
  return {
    isValid: true,
    message: "الاسم الكامل صحيح"
  };
};

// التحقق من صحة رقم الهاتف
export const validatePhone = (phone: string): ValidationResult => {
  if (!phone.trim()) {
    return {
      isValid: true,
      message: "رقم الهاتف اختياري"
    };
  }
  
  const phoneRegex = /^[\+]?[0-9\s\-\(\)]{10,15}$/;
  
  if (!phoneRegex.test(phone.trim())) {
    return {
      isValid: false,
      message: "رقم الهاتف غير صحيح"
    };
  }
  
  return {
    isValid: true,
    message: "رقم الهاتف صحيح"
  };
};

// التحقق من وجود المستخدم في قاعدة البيانات المحلية
export const checkUserExists = async (email: string): Promise<ValidationResult> => {
  try {
    console.log('التحقق من وجود المستخدم محلياً:', email);
    
    // في النظام المحلي، نعتبر أن البريد الإلكتروني متاح دائماً
    // لأن التحقق الفعلي سيتم في useLocalAuth
    console.log('البريد الإلكتروني متاح محلياً');
    return {
      isValid: true,
      message: "البريد الإلكتروني متاح"
    };
  } catch (error) {
    console.error('خطأ غير متوقع في التحقق من وجود المستخدم:', error);
    return {
      isValid: false,
      message: "خطأ في التحقق من البريد الإلكتروني"
    };
  }
};

// التحقق من صحة بيانات التسجيل
export const validateRegistrationData = async (data: {
  fullName: string;
  email: string;
  password: string;
  confirmPassword: string;
  phone?: string;
}): Promise<ValidationResult> => {
  // التحقق من الاسم الكامل
  const nameValidation = validateFullName(data.fullName);
  if (!nameValidation.isValid) {
    return nameValidation;
  }

  // التحقق من البريد الإلكتروني
  const emailValidation = await validateEmail(data.email);
  if (!emailValidation.isValid) {
    return emailValidation;
  }

  // التحقق من وجود المستخدم
  const userExists = await checkUserExists(data.email);
  if (!userExists.isValid) {
    return userExists;
  }

  // التحقق من كلمة المرور
  const passwordValidation = validatePassword(data.password);
  if (!passwordValidation.isValid) {
    return passwordValidation;
  }

  // التحقق من تطابق كلمات المرور
  if (data.password !== data.confirmPassword) {
    return {
      isValid: false,
      message: "كلمتا المرور غير متطابقتان"
    };
  }

  // التحقق من رقم الهاتف (اختياري)
  if (data.phone) {
    const phoneValidation = validatePhone(data.phone);
    if (!phoneValidation.isValid) {
      return phoneValidation;
    }
  }

  return {
    isValid: true,
    message: "جميع البيانات صحيحة"
  };
};

// التحقق من صحة بيانات تسجيل الدخول
export const validateLoginData = async (data: {
  email: string;
  password: string;
}): Promise<ValidationResult> => {
  console.log('التحقق من بيانات تسجيل الدخول:', data.email);
  
  // التحقق من البريد الإلكتروني
  const emailValidation = await validateEmail(data.email);
  if (!emailValidation.isValid) {
    return emailValidation;
  }

  // التحقق من كلمة المرور
  const passwordValidation = validatePassword(data.password);
  if (!passwordValidation.isValid) {
    return passwordValidation;
  }

  // في النظام المحلي، نعتبر أن البيانات صحيحة
  // لأن التحقق الفعلي سيتم في useLocalAuth
  console.log('التحقق من البيانات محلياً...');
  return {
    isValid: true,
    message: "البيانات صحيحة"
  };
};

// إنشاء ملف شخصي جديد (محلي)
export const createUserProfile = async (userData: {
  id: string;
  email: string;
  fullName: string;
  avatarUrl?: string;
  phone?: string;
}): Promise<{ success: boolean; data?: any; error?: string }> => {
  try {
    console.log('إنشاء ملف شخصي محلي:', userData);
    
    // في النظام المحلي، نعتبر أن الملف الشخصي تم إنشاؤه بنجاح
    return {
      success: true,
      data: {
        id: userData.id,
        email: userData.email,
        full_name: userData.fullName,
        avatar_url: userData.avatarUrl,
        phone: userData.phone,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      }
    };
  } catch (error) {
    console.error('خطأ غير متوقع في إنشاء الملف الشخصي:', error);
    return {
      success: false,
      error: 'خطأ غير متوقع في إنشاء الملف الشخصي'
    };
  }
};

// إنشاء إشعار ترحيب (محلي)
export const createWelcomeNotification = async (userId: string, userName: string): Promise<boolean> => {
  try {
    console.log('إنشاء إشعار ترحيب محلي:', { userId, userName });
    
    // في النظام المحلي، نعتبر أن الإشعار تم إنشاؤه بنجاح
    return true;
  } catch (error) {
    console.error('خطأ غير متوقع في إنشاء إشعار الترحيب:', error);
    return false;
  }
};

// إنشاء إشعار تسجيل الدخول (محلي)
export const createLoginNotification = async (userId: string, userName: string): Promise<boolean> => {
  try {
    console.log('إنشاء إشعار تسجيل الدخول محلي:', { userId, userName });
    
    // في النظام المحلي، نعتبر أن الإشعار تم إنشاؤه بنجاح
    return true;
  } catch (error) {
    console.error('خطأ غير متوقع في إنشاء إشعار تسجيل الدخول:', error);
    return false;
  }
};
