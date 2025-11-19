import { Toaster } from "@/components/ui/toaster";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { AuthProvider } from "@/hooks/useAuth";
import { LocalAuthProvider } from "@/hooks/useLocalAuth";
import { DynamicThemeProvider } from "@/components/Theme/DynamicThemeProvider";
import { NotificationProvider } from "@/components/Notifications/NotificationProvider";
import { SidebarProvider } from "@/components/ui/sidebar";
import { LanguageProvider } from "@/hooks/useLanguage.tsx"; // Updated import with explicit .tsx extension
import Index from "./pages/Index";
import SubmitTest from "./pages/SubmitTest";
import Results from "./pages/Results";
import Auth from "./pages/Auth";
import Subscription from "./pages/Subscription";
import PaymentMethods from "./pages/PaymentMethods";
import Profile from "./pages/Profile";
import NotFound from "./pages/NotFound";
import ProtectedRoute from "./components/Layout/ProtectedRoute";
import ConditionalSidebar from "./components/Layout/ConditionalSidebar";
import Navbar from "./components/Layout/Navbar";
import Dashboard from "./pages/Dashboard";
import HealthConsultation from "./pages/HealthConsultation";
import HealthTracking from "./pages/HealthTracking";
import CommunitySupport from "./pages/CommunitySupport";
import QuickTests from "./pages/QuickTests";
import Archive from "./pages/Archive";
import ScheduledTests from "./pages/ScheduledTests";
import TrackSamples from "./pages/TrackSamples";
import Notifications from "./pages/Notifications";
import Settings from "./pages/Settings";
import ApiDocs from "./pages/ApiDocs";
import TestAuth from "./pages/TestAuth";
import AdminDashboard from "./pages/AdminDashboard";
import DataManagement from "./pages/DataManagement";
import UserManagement from "./pages/UserManagement";
import Reports from "./pages/Reports";
import DatabaseDiagnosis from "./pages/DatabaseDiagnosis";
import DatabaseFix from "./pages/DatabaseFix";
import LocalDatabaseSetup from "./pages/LocalDatabaseSetup";
import LocalAuth from "./pages/LocalAuth";
import LocalAuthPage from "./pages/LocalAuthPage";
import AiAnalysis from "./pages/AiAnalysis";
import HealthChallenges from "./pages/HealthChallenges";
import MedicationReminders from "./pages/MedicationReminders";
import Faq from "./pages/Faq";
import UserGuide from "./pages/UserGuide";
import PrivacySecurity from "./pages/PrivacySecurity";
import NotificationSettings from "./pages/NotificationSettings";
import AdvancedReports from "./pages/AdvancedReports";
import DeviceIntegration from "./pages/DeviceIntegration";
import Laboratories from "./pages/Laboratories";
import AIChat from "./pages/AIChat";
import SharedChat from "./pages/SharedChat";
import MedicalReference from './pages/MedicalReference';
import InteractiveAssistant from './pages/InteractiveAssistant';
import MedicalAnalyticsDashboard from './pages/MedicalAnalyticsDashboard';
import DoctorPatientChatPage from './pages/DoctorPatientChat';
import LanguageTestPage from './pages/LanguageTestPage';
import SuperAdminDashboard from './pages/SuperAdminDashboard';
import VersionControlDashboard from './pages/VersionControlDashboard';
import ModelTrainingDashboard from './pages/ModelTrainingDashboard';
import ModelPredictionPage from './pages/ModelPredictionPage';
import HumanBodySystems from './pages/HumanBodySystems';
import RespiratoryDeviceIntegration from './pages/RespiratoryDeviceIntegration';

const queryClient = new QueryClient();

const App = () => {
  return (
    <DynamicThemeProvider defaultTheme="light" storageKey="sihti-shifa-theme">
      <QueryClientProvider client={queryClient}>
        <LocalAuthProvider>
          <NotificationProvider>
            <LanguageProvider> {/* Added LanguageProvider */}
              <TooltipProvider>
                <Toaster />
                <Sonner />
                <BrowserRouter>
                  <SidebarProvider>
                    <div className="min-h-screen flex w-full">
                      <ConditionalSidebar />
                      <div className="flex-1 flex flex-col">
                        <Navbar />
                        
                        <main className="flex-1 bg-gray-50">
                          <Routes>
                            <Route path="/auth" element={<Auth />} />
                            <Route path="/" element={<Index />} />
                            <Route path="/subscription" element={<Subscription />} />
                            <Route 
                              path="/dashboard" 
                              element={
                                <ProtectedRoute>
                                  <Dashboard />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/health-consultation" 
                              element={
                                <ProtectedRoute>
                                  <HealthConsultation />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/health-tracking" 
                              element={
                                <ProtectedRoute>
                                  <HealthTracking />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/community" 
                              element={
                                <ProtectedRoute>
                                  <CommunitySupport />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/submit-test" 
                              element={
                                <ProtectedRoute>
                                  <SubmitTest />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/results" 
                              element={
                                <ProtectedRoute>
                                  <Results />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/quick-tests" 
                              element={
                                <ProtectedRoute>
                                  <QuickTests />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/archive" 
                              element={
                                <ProtectedRoute>
                                  <Archive />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/scheduled-tests" 
                              element={
                                <ProtectedRoute>
                                  <ScheduledTests />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/track-samples" 
                              element={
                                <ProtectedRoute>
                                  <TrackSamples />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/notifications" 
                              element={
                                <ProtectedRoute>
                                  <Notifications />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/settings" 
                              element={
                                <ProtectedRoute>
                                  <Settings />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/api-docs" 
                              element={
                                <ProtectedRoute>
                                  <ApiDocs />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/payment-methods" 
                              element={
                                <ProtectedRoute>
                                  <PaymentMethods />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/profile" 
                              element={
                                <ProtectedRoute>
                                  <Profile />
                                </ProtectedRoute>
                              } 
                            />
                            <Route path="/test-auth" element={<TestAuth />} />
                            <Route path="/admin" element={<AdminDashboard />} />
                            <Route path="/data-management" element={<DataManagement />} />
                            <Route path="/user-management" element={<UserManagement />} />
                            <Route path="/reports" element={<Reports />} />
                            <Route path="/database-diagnosis" element={<DatabaseDiagnosis />} />
                            <Route path="/database-fix" element={<DatabaseFix />} />
                            <Route path="/local-database" element={<LocalDatabaseSetup />} />
                            <Route path="/local-auth" element={<LocalAuth />} />
                            <Route path="/local-login" element={<LocalAuthPage />} />
                            <Route 
                              path="/ai-analysis" 
                              element={
                                <ProtectedRoute>
                                  <AiAnalysis />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/health-challenges" 
                              element={
                                <ProtectedRoute>
                                  <HealthChallenges />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/medication-reminders" 
                              element={
                                <ProtectedRoute>
                                  <MedicationReminders />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/faq" 
                              element={
                                <ProtectedRoute>
                                  <Faq />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/user-guide" 
                              element={
                                <ProtectedRoute>
                                  <UserGuide />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/privacy-security" 
                              element={
                                <ProtectedRoute>
                                  <PrivacySecurity />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/notification-settings" 
                              element={
                                <ProtectedRoute>
                                  <NotificationSettings />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/advanced-reports"
                              element={
                                <ProtectedRoute>
                                  <AdvancedReports />
                                </ProtectedRoute>
                              }
                            />
                            <Route 
                              path="/device-integration"
                              element={
                                <ProtectedRoute>
                                  <DeviceIntegration />
                                </ProtectedRoute>
                              }
                            />
                            <Route 
                              path="/respiratory-devices"
                              element={
                                <ProtectedRoute>
                                  <RespiratoryDeviceIntegration />
                                </ProtectedRoute>
                              }
                            />
                            <Route 
                              path="/laboratories"
                              element={
                                <ProtectedRoute>
                                  <Laboratories />
                                </ProtectedRoute>
                              }
                            />
                            <Route 
                              path="/ai-chat" 
                              element={
                                <ProtectedRoute>
                                  <AIChat />
                                </ProtectedRoute>
                              } 
                            />
                            <Route path="/shared-chat/:chatId" element={<SharedChat />} />
                            <Route path="/medical-reference" 
                              element={
                                <ProtectedRoute>
                                  <MedicalReference />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/interactive-assistant" 
                              element={
                                <ProtectedRoute>
                                  <InteractiveAssistant />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/medical-analytics" 
                              element={
                                <ProtectedRoute>
                                  <MedicalAnalyticsDashboard />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/doctor-patient-chat" 
                              element={
                                <ProtectedRoute>
                                  <DoctorPatientChatPage />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/language-test" 
                              element={
                                <ProtectedRoute>
                                  <LanguageTestPage />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/super-admin" 
                              element={
                                <ProtectedRoute>
                                  <SuperAdminDashboard />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/version-control" 
                              element={
                                <ProtectedRoute>
                                  <VersionControlDashboard />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/model-training" 
                              element={
                                <ProtectedRoute>
                                  <ModelTrainingDashboard />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/model-prediction" 
                              element={
                                <ProtectedRoute>
                                  <ModelPredictionPage />
                                </ProtectedRoute>
                              } 
                            />
                            <Route 
                              path="/human-body-systems" 
                              element={
                                <ProtectedRoute>
                                  <HumanBodySystems />
                                </ProtectedRoute>
                              } 
                            />
                            <Route path="*" element={<NotFound />} />
                          </Routes>
                        </main>
                      </div>
                    </div>
                  </SidebarProvider>
                </BrowserRouter>
              </TooltipProvider>
            </LanguageProvider> {/* Added LanguageProvider */}
          </NotificationProvider>
        </LocalAuthProvider>
      </QueryClientProvider>
    </DynamicThemeProvider>
  );
};

export default App;