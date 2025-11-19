// نظام تقييد امتدادات البريد الإلكتروني المحلي
// يسمح فقط بامتدادات محددة مثل @iq.com

// قائمة الامتدادات المسموحة
export const ALLOWED_EMAIL_DOMAINS = [
  'iq.com'
];

// دالة التحقق من صحة امتداد البريد الإلكتروني (محلي)
export const validateEmailDomain = async (email: string): Promise<{ isValid: boolean; message: string }> => {
  if (!email || typeof email !== 'string') {
    return {
      isValid: false,
      message: 'البريد الإلكتروني مطلوب'
    };
  }

  // التحقق من صيغة البريد الإلكتروني
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  if (!emailRegex.test(email)) {
    return {
      isValid: false,
      message: 'صيغة البريد الإلكتروني غير صحيحة'
    };
  }

  // استخراج امتداد البريد الإلكتروني
  const domain = email.split('@')[1]?.toLowerCase();
  
  if (!domain) {
    return {
      isValid: false,
      message: 'امتداد البريد الإلكتروني غير صحيح'
    };
  }

  // التحقق من الامتداد باستخدام القائمة المحلية
  const isDomainAllowed = ALLOWED_EMAIL_DOMAINS.some(allowedDomain => 
    domain === allowedDomain.toLowerCase()
  );

  if (!isDomainAllowed) {
    return {
      isValid: false,
      message: `امتداد البريد الإلكتروني غير مسموح. يُسمح فقط بـ @iq.com`
    };
  }

  return {
    isValid: true,
    message: 'البريد الإلكتروني صحيح'
  };
};

// دالة الحصول على قائمة الامتدادات المسموحة
export const getAllowedDomains = (): string[] => {
  return [...ALLOWED_EMAIL_DOMAINS];
};

// دالة إضافة امتداد جديد
export const addAllowedDomain = (domain: string): boolean => {
  const cleanDomain = domain.toLowerCase().trim();
  
  if (!cleanDomain || !cleanDomain.includes('.')) {
    return false;
  }

  if (!ALLOWED_EMAIL_DOMAINS.includes(cleanDomain)) {
    ALLOWED_EMAIL_DOMAINS.push(cleanDomain);
    return true;
  }
  
  return false;
};

// دالة إزالة امتداد
export const removeAllowedDomain = (domain: string): boolean => {
  const cleanDomain = domain.toLowerCase().trim();
  const index = ALLOWED_EMAIL_DOMAINS.indexOf(cleanDomain);
  
  if (index > -1) {
    ALLOWED_EMAIL_DOMAINS.splice(index, 1);
    return true;
  }
  
  return false;
};

// دالة التحقق من صحة البريد الإلكتروني مع رسائل مفصلة
export const validateEmailWithDetails = (email: string) => {
  const validation = validateEmailDomain(email);
  
  return {
    ...validation,
    allowedDomains: getAllowedDomains(),
    suggestions: validation.isValid ? [] : [
      'تأكد من استخدام امتداد مسموح',
      'تحقق من صيغة البريد الإلكتروني',
      'راجع قائمة الامتدادات المسموحة'
    ]
  };
};

// دالة التحقق من البريد الإلكتروني للاستخدام في النماذج
export const emailDomainValidator = (email: string): string | undefined => {
  const validation = validateEmailDomain(email);
  return validation.isValid ? undefined : validation.message;
};

// دالة التحقق من البريد الإلكتروني للاستخدام في API
export const validateEmailForAPI = (email: string): { success: boolean; error?: string } => {
  const validation = validateEmailDomain(email);
  
  return {
    success: validation.isValid,
    error: validation.isValid ? undefined : validation.message
  };
};
