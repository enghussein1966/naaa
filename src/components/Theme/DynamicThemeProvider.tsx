import React, { createContext, useContext, useEffect, useState } from 'react';

type Theme = 'light' | 'dark' | 'clinical' | 'research';

interface ThemeContextType {
  theme: Theme;
  setTheme: (theme: Theme) => void;
}

const ThemeContext = createContext<ThemeContextType | undefined>(undefined);

export const useTheme = () => {
  const context = useContext(ThemeContext);
  if (context === undefined) {
    throw new Error('useTheme must be used within a ThemeProvider');
  }
  return context;
};

interface DynamicThemeProviderProps {
  children: React.ReactNode;
  defaultTheme?: Theme;
  storageKey?: string;
}

export const DynamicThemeProvider = ({
  children,
  defaultTheme = 'light',
  storageKey = 'medical-ai-theme',
}: DynamicThemeProviderProps) => {
  const [theme, setTheme] = useState<Theme>(() => {
    if (typeof window !== 'undefined') {
      const storedTheme = window.localStorage.getItem(storageKey) as Theme | null;
      return storedTheme || defaultTheme;
    }
    return defaultTheme;
  });

  useEffect(() => {
    const root = window.document.documentElement;
    
    // Remove all theme classes
    root.classList.remove('light', 'dark', 'clinical', 'research');
    
    // Add the current theme class
    root.classList.add(theme);
    
    // Save to localStorage
    window.localStorage.setItem(storageKey, theme);
  }, [theme, storageKey]);

  const value = {
    theme,
    setTheme: (theme: Theme) => {
      setTheme(theme);
    },
  };

  return (
    <ThemeContext.Provider value={value}>
      {children}
    </ThemeContext.Provider>
  );
};

// Theme utility functions
export const getThemeColors = (theme: Theme) => {
  switch (theme) {
    case 'light':
      return {
        primary: '#3b82f6',
        secondary: '#10b981',
        background: '#ffffff',
        text: '#1f2937',
        border: '#e5e7eb',
      };
    case 'dark':
      return {
        primary: '#60a5fa',
        secondary: '#34d399',
        background: '#111827',
        text: '#f9fafb',
        border: '#374151',
      };
    case 'clinical':
      return {
        primary: '#2563eb',
        secondary: '#059669',
        background: '#f8fafc',
        text: '#0f172a',
        border: '#cbd5e1',
      };
    case 'research':
      return {
        primary: '#7c3aed',
        secondary: '#db2777',
        background: '#f0f4f8',
        text: '#1e293b',
        border: '#cbd5e1',
      };
    default:
      return {
        primary: '#3b82f6',
        secondary: '#10b981',
        background: '#ffffff',
        text: '#1f2937',
        border: '#e5e7eb',
      };
  }
};

// Theme selector component
export const ThemeSelector = () => {
  const { theme, setTheme } = useTheme();
  
  const themes: { id: Theme; name: string; description: string }[] = [
    { id: 'light', name: 'فاتح', description: 'تصميم فاتح عادي' },
    { id: 'dark', name: 'داكن', description: 'تصميم داكن لتقليل إجهاد العين' },
    { id: 'clinical', name: 'طبي', description: 'تصميم محترف للبيئات الطبية' },
    { id: 'research', name: 'بحثي', description: 'تصميم للبيئات البحثية' },
  ];

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-medium">سمات النظام</h3>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {themes.map((t) => (
          <div
            key={t.id}
            className={`p-4 rounded-lg border cursor-pointer transition-all ${
              theme === t.id
                ? 'border-blue-500 bg-blue-50 ring-2 ring-blue-200'
                : 'border-gray-200 hover:bg-gray-50'
            }`}
            onClick={() => setTheme(t.id)}
          >
            <div className="flex items-center">
              <div className={`w-4 h-4 rounded-full mr-3 ${
                t.id === 'light' ? 'bg-gray-200 border border-gray-300' :
                t.id === 'dark' ? 'bg-gray-800' :
                t.id === 'clinical' ? 'bg-blue-100 border border-blue-300' :
                'bg-purple-100 border border-purple-300'
              }`}></div>
              <div>
                <h4 className="font-medium">{t.name}</h4>
                <p className="text-sm text-gray-500">{t.description}</p>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};