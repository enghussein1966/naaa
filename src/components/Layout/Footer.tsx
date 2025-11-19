import React from 'react';
import { Link } from 'react-router-dom';
import { Mail, Phone, MapPin } from 'lucide-react';

const Footer = () => {
  return (
    <footer className="bg-gray-50 border-t">
      <div className="container mx-auto py-8">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-10">
          <div>
            <h3 className="text-lg font-bold mb-4">صحتي شفاء</h3>
            <p className="text-gray-600 text-sm mb-4">
              منصة تحليلية شاملة لتشخيص الحالات الطبية من خلال تحليل العينات الحيوية 
              باستخدام أحدث التقنيات والخوارزميات الطبية.
            </p>
            <div className="flex space-x-4 space-x-reverse">
              <a href="#" className="p-2 rounded-full bg-medical-blue text-white hover:bg-blue-600">
                <Mail className="h-4 w-4" />
              </a>
              <a href="#" className="p-2 rounded-full bg-medical-green text-white hover:bg-green-600">
                <Phone className="h-4 w-4" />
              </a>
              <a href="#" className="p-2 rounded-full bg-medical-teal text-white hover:bg-teal-600">
                <MapPin className="h-4 w-4" />
              </a>
            </div>
          </div>
          
          <div>
            <h3 className="text-lg font-bold mb-4">روابط سريعة</h3>
            <ul className="space-y-2">
              <li>
                <Link to="/" className="text-gray-600 hover:text-medical-blue transition-colors">
                  الصفحة الرئيسية
                </Link>
              </li>
              <li>
                <Link to="/submit-test" className="text-gray-600 hover:text-medical-blue transition-colors">
                  إرسال تحليل جديد
                </Link>
              </li>
              <li>
                <Link to="/results" className="text-gray-600 hover:text-medical-blue transition-colors">
                  عرض نتائج سابقة
                </Link>
              </li>
              <li>
                <a href="#" className="text-gray-600 hover:text-medical-blue transition-colors">
                  الإستشارات الطبية
                </a>
              </li>
            </ul>
          </div>
          
          <div>
            <h3 className="text-lg font-bold mb-4">تواصل معنا</h3>
            <div className="space-y-3">
              <div className="flex items-center">
                <Mail className="h-4 w-4 text-medical-blue ml-2" />
                <span className="text-gray-600">info@sehaty-shifa.iq</span>
              </div>
              <div className="flex items-center">
                <Phone className="h-4 w-4 text-medical-blue ml-2" />
                <span className="text-gray-600">+964 781 642 4887</span>
              </div>
              <div className="flex items-start">
                <MapPin className="h-4 w-4 text-medical-blue ml-2 mt-1" />
                <span className="text-gray-600">العراق، الديوانية</span>
              </div>
            </div>
          </div>
        </div>
        
        <div className="border-t mt-8 pt-6 text-center">
          <p className="text-sm text-gray-500">
            © {new Date().getFullYear()} صحتي شفاء - جميع الحقوق محفوظة
          </p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;