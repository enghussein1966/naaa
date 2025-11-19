import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  Sidebar,
  SidebarContent,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarHeader,
  SidebarFooter,
  SidebarSeparator,
  useSidebar,
} from '@/components/ui/sidebar';
import {
  Home,
  FlaskConical,
  FileText,
  Info,
  MessageSquare,
  AlertTriangle,
  Star,
  Microscope,
  Building,
  Users,
  ChevronRight,
  ChevronDown,
  Settings,
  CreditCard,
  Bell,
  HelpCircle,
  BookOpen,
  Shield,
  Zap,
  Trophy,
  Activity,
  BarChart3,
  Calendar,
  Search,
  Download,
  Upload,
  Globe,
  Phone,
  Mail,
  MapPin,
  Clock,
  Camera,
  Stethoscope,
  Database,
  Wrench,
  HardDrive,
  User,
  GitBranch,
  Cpu,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { useLanguage } from '@/hooks/useLanguage';
import AboutPlatformDialog from '@/components/Support/AboutPlatformDialog';
import ContactSupportDialog from '@/components/Support/ContactSupportDialog';
import SupportTeamDialog from '@/components/Support/SupportTeamDialog';
import ReportIssueDialog from '@/components/Support/ReportIssueDialog';
import RatingDialog from '@/components/Support/RatingDialog';
import LabRegistrationDialog from '@/components/Lab/LabRegistrationDialog';

const AppSidebar = () => {
  const location = useLocation();
  const { state } = useSidebar();
  const { language, t } = useLanguage();
  const [expandedSections, setExpandedSections] = useState<Record<string, boolean>>({
    main: true,
    analysis: false,
    health: false,
    support: false,
    lab: false,
    settings: false,
    advanced: false,
  });
  
  // Dialog states
  const [aboutOpen, setAboutOpen] = useState(false);
  const [contactOpen, setContactOpen] = useState(false);
  const [teamOpen, setTeamOpen] = useState(false);
  const [reportOpen, setReportOpen] = useState(false);
  const [ratingOpen, setRatingOpen] = useState(false);
  const [labRegOpen, setLabRegOpen] = useState(false);

  const toggleSection = (section: string) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }));
  };

  const isActive = (path: string) => location.pathname === path;

  // Multilingual menu items
  const getMenuItems = () => {
    switch (language) {
      case 'en':
        return {
          mainMenu: [
            { title: 'Home', url: '/', icon: Home, badge: null },
            { title: 'Dashboard', url: '/dashboard', icon: BarChart3, badge: 'New' },
            { title: 'Profile', url: '/profile', icon: Users, badge: null },
            { title: 'Notifications', url: '/notifications', icon: Bell, badge: '3' },
          ],
          analysisMenu: [
            { title: 'Submit Analysis', url: '/submit-test', icon: FlaskConical, badge: null },
            { title: 'Results', url: '/results', icon: FileText, badge: null },
            { title: 'Track Samples', url: '/track-samples', icon: Search, badge: null },
            { title: 'Scheduled Tests', url: '/scheduled-tests', icon: Calendar, badge: '2' },
            { title: 'Quick Tests', url: '/quick-tests', icon: Zap, badge: 'New' },
            { title: 'Archive', url: '/archive', icon: Download, badge: null },
          ],
          healthMenu: [
            { title: 'Health Tracking', url: '/health-tracking', icon: Activity, badge: 'New' },
            { title: 'Medical Consultation', url: '/health-consultation', icon: Stethoscope, badge: null },
            { title: 'Health Community', url: '/community', icon: Users, badge: 'Featured' },
            { title: 'Health Challenges', url: '/health-challenges', icon: Trophy, badge: null },
            { title: 'Medication Reminders', url: '/medication-reminders', icon: Clock, badge: null },
            { title: 'Human Body Systems', url: '/human-body-systems', icon: BookOpen, badge: 'New' },
          ],
          supportMenu: [
            { title: 'About Platform', icon: Info, onClick: () => setAboutOpen(true), badge: null },
            { title: 'Contact Support', icon: MessageSquare, onClick: () => setContactOpen(true), badge: null },
            { title: 'Support Teams', icon: Users, onClick: () => setTeamOpen(true), badge: null },
            { title: 'Report Issue', icon: AlertTriangle, onClick: () => setReportOpen(true), badge: null },
            { title: 'Rate Service', icon: Star, onClick: () => setRatingOpen(true), badge: null },
            { title: 'FAQ', url: '/faq', icon: HelpCircle, badge: null },
            { title: 'User Guide', url: '/user-guide', icon: BookOpen, badge: null },
          ],
          settingsMenu: [
            { title: 'General Settings', url: '/settings', icon: Settings, badge: null },
            { title: 'Payment Methods', url: '/payment-methods', icon: CreditCard, badge: null },
            { title: 'Privacy & Security', url: '/privacy-security', icon: Shield, badge: null },
            { title: 'Subscriptions', url: '/subscription', icon: Trophy, badge: null },
            { title: 'Notification Settings', url: '/notification-settings', icon: Bell, badge: null },
          ],
          advancedMenu: [
            { title: 'AI Analysis', url: '/ai-analysis', icon: Activity, badge: 'AI' },
            { title: 'AI Chat', url: '/ai-chat', icon: MessageSquare, badge: 'New' },
            { title: 'Advanced Reports', url: '/advanced-reports', icon: BarChart3, badge: 'Pro' },
            { title: 'Device Integration', url: '/ai-chat', icon: Camera, badge: 'Tech' },
            { title: 'Medical Reference', url: '/medical-reference', icon: BookOpen, badge: 'New' },
            { title: 'Data Export', url: '/data-export', icon: Upload, badge: null },
            { title: 'Database Diagnosis', url: '/database-diagnosis', icon: Database, badge: 'Fix' },
            { title: 'Database Repair', url: '/database-fix', icon: Wrench, badge: 'Fix' },
            { title: 'Local Database', url: '/local-database', icon: HardDrive, badge: 'Local' },
            { title: 'Local Login', url: '/local-auth', icon: User, badge: 'Local' },
            { title: 'API Documentation', url: '/api-docs', icon: Globe, badge: 'Dev' },
            { title: 'Language Test', url: '/language-test', icon: Globe, badge: 'New' },
            { title: 'Super Admin Dashboard', url: '/super-admin', icon: Shield, badge: 'Admin' },
            { title: 'Version Control', url: '/version-control', icon: GitBranch, badge: 'New' },
            { title: 'Model Training', url: '/model-training', icon: Cpu, badge: 'AI' },
            { title: 'Model Prediction', url: '/model-prediction', icon: Zap, badge: 'New' },
          ],
          sectionLabels: {
            main: 'Main Menu',
            analysis: 'Analysis & Tests',
            health: 'Health & Wellness',
            support: 'Support & Help',
            settings: 'Settings',
            advanced: 'Advanced Features',
            lab: 'Laboratory Services',
          },
          footer: {
            phone: '+1 555 123 4567',
            email: 'info@sehaty-shifa.com',
            support: '24/7 Support',
            copyright: '© 2024 Sehaty Shifa',
            rights: 'All Rights Reserved',
          }
        };
      case 'fr':
        return {
          mainMenu: [
            { title: 'Accueil', url: '/', icon: Home, badge: null },
            { title: 'Tableau de bord', url: '/dashboard', icon: BarChart3, badge: 'Nouveau' },
            { title: 'Profil', url: '/profile', icon: Users, badge: null },
            { title: 'Notifications', url: '/notifications', icon: Bell, badge: '3' },
          ],
          analysisMenu: [
            { title: 'Soumettre une analyse', url: '/submit-test', icon: FlaskConical, badge: null },
            { title: 'Résultats', url: '/results', icon: FileText, badge: null },
            { title: 'Suivi des échantillons', url: '/track-samples', icon: Search, badge: null },
            { title: 'Tests programmés', url: '/scheduled-tests', icon: Calendar, badge: '2' },
            { title: 'Tests rapides', url: '/quick-tests', icon: Zap, badge: 'Nouveau' },
            { title: 'Archive', url: '/archive', icon: Download, badge: null },
          ],
          healthMenu: [
            { title: 'Suivi de santé', url: '/health-tracking', icon: Activity, badge: 'Nouveau' },
            { title: 'Consultation médicale', url: '/health-consultation', icon: Stethoscope, badge: null },
            { title: 'Communauté santé', url: '/community', icon: Users, badge: 'Mis en avant' },
            { title: 'Défis de santé', url: '/health-challenges', icon: Trophy, badge: null },
            { title: 'Rappels de médicaments', url: '/medication-reminders', icon: Clock, badge: null },
            { title: 'Systèmes du corps humain', url: '/human-body-systems', icon: BookOpen, badge: 'Nouveau' },
          ],
          supportMenu: [
            { title: 'À propos de la plateforme', icon: Info, onClick: () => setAboutOpen(true), badge: null },
            { title: 'Contacter le support', icon: MessageSquare, onClick: () => setContactOpen(true), badge: null },
            { title: 'Équipes de support', icon: Users, onClick: () => setTeamOpen(true), badge: null },
            { title: 'Signaler un problème', icon: AlertTriangle, onClick: () => setReportOpen(true), badge: null },
            { title: 'Évaluer le service', icon: Star, onClick: () => setRatingOpen(true), badge: null },
            { title: 'FAQ', url: '/faq', icon: HelpCircle, badge: null },
            { title: 'Guide utilisateur', url: '/user-guide', icon: BookOpen, badge: null },
          ],
          settingsMenu: [
            { title: 'Paramètres généraux', url: '/settings', icon: Settings, badge: null },
            { title: 'Moyens de paiement', url: '/payment-methods', icon: CreditCard, badge: null },
            { title: 'Confidentialité et sécurité', url: '/privacy-security', icon: Shield, badge: null },
            { title: 'Abonnements', url: '/subscription', icon: Trophy, badge: null },
            { title: 'Paramètres de notification', url: '/notification-settings', icon: Bell, badge: null },
          ],
          advancedMenu: [
            { title: 'Analyse IA', url: '/ai-analysis', icon: Activity, badge: 'IA' },
            { title: 'Chat IA', url: '/ai-chat', icon: MessageSquare, badge: 'Nouveau' },
            { title: 'Rapports avancés', url: '/advanced-reports', icon: BarChart3, badge: 'Pro' },
            { title: 'Intégration appareils', url: '/ai-chat', icon: Camera, badge: 'Tech' },
            { title: 'Référence médicale', url: '/medical-reference', icon: BookOpen, badge: 'Nouveau' },
            { title: 'Export de données', url: '/data-export', icon: Upload, badge: null },
            { title: 'Diagnostic base de données', url: '/database-diagnosis', icon: Database, badge: 'Réparation' },
            { title: 'Réparation base de données', url: '/database-fix', icon: Wrench, badge: 'Réparation' },
            { title: 'Base de données locale', url: '/local-database', icon: HardDrive, badge: 'Local' },
            { title: 'Connexion locale', url: '/local-auth', icon: User, badge: 'Local' },
            { title: 'Documentation API', url: '/api-docs', icon: Globe, badge: 'Dev' },
            { title: 'Test des langues', url: '/language-test', icon: Globe, badge: 'Nouveau' },
            { title: 'Tableau de bord super admin', url: '/super-admin', icon: Shield, badge: 'Admin' },
            { title: 'Contrôle des versions', url: '/version-control', icon: GitBranch, badge: 'Nouveau' },
            { title: 'Entraînement des modèles', url: '/model-training', icon: Cpu, badge: 'IA' },
            { title: 'Prédiction des modèles', url: '/model-prediction', icon: Zap, badge: 'Nouveau' },
          ],
          sectionLabels: {
            main: 'Menu principal',
            analysis: 'Analyses et tests',
            health: 'Santé et bien-être',
            support: 'Support et aide',
            settings: 'Paramètres',
            advanced: 'Fonctionnalités avancées',
            lab: 'Services de laboratoire',
          },
          footer: {
            phone: '+33 1 23 45 67 89',
            email: 'info@sehaty-shifa.fr',
            support: 'Support 24/7',
            copyright: '© 2024 Sehaty Shifa',
            rights: 'Tous droits réservés',
          }
        };
      case 'ar':
      default:
        return {
          mainMenu: [
            { title: 'الصفحة الرئيسية', url: '/', icon: Home, badge: null },
            { title: 'لوحة التحكم', url: '/dashboard', icon: BarChart3, badge: 'جديد' },
            { title: 'الملف الشخصي', url: '/profile', icon: Users, badge: null },
            { title: 'الإشعارات', url: '/notifications', icon: Bell, badge: '3' },
          ],
          analysisMenu: [
            { title: 'إرسال تحليل', url: '/submit-test', icon: FlaskConical, badge: null },
            { title: 'النتائج', url: '/results', icon: FileText, badge: null },
            { title: 'تتبع العينات', url: '/track-samples', icon: Search, badge: null },
            { title: 'التحاليل المجدولة', url: '/scheduled-tests', icon: Calendar, badge: '2' },
            { title: 'التحاليل السريعة', url: '/quick-tests', icon: Zap, badge: 'جديد' },
            { title: 'الأرشيف', url: '/archive', icon: Download, badge: null },
          ],
          healthMenu: [
            { title: 'تتبع الصحة', url: '/health-tracking', icon: Activity, badge: 'جديد' },
            { title: 'الاستشارات الطبية', url: '/health-consultation', icon: Stethoscope, badge: null },
            { title: 'مجتمع الصحة', url: '/community', icon: Users, badge: 'مميز' },
            { title: 'التحديات الصحية', url: '/health-challenges', icon: Trophy, badge: null },
            { title: 'تذكيرات الأدوية', url: '/medication-reminders', icon: Clock, badge: null },
            { title: 'أنظمة الجسم البشري', url: '/human-body-systems', icon: BookOpen, badge: 'جديد' },
          ],
          supportMenu: [
            { title: 'حول المنصة', icon: Info, onClick: () => setAboutOpen(true), badge: null },
            { title: 'اتصال بفريق الدعم', icon: MessageSquare, onClick: () => setContactOpen(true), badge: null },
            { title: 'الفرق الداعمة', icon: Users, onClick: () => setTeamOpen(true), badge: null },
            { title: 'إبلاغ عن مشكلة', icon: AlertTriangle, onClick: () => setReportOpen(true), badge: null },
            { title: 'تقييم الخدمة', icon: Star, onClick: () => setRatingOpen(true), badge: null },
            { title: 'الأسئلة الشائعة', url: '/faq', icon: HelpCircle, badge: null },
            { title: 'دليل المستخدم', url: '/user-guide', icon: BookOpen, badge: null },
          ],
          settingsMenu: [
            { title: 'الإعدادات العامة', url: '/settings', icon: Settings, badge: null },
            { title: 'طرق الدفع', url: '/payment-methods', icon: CreditCard, badge: null },
            { title: 'الخصوصية والأمان', url: '/privacy-security', icon: Shield, badge: null },
            { title: 'الاشتراكات', url: '/subscription', icon: Trophy, badge: null },
            { title: 'إعدادات الإشعارات', url: '/notification-settings', icon: Bell, badge: null },
          ],
          advancedMenu: [
            { title: 'تحليل الذكاء الاصطناعي', url: '/ai-analysis', icon: Activity, badge: 'AI' },
            { title: 'محادثة الذكاء الاصطناعي', url: '/ai-chat', icon: MessageSquare, badge: 'جديد' },
            { title: 'التقارير المتقدمة', url: '/advanced-reports', icon: BarChart3, badge: 'برو' },
            { title: 'الربط مع الأجهزة', url: '/ai-chat', icon: Camera, badge: 'تقني' },
            { title: 'المرجع الطبي', url: '/medical-reference', icon: BookOpen, badge: 'جديد' },
            { title: 'تصدير البيانات', url: '/data-export', icon: Upload, badge: null },
            { title: 'تشخيص قاعدة البيانات', url: '/database-diagnosis', icon: Database, badge: 'إصلاح' },
            { title: 'إصلاح قاعدة البيانات', url: '/database-fix', icon: Wrench, badge: 'إصلاح' },
            { title: 'قاعدة البيانات المحلية', url: '/local-database', icon: HardDrive, badge: 'محلي' },
            { title: 'تسجيل دخول محلي', url: '/local-auth', icon: User, badge: 'محلي' },
            { title: 'واجهة برمجة التطبيقات', url: '/api-docs', icon: Globe, badge: 'مطور' },
            { title: 'اختبار اللغات', url: '/language-test', icon: Globe, badge: 'جديد' },
            { title: 'لوحة المشرف الشامل', url: '/super-admin', icon: Shield, badge: 'إدارة' },
            { title: 'التحكم في الإصدارات', url: '/version-control', icon: GitBranch, badge: 'جديد' },
            { title: 'تدريب النماذج', url: '/model-training', icon: Cpu, badge: 'AI' },
            { title: 'تنبؤ النماذج', url: '/model-prediction', icon: Zap, badge: 'جديد' },
          ],
          sectionLabels: {
            main: 'القائمة الرئيسية',
            analysis: 'التحاليل والفحوصات',
            health: 'الصحة والعافية',
            support: 'الدعم والمساعدة',
            settings: 'الإعدادات',
            advanced: 'الميزات المتقدمة',
            lab: 'خدمات المختبرات',
          },
          footer: {
            phone: '+964 781 642 4887',
            email: 'info@sehaty-shifa.iq',
            support: 'دعم 24/7',
            copyright: '© 2024 صحتي شفاء',
            rights: 'جميع الحقوق محفوظة',
          }
        };
    }
  };

  const menuItems = getMenuItems();

  return (
    <>
      <Sidebar className="border-r">
        <SidebarHeader className="p-4">
          <div className="flex items-center space-x-2 space-x-reverse">
            <div className="p-2 bg-medical-blue rounded-lg">
              <Microscope className="h-6 w-6 text-white" />
            </div>
            {state === 'expanded' && (
              <div>
                <h2 className="text-lg font-bold text-medical-blue">
                  {language === 'en' ? 'Sehaty Shifa' : language === 'fr' ? 'Sehaty Shifa' : 'صحتي شفاء'}
                </h2>
                <p className="text-xs text-gray-500">
                  {language === 'en' ? 'Advanced Medical Analysis Platform' : 
                   language === 'fr' ? 'Plateforme d\'analyses médicales avancées' : 
                   'منصة التحاليل الطبية المتقدمة'}
                </p>
              </div>
            )}
          </div>
        </SidebarHeader>

        <SidebarContent>
          {/* Main Navigation */}
          <SidebarGroup>
            <SidebarGroupLabel 
              className="flex items-center justify-between cursor-pointer"
              onClick={() => toggleSection('main')}
            >
              <span>{menuItems.sectionLabels.main}</span>
              {state === 'expanded' && (
                expandedSections.main ? <ChevronDown className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />
              )}
            </SidebarGroupLabel>
            {expandedSections.main && (
              <SidebarGroupContent>
                <SidebarMenu>
                  {menuItems.mainMenu.map((item) => (
                    <SidebarMenuItem key={item.title}>
                      <SidebarMenuButton asChild isActive={isActive(item.url)}>
                        <Link to={item.url}>
                          <item.icon className="h-4 w-4" />
                          {state === 'expanded' && (
                            <div className="flex items-center justify-between w-full">
                              <span>{item.title}</span>
                              {item.badge && (
                                <Badge variant={item.badge === 'جديد' || item.badge === 'New' || item.badge === 'Nouveau' ? 'default' : 'secondary'} className="text-xs">
                                  {item.badge}
                                </Badge>
                              )}
                            </div>
                          )}
                        </Link>
                      </SidebarMenuButton>
                    </SidebarMenuItem>
                  ))}
                </SidebarMenu>
              </SidebarGroupContent>
            )}
          </SidebarGroup>

          <SidebarSeparator />

          {/* Analysis & Tests Section */}
          <SidebarGroup>
            <SidebarGroupLabel 
              className="flex items-center justify-between cursor-pointer"
              onClick={() => toggleSection('analysis')}
            >
              <span>{menuItems.sectionLabels.analysis}</span>
              {state === 'expanded' && (
                expandedSections.analysis ? <ChevronDown className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />
              )}
            </SidebarGroupLabel>
            {expandedSections.analysis && (
              <SidebarGroupContent>
                <SidebarMenu>
                  {menuItems.analysisMenu.map((item) => (
                    <SidebarMenuItem key={item.title}>
                      <SidebarMenuButton asChild isActive={isActive(item.url)}>
                        <Link to={item.url}>
                          <item.icon className="h-4 w-4" />
                          {state === 'expanded' && (
                            <div className="flex items-center justify-between w-full">
                              <span>{item.title}</span>
                              {item.badge && (
                                <Badge variant={item.badge === 'جديد' || item.badge === 'New' || item.badge === 'Nouveau' ? 'default' : 'secondary'} className="text-xs">
                                  {item.badge}
                                </Badge>
                              )}
                            </div>
                          )}
                        </Link>
                      </SidebarMenuButton>
                    </SidebarMenuItem>
                  ))}
                </SidebarMenu>
              </SidebarGroupContent>
            )}
          </SidebarGroup>

          <SidebarSeparator />

          {/* Health Tracking Section - NEW */}
          <SidebarGroup>
            <SidebarGroupLabel 
              className="flex items-center justify-between cursor-pointer"
              onClick={() => toggleSection('health')}
            >
              <span>{menuItems.sectionLabels.health}</span>
              {state === 'expanded' && (
                expandedSections.health ? <ChevronDown className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />
              )}
            </SidebarGroupLabel>
            {expandedSections.health && (
              <SidebarGroupContent>
                <SidebarMenu>
                  {menuItems.healthMenu.map((item) => (
                    <SidebarMenuItem key={item.title}>
                      <SidebarMenuButton asChild isActive={isActive(item.url)}>
                        <Link to={item.url}>
                          <item.icon className="h-4 w-4" />
                          {state === 'expanded' && (
                            <div className="flex items-center justify-between w-full">
                              <span>{item.title}</span>
                              {item.badge && (
                                <Badge variant={item.badge === 'جديد' || item.badge === 'New' || item.badge === 'Nouveau' || item.badge === 'مميز' || item.badge === 'Featured' || item.badge === 'Mis en avant' ? 'default' : 'secondary'} className="text-xs">
                                  {item.badge}
                                </Badge>
                              )}
                            </div>
                          )}
                        </Link>
                      </SidebarMenuButton>
                    </SidebarMenuItem>
                  ))}
                </SidebarMenu>
              </SidebarGroupContent>
            )}
          </SidebarGroup>

          <SidebarSeparator />

          {/* Support Section */}
          <SidebarGroup>
            <SidebarGroupLabel 
              className="flex items-center justify-between cursor-pointer"
              onClick={() => toggleSection('support')}
            >
              <span>{menuItems.sectionLabels.support}</span>
              {state === 'expanded' && (
                expandedSections.support ? <ChevronDown className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />
              )}
            </SidebarGroupLabel>
            {expandedSections.support && (
              <SidebarGroupContent>
                <SidebarMenu>
                  {menuItems.supportMenu.map((item) => (
                    <SidebarMenuItem key={item.title}>
                      {item.url ? (
                        <SidebarMenuButton asChild isActive={isActive(item.url)}>
                          <Link to={item.url}>
                            <item.icon className="h-4 w-4" />
                            {state === 'expanded' && <span>{item.title}</span>}
                          </Link>
                        </SidebarMenuButton>
                      ) : (
                        <SidebarMenuButton onClick={item.onClick}>
                          <item.icon className="h-4 w-4" />
                          {state === 'expanded' && <span>{item.title}</span>}
                        </SidebarMenuButton>
                      )}
                    </SidebarMenuItem>
                  ))}
                </SidebarMenu>
              </SidebarGroupContent>
            )}
          </SidebarGroup>

          <SidebarSeparator />

          {/* Settings Section */}
          <SidebarGroup>
            <SidebarGroupLabel 
              className="flex items-center justify-between cursor-pointer"
              onClick={() => toggleSection('settings')}
            >
              <span>{menuItems.sectionLabels.settings}</span>
              {state === 'expanded' && (
                expandedSections.settings ? <ChevronDown className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />
              )}
            </SidebarGroupLabel>
            {expandedSections.settings && (
              <SidebarGroupContent>
                <SidebarMenu>
                  {menuItems.settingsMenu.map((item) => (
                    <SidebarMenuItem key={item.title}>
                      <SidebarMenuButton asChild isActive={isActive(item.url)}>
                        <Link to={item.url}>
                          <item.icon className="h-4 w-4" />
                          {state === 'expanded' && <span>{item.title}</span>}
                        </Link>
                      </SidebarMenuButton>
                    </SidebarMenuItem>
                  ))}
                </SidebarMenu>
              </SidebarGroupContent>
            )}
          </SidebarGroup>

          <SidebarSeparator />

          {/* Advanced Features Section */}
          <SidebarGroup>
            <SidebarGroupLabel 
              className="flex items-center justify-between cursor-pointer"
              onClick={() => toggleSection('advanced')}
            >
              <span>{menuItems.sectionLabels.advanced}</span>
              {state === 'expanded' && (
                expandedSections.advanced ? <ChevronDown className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />
              )}
            </SidebarGroupLabel>
            {expandedSections.advanced && (
              <SidebarGroupContent>
                <SidebarMenu>
                  {menuItems.advancedMenu.map((item) => (
                    <SidebarMenuItem key={item.title}>
                      <SidebarMenuButton asChild isActive={isActive(item.url)}>
                        <Link to={item.url}>
                          <item.icon className="h-4 w-4" />
                          {state === 'expanded' && (
                            <div className="flex items-center justify-between w-full">
                              <span>{item.title}</span>
                              {item.badge && (
                                <Badge 
                                  variant={item.badge === 'AI' || item.badge === 'IA' ? 'default' : 'outline'} 
                                  className="text-xs"
                                >
                                  {item.badge}
                                </Badge>
                              )}
                            </div>
                          )}
                        </Link>
                      </SidebarMenuButton>
                    </SidebarMenuItem>
                  ))}
                </SidebarMenu>
              </SidebarGroupContent>
            )}
          </SidebarGroup>

          <SidebarSeparator />

          {/* Lab Registration Section */}
          <SidebarGroup>
            <SidebarGroupLabel 
              className="flex items-center justify-between cursor-pointer"
              onClick={() => toggleSection('lab')}
            >
              <span>{menuItems.sectionLabels.lab}</span>
              {state === 'expanded' && (
                expandedSections.lab ? <ChevronDown className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />
              )}
            </SidebarGroupLabel>
            {expandedSections.lab && (
              <SidebarGroupContent>
                <SidebarMenu>
                  <SidebarMenuItem>
                    <SidebarMenuButton onClick={() => setLabRegOpen(true)}>
                      <Building className="h-4 w-4" />
                      {state === 'expanded' && (
                        <div className="flex items-center justify-between w-full">
                          <span>
                            {language === 'en' ? 'Register New Lab' : 
                             language === 'fr' ? 'Enregistrer un nouveau laboratoire' : 
                             'تسجيل مختبر جديد'}
                          </span>
                          <Badge variant="outline" className="text-xs bg-green-50 text-green-700">
                            {language === 'en' ? 'Join' : language === 'fr' ? 'Rejoindre' : 'انضم'}
                          </Badge>
                        </div>
                      )}
                    </SidebarMenuButton>
                  </SidebarMenuItem>
                  
                  <SidebarMenuItem>
                    <SidebarMenuButton asChild>
                      <Link to="/lab-directory">
                        <MapPin className="h-4 w-4" />
                        {state === 'expanded' && (
                          <span>
                            {language === 'en' ? 'Lab Directory' : 
                             language === 'fr' ? 'Annuaire des laboratoires' : 
                             'دليل المختبرات'}
                          </span>
                        )}
                      </Link>
                    </SidebarMenuButton>
                  </SidebarMenuItem>
                  
                  <SidebarMenuItem>
                    <SidebarMenuButton asChild>
                      <Link to="/lab-partnerships">
                        <Users className="h-4 w-4" />
                        {state === 'expanded' && (
                          <span>
                            {language === 'en' ? 'Partnerships' : 
                             language === 'fr' ? 'Partenariats' : 
                             'الشراكات'}
                          </span>
                        )}
                      </Link>
                    </SidebarMenuButton>
                  </SidebarMenuItem>
                </SidebarMenu>
              </SidebarGroupContent>
            )}
          </SidebarGroup>
        </SidebarContent>

        <SidebarFooter className="p-4">
          {state === 'expanded' && (
            <div className="space-y-3">
              <div className="flex items-center space-x-2 space-x-reverse text-xs text-gray-500">
                <Phone className="h-3 w-3" />
                <span>{menuItems.footer.phone}</span>
              </div>
              <div className="flex items-center space-x-2 space-x-reverse text-xs text-gray-500">
                <Mail className="h-3 w-3" />
                <span>{menuItems.footer.email}</span>
              </div>
              <div className="flex items-center space-x-2 space-x-reverse text-xs text-gray-500">
                <Clock className="h-3 w-3" />
                <span>{menuItems.footer.support}</span>
              </div>
              <div className="text-center text-xs text-gray-400 pt-2 border-t">
                <p>{menuItems.footer.copyright}</p>
                <p>{menuItems.footer.rights}</p>
              </div>
            </div>
          )}
        </SidebarFooter>
      </Sidebar>

      {/* Dialogs */}
      <AboutPlatformDialog open={aboutOpen} onOpenChange={setAboutOpen} />
      <ContactSupportDialog open={contactOpen} onOpenChange={setContactOpen} />
      <SupportTeamDialog open={teamOpen} onOpenChange={setTeamOpen} />
      <ReportIssueDialog open={reportOpen} onOpenChange={setReportOpen} />
      <RatingDialog open={ratingOpen} onOpenChange={setRatingOpen} />
      <LabRegistrationDialog open={labRegOpen} onOpenChange={setLabRegOpen} />
    </>
  );
};

export default AppSidebar;