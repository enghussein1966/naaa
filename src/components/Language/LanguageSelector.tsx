import React from 'react';
import { Globe } from 'lucide-react';
import { Button } from '@/components/ui/button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { useLanguage } from '@/hooks/useLanguage';

export function LanguageSelector() {
  const { language, setLanguage, t } = useLanguage();

  const languageOptions = [
    { code: 'ar', name: 'العربية', displayName: 'عربي' },
    { code: 'en', name: 'English', displayName: 'EN' },
    { code: 'fr', name: 'Français', displayName: 'FR' },
  ];

  const getCurrentLanguageName = () => {
    const current = languageOptions.find(lang => lang.code === language);
    return current ? current.displayName : 'Language';
  };

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="outline" size="icon" className="h-9 w-9">
          <Globe className="h-4 w-4" />
          <span className="sr-only">Select language</span>
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700">
        {languageOptions.map((lang) => (
          <DropdownMenuItem 
            key={lang.code}
            onClick={() => setLanguage(lang.code as 'ar' | 'en' | 'fr')}
            className={`hover:bg-gray-100 dark:hover:bg-gray-700 ${language === lang.code ? 'bg-gray-100 dark:bg-gray-700 font-medium' : ''}`}
          >
            <span className="mr-2">{t(`language.${lang.code}`)}</span>
            {language === lang.code && (
              <span className="ml-auto text-xs text-gray-500 dark:text-gray-400">
                ✓
              </span>
            )}
          </DropdownMenuItem>
        ))}
      </DropdownMenuContent>
    </DropdownMenu>
  );
}