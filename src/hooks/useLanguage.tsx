import { useState, useEffect, createContext, useContext } from 'react';

type Language = 'ar' | 'en' | 'fr';

interface LanguageContextType {
  language: Language;
  setLanguage: (language: Language) => void;
  t: (key: string) => string;
}

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

// Translation dictionary
const translations = {
  ar: {
    // Chat interface
    'aiChat.title': 'الذكاء الاصطناعي الطبي',
    'aiChat.description': 'ارفع الملفات وتحدث مع المساعد الطبي الذكي',
    'aiChat.inputPlaceholder': 'اكتب رسالتك هنا...',
    'aiChat.sendButton': 'إرسال',
    'aiChat.attachFile': 'إرفاق ملف',
    'aiChat.recordVoice': 'تسجيل صوتي',
    'aiChat.newChat': 'محادثة جديدة',
    'aiChat.chatHistory': 'سجل المحادثات',
    'aiChat.saveChat': 'حفظ المحادثة',
    'aiChat.supportedFiles': 'يمكنك رفع أي نوع من الملفات: صور، فيديو، نص، صوت، ومستندات',
    
    // Chat history panel
    'chatHistory.title': 'سجل المحادثات',
    'chatHistory.noHistory': 'لا توجد محادثات سابقة',
    'chatHistory.noHistoryDesc': 'محادثاتك مع الذكاء الاصطناعي ستظهر هنا',
    'chatHistory.clearAll': 'مسح السجل بالكامل',
    'chatHistory.delete': 'حذف',
    
    // Voice recorder
    'voiceRecorder.title': 'تسجيل الصوت',
    'voiceRecorder.recording': 'جارٍ التسجيل',
    'voiceRecorder.start': 'بدء التسجيل',
    'voiceRecorder.stop': 'وقف التسجيل',
    'voiceRecorder.send': 'إرسال',
    'voiceRecorder.cancel': 'إلغاء',
    'voiceRecorder.notSupported': 'متصفحك لا يدعم تسجيل الصوت. يرجى استخدام متصفح حديث.',
    'voiceRecorder.error': 'خطأ في التسجيل',
    
    // File uploads
    'fileUpload.supportedTypes': 'جميع الصيغ مدعومة',
    'fileUpload.optional': 'اختياري',
    'fileUpload.clickToUpload': 'اضغط لرفع أي ملف (صورة، فيديو، نص، صوت، مستند)',
    
    // Messages
    'messages.welcome': 'مرحباً بك في خدمة الذكاء الاصطناعي الطبي! كيف يمكنني مساعدتك اليوم؟',
    'messages.processing': 'شكراً لرسالتك. أقوم الآن بتحليل المعلومات المقدمة وسأقوم بالرد عليك في أقرب وقت ممكن.',
    
    // File types
    'fileType.image': 'صورة',
    'fileType.video': 'فيديو',
    'fileType.audio': 'صوت',
    'fileType.document': 'مستند',
    'fileType.text': 'نص',
    
    // Time
    'time.justNow': 'الآن',
    'time.minute': 'دقيقة',
    'time.minutes': 'دقائق',
    'time.hour': 'ساعة',
    'time.hours': 'ساعات',
    'time.day': 'يوم',
    'time.days': 'أيام',
    
    // Confirmation
    'confirm.clearHistory': 'هل أنت متأكد من مسح سجل المحادثات بالكامل؟',
    'confirm.saveChat': 'لا توجد محادثة لحفظها',
    'confirm.saveChatSuccess': 'تم حفظ المحادثة بنجاح!',
    'confirm.saveChatError': 'حدث خطأ أثناء حفظ المحادثة',
    
    // Navigation
    'nav.home': 'الرئيسية',
    'nav.submitAnalysis': 'إرسال تحليل',
    'nav.results': 'النتائج',
    'nav.previousResults': 'نتائج سابقة',
    'nav.subscriptions': 'الاشتراكات',
    'nav.profile': 'الملف الشخصي',
    'nav.paymentMethods': 'وسائل الدفع',
    'nav.subscriptionManagement': 'إدارة الاشتراك',
    'nav.signOut': 'تسجيل الخروج',
    'nav.signIn': 'تسجيل الدخول',
    'nav.signUp': 'حساب جديد',
    
    // Language names
    'language.ar': 'العربية',
    'language.en': 'English',
    'language.fr': 'Français',
  },
  en: {
    // Chat interface
    'aiChat.title': 'Medical AI Assistant',
    'aiChat.description': 'Upload files and chat with the medical AI assistant',
    'aiChat.inputPlaceholder': 'Type your message here...',
    'aiChat.sendButton': 'Send',
    'aiChat.attachFile': 'Attach File',
    'aiChat.recordVoice': 'Voice Record',
    'aiChat.newChat': 'New Chat',
    'aiChat.chatHistory': 'Chat History',
    'aiChat.saveChat': 'Save Chat',
    'aiChat.supportedFiles': 'You can upload any type of files: images, videos, text, audio, and documents',
    
    // Chat history panel
    'chatHistory.title': 'Chat History',
    'chatHistory.noHistory': 'No previous conversations',
    'chatHistory.noHistoryDesc': 'Your conversations with AI will appear here',
    'chatHistory.clearAll': 'Clear All History',
    'chatHistory.delete': 'Delete',
    
    // Voice recorder
    'voiceRecorder.title': 'Voice Recording',
    'voiceRecorder.recording': 'Recording',
    'voiceRecorder.start': 'Start Recording',
    'voiceRecorder.stop': 'Stop Recording',
    'voiceRecorder.send': 'Send',
    'voiceRecorder.cancel': 'Cancel',
    'voiceRecorder.notSupported': 'Your browser does not support voice recording. Please use a modern browser.',
    'voiceRecorder.error': 'Recording error',
    
    // File uploads
    'fileUpload.supportedTypes': 'All formats supported',
    'fileUpload.optional': 'Optional',
    'fileUpload.clickToUpload': 'Click to upload any file (image, video, text, audio, document)',
    
    // Messages
    'messages.welcome': 'Welcome to the medical AI service! How can I help you today?',
    'messages.processing': 'Thank you for your message. I am now analyzing the provided information and will respond as soon as possible.',
    
    // File types
    'fileType.image': 'Image',
    'fileType.video': 'Video',
    'fileType.audio': 'Audio',
    'fileType.document': 'Document',
    'fileType.text': 'Text',
    
    // Time
    'time.justNow': 'Just now',
    'time.minute': 'minute',
    'time.minutes': 'minutes',
    'time.hour': 'hour',
    'time.hours': 'hours',
    'time.day': 'day',
    'time.days': 'days',
    
    // Confirmation
    'confirm.clearHistory': 'Are you sure you want to clear all chat history?',
    'confirm.saveChat': 'No conversation to save',
    'confirm.saveChatSuccess': 'Chat saved successfully!',
    'confirm.saveChatError': 'Error saving chat',
    
    // Navigation
    'nav.home': 'Home',
    'nav.submitAnalysis': 'Submit Analysis',
    'nav.results': 'Results',
    'nav.previousResults': 'Previous Results',
    'nav.subscriptions': 'Subscriptions',
    'nav.profile': 'Profile',
    'nav.paymentMethods': 'Payment Methods',
    'nav.subscriptionManagement': 'Subscription Management',
    'nav.signOut': 'Sign Out',
    'nav.signIn': 'Sign In',
    'nav.signUp': 'Sign Up',
    
    // Language names
    'language.ar': 'العربية',
    'language.en': 'English',
    'language.fr': 'Français',
  },
  fr: {
    // Chat interface
    'aiChat.title': 'Assistant IA Médical',
    'aiChat.description': 'Téléchargez des fichiers et chattez avec l\'assistant IA médical',
    'aiChat.inputPlaceholder': 'Tapez votre message ici...',
    'aiChat.sendButton': 'Envoyer',
    'aiChat.attachFile': 'Joindre un fichier',
    'aiChat.recordVoice': 'Enregistrement vocal',
    'aiChat.newChat': 'Nouvelle discussion',
    'aiChat.chatHistory': 'Historique des discussions',
    'aiChat.saveChat': 'Sauvegarder la discussion',
    'aiChat.supportedFiles': 'Vous pouvez télécharger tout type de fichiers : images, vidéos, textes, audio et documents',
    
    // Chat history panel
    'chatHistory.title': 'Historique des discussions',
    'chatHistory.noHistory': 'Aucune conversation précédente',
    'chatHistory.noHistoryDesc': 'Vos conversations avec l\'IA apparaîtront ici',
    'chatHistory.clearAll': 'Effacer tout l\'historique',
    'chatHistory.delete': 'Supprimer',
    
    // Voice recorder
    'voiceRecorder.title': 'Enregistrement vocal',
    'voiceRecorder.recording': 'Enregistrement en cours',
    'voiceRecorder.start': 'Démarrer l\'enregistrement',
    'voiceRecorder.stop': 'Arrêter l\'enregistrement',
    'voiceRecorder.send': 'Envoyer',
    'voiceRecorder.cancel': 'Annuler',
    'voiceRecorder.notSupported': 'Votre navigateur ne prend pas en charge l\'enregistrement vocal. Veuillez utiliser un navigateur moderne.',
    'voiceRecorder.error': 'Erreur d\'enregistrement',
    
    // File uploads
    'fileUpload.supportedTypes': 'Tous les formats sont supportés',
    'fileUpload.optional': 'Optionnel',
    'fileUpload.clickToUpload': 'Cliquez pour télécharger un fichier (image, vidéo, texte, audio, document)',
    
    // Messages
    'messages.welcome': 'Bienvenue dans le service d\'IA médicale ! Comment puis-je vous aider aujourd\'hui ?',
    'messages.processing': 'Merci pour votre message. J\'analyse maintenant les informations fournies et je répondrai dès que possible.',
    
    // File types
    'fileType.image': 'Image',
    'fileType.video': 'Vidéo',
    'fileType.audio': 'Audio',
    'fileType.document': 'Document',
    'fileType.text': 'Texte',
    
    // Time
    'time.justNow': 'À l\'instant',
    'time.minute': 'minute',
    'time.minutes': 'minutes',
    'time.hour': 'heure',
    'time.hours': 'heures',
    'time.day': 'jour',
    'time.days': 'jours',
    
    // Confirmation
    'confirm.clearHistory': 'Êtes-vous sûr de vouloir effacer tout l\'historique des discussions ?',
    'confirm.saveChat': 'Aucune conversation à sauvegarder',
    'confirm.saveChatSuccess': 'Discussion sauvegardée avec succès !',
    'confirm.saveChatError': 'Erreur lors de la sauvegarde de la discussion',
    
    // Navigation
    'nav.home': 'Accueil',
    'nav.submitAnalysis': 'Soumettre une analyse',
    'nav.results': 'Résultats',
    'nav.previousResults': 'Résultats précédents',
    'nav.subscriptions': 'Abonnements',
    'nav.profile': 'Profil',
    'nav.paymentMethods': 'Moyens de paiement',
    'nav.subscriptionManagement': 'Gestion de l\'abonnement',
    'nav.signOut': 'Se déconnecter',
    'nav.signIn': 'Se connecter',
    'nav.signUp': 'Créer un compte',
    
    // Language names
    'language.ar': 'العربية',
    'language.en': 'English',
    'language.fr': 'Français',
  }
};

export const useLanguage = () => {
  const context = useContext(LanguageContext);
  if (context === undefined) {
    throw new Error('useLanguage must be used within a LanguageProvider');
  }
  return context;
};

export const LanguageProvider = ({ children }: { children: React.ReactNode }) => {
  const [language, setLanguage] = useState<Language>('ar');

  // Load language preference from localStorage
  useEffect(() => {
    const savedLanguage = localStorage.getItem('language') as Language | null;
    if (savedLanguage && (savedLanguage === 'ar' || savedLanguage === 'en' || savedLanguage === 'fr')) {
      setLanguage(savedLanguage);
    }
  }, []);

  // Save language preference to localStorage
  const updateLanguage = (newLanguage: Language) => {
    setLanguage(newLanguage);
    localStorage.setItem('language', newLanguage);
  };

  // Translation function
  const t = (key: string): string => {
    return translations[language][key as keyof typeof translations.ar] || key;
  };

  const value: LanguageContextType = {
    language,
    setLanguage: updateLanguage,
    t
  };

  return (
    <LanguageContext.Provider value={value}>
      {children}
    </LanguageContext.Provider>
  );
};