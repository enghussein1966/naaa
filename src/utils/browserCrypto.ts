// نظام تشفير متوافق مع المتصفح
// يستخدم Web Crypto API المدمج في المتصفح

// دالة إنشاء salt عشوائي
async function generateSalt(): Promise<string> {
  const array = new Uint8Array(16);
  crypto.getRandomValues(array);
  return Array.from(array, byte => byte.toString(16).padStart(2, '0')).join('');
}

// دالة تحويل string إلى ArrayBuffer
function stringToArrayBuffer(str: string): ArrayBuffer {
  const encoder = new TextEncoder();
  return encoder.encode(str);
}

// دالة تحويل ArrayBuffer إلى string
function arrayBufferToString(buffer: ArrayBuffer): string {
  const decoder = new TextDecoder();
  return decoder.decode(buffer);
}

// دالة تحويل ArrayBuffer إلى hex string
function arrayBufferToHex(buffer: ArrayBuffer): string {
  const byteArray = new Uint8Array(buffer);
  return Array.from(byteArray, byte => byte.toString(16).padStart(2, '0')).join('');
}

// دالة تحويل hex string إلى ArrayBuffer
function hexToArrayBuffer(hex: string): ArrayBuffer {
  const bytes = new Uint8Array(hex.length / 2);
  for (let i = 0; i < hex.length; i += 2) {
    bytes[i / 2] = parseInt(hex.substr(i, 2), 16);
  }
  return bytes.buffer;
}

// دالة تشفير كلمة المرور
export async function hashPassword(password: string): Promise<string> {
  try {
    // إنشاء salt
    const salt = await generateSalt();
    
    // تحويل كلمة المرور والـ salt إلى ArrayBuffer
    const passwordBuffer = stringToArrayBuffer(password);
    const saltBuffer = stringToArrayBuffer(salt);
    
    // دمج كلمة المرور مع الـ salt
    const combinedBuffer = new Uint8Array(passwordBuffer.byteLength + saltBuffer.byteLength);
    combinedBuffer.set(new Uint8Array(passwordBuffer), 0);
    combinedBuffer.set(new Uint8Array(saltBuffer), passwordBuffer.byteLength);
    
    // تشفير باستخدام SHA-256
    const hashBuffer = await crypto.subtle.digest('SHA-256', combinedBuffer);
    const hash = arrayBufferToHex(hashBuffer);
    
    // إرجاع النتيجة مع الـ salt
    return `${salt}:${hash}`;
  } catch (error) {
    console.error('خطأ في تشفير كلمة المرور:', error);
    throw new Error('فشل في تشفير كلمة المرور');
  }
}

// دالة التحقق من كلمة المرور
export async function verifyPassword(password: string, hashedPassword: string): Promise<boolean> {
  try {
    // فصل الـ salt والـ hash
    const [salt, hash] = hashedPassword.split(':');
    
    if (!salt || !hash) {
      return false;
    }
    
    // تحويل كلمة المرور والـ salt إلى ArrayBuffer
    const passwordBuffer = stringToArrayBuffer(password);
    const saltBuffer = stringToArrayBuffer(salt);
    
    // دمج كلمة المرور مع الـ salt
    const combinedBuffer = new Uint8Array(passwordBuffer.byteLength + saltBuffer.byteLength);
    combinedBuffer.set(new Uint8Array(passwordBuffer), 0);
    combinedBuffer.set(new Uint8Array(saltBuffer), passwordBuffer.byteLength);
    
    // تشفير باستخدام SHA-256
    const hashBuffer = await crypto.subtle.digest('SHA-256', combinedBuffer);
    const newHash = arrayBufferToHex(hashBuffer);
    
    // مقارنة الـ hash
    return newHash === hash;
  } catch (error) {
    console.error('خطأ في التحقق من كلمة المرور:', error);
    return false;
  }
}

// دالة إنشاء معرف فريد
export function generateId(): string {
  return `id_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
}

// دالة إنشاء معرف إشعار
export function generateNotificationId(): string {
  return `notification_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
}
