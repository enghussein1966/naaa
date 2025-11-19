import React from 'react';
import { useLanguage } from '@/hooks/useLanguage';

const LanguageTest = () => {
  const { language, t } = useLanguage();

  return (
    <div className="p-4 bg-white dark:bg-gray-800 rounded-lg shadow">
      <h3 className="text-lg font-semibold mb-2">Language Test</h3>
      <p>Current language: {language}</p>
      <p>Translated text: {t('nav.home')}</p>
    </div>
  );
};

export default LanguageTest;