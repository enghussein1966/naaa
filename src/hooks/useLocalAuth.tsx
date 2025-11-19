// Hook للتعامل مع المصادقة المحلية
import { useState, useEffect, createContext, useContext } from 'react';
import { localStorageApi, ApiResponse } from '../api/localStorageApi';

export interface User {
  id: string;
  email: string;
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

interface AuthContextType {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<ApiResponse>;
  register: (userData: {
    email: string;
    password: string;
    fullName: string;
    avatarUrl?: string;
    phone?: string;
  }) => Promise<ApiResponse>;
  logout: () => void;
  updateUser: (updates: Partial<User>) => Promise<ApiResponse>;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useLocalAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useLocalAuth must be used within a LocalAuthProvider');
  }
  return context;
};

export const LocalAuthProvider = ({ children }: { children: React.ReactNode }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  // تحميل بيانات المستخدم من localStorage
  useEffect(() => {
    const loadUser = async () => {
      try {
        const savedUser = localStorage.getItem('localUser');
        if (savedUser) {
          const userData = JSON.parse(savedUser);
          // التحقق من صحة البيانات
          const response = await localStorageApi.getUser(userData.id);
          if (response.success) {
            setUser(response.data);
          } else {
            // البيانات غير صحيحة، احذفها
            localStorage.removeItem('localUser');
          }
        }
      } catch (error) {
        console.error('خطأ في تحميل بيانات المستخدم:', error);
        localStorage.removeItem('localUser');
      } finally {
        setLoading(false);
      }
    };

    loadUser();
  }, []);

  const login = async (email: string, password: string): Promise<ApiResponse> => {
    try {
      const response = await localStorageApi.loginUser({ email, password });
      
      if (response.success) {
        setUser(response.data);
        localStorage.setItem('localUser', JSON.stringify(response.data));
      }
      
      return response;
    } catch (error) {
      return {
        success: false,
        error: `خطأ في تسجيل الدخول: ${error}`
      };
    }
  };

  const register = async (userData: {
    email: string;
    password: string;
    fullName: string;
    avatarUrl?: string;
    phone?: string;
  }): Promise<ApiResponse> => {
    try {
      const response = await localStorageApi.registerUser(userData);
      
      if (response.success) {
        setUser(response.data);
        localStorage.setItem('localUser', JSON.stringify(response.data));
      }
      
      return response;
    } catch (error) {
      return {
        success: false,
        error: `خطأ في التسجيل: ${error}`
      };
    }
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem('localUser');
  };

  const updateUser = async (updates: Partial<User>): Promise<ApiResponse> => {
    if (!user) {
      return {
        success: false,
        error: 'المستخدم غير مسجل الدخول'
      };
    }

    try {
      const response = await localStorageApi.updateUser(user.id, updates);
      
      if (response.success) {
        // تحديث بيانات المستخدم المحلية
        const updatedUser = { ...user, ...updates };
        setUser(updatedUser);
        localStorage.setItem('localUser', JSON.stringify(updatedUser));
      }
      
      return response;
    } catch (error) {
      return {
        success: false,
        error: `خطأ في تحديث البيانات: ${error}`
      };
    }
  };

  const refreshUser = async () => {
    if (!user) return;

    try {
      const response = await localStorageApi.getUser(user.id);
      if (response.success) {
        setUser(response.data);
        localStorage.setItem('localUser', JSON.stringify(response.data));
      }
    } catch (error) {
      console.error('خطأ في تحديث بيانات المستخدم:', error);
    }
  };

  const value: AuthContextType = {
    user,
    loading,
    login,
    register,
    logout,
    updateUser,
    refreshUser
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};
