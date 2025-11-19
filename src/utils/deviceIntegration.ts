// Utility functions for medical device integration with AI Chat

export interface DeviceData {
  deviceId: string;
  deviceName: string;
  dataType: 'image' | 'video' | 'sensor_data' | 'lab_results' | 'respiratory_data' | 'other';
  data: any;
  timestamp: Date;
  metadata?: Record<string, any>;
}

/**
 * Process device data for AI analysis
 */
export const processDeviceData = (deviceData: DeviceData): string => {
  switch (deviceData.dataType) {
    case 'image':
      return `تم استلام صورة من جهاز ${deviceData.deviceName}. يمكنني تحليل الصورة للبحث عن أي مؤشرات طبية مهمة.`;
    
    case 'video':
      return `تم استلام فيديو من جهاز ${deviceData.deviceName}. يمكنني مراجعة الفيديو لتحليل الحركة أو الوظائف.`;
    
    case 'sensor_data':
      return `تم استلام بيانات الاستشعار من جهاز ${deviceData.deviceName}. البيانات تشمل: ${JSON.stringify(deviceData.data)}.`;
    
    case 'lab_results':
      return `تم استلام نتائج التحاليل من جهاز ${deviceData.deviceName}. يمكنني تفسير النتائج وتقديم توصيات طبية.`;
    
    case 'respiratory_data':
      return `تم استلام بيانات الجهاز التنفسي من ${deviceData.deviceName}. البيانات تشمل: ${JSON.stringify(deviceData.data)}. يمكنني تحليل وظائف الرئة والتنفس.`;
    
    default:
      return `تم استلام بيانات من جهاز ${deviceData.deviceName}.`;
  }
};

/**
 * Format device data for chat display
 */
export const formatDeviceDataForChat = (deviceData: DeviceData): string => {
  const baseInfo = `الجهاز: ${deviceData.deviceName}\nالوقت: ${deviceData.timestamp.toLocaleString('ar-IQ')}`;
  
  switch (deviceData.dataType) {
    case 'image':
      return `${baseInfo}\nنوع البيانات: صورة طبية\nالوصف: ${deviceData.metadata?.description || 'صورة من جهاز طبي'}`;
    
    case 'video':
      return `${baseInfo}\nنوع البيانات: فيديو طبي\nالمدة: ${deviceData.metadata?.duration || 'غير محددة'}`;
    
    case 'sensor_data':
      return `${baseInfo}\nنوع البيانات: بيانات استشعار\nالقيم: ${JSON.stringify(deviceData.data)}`;
    
    case 'lab_results':
      return `${baseInfo}\nنوع البيانات: نتائج مختبرية\nالنتائج: ${JSON.stringify(deviceData.data)}`;
    
    case 'respiratory_data':
      return `${baseInfo}\nنوع البيانات: بيانات الجهاز التنفسي\nالقيم: ${JSON.stringify(deviceData.data)}`;
    
    default:
      return `${baseInfo}\nنوع البيانات: بيانات مجهزة\nالمحتوى: ${JSON.stringify(deviceData.data)}`;
  }
};

/**
 * Generate AI prompt based on device data
 */
export const generateAIPromptFromDeviceData = (deviceData: DeviceData): string => {
  switch (deviceData.dataType) {
    case 'image':
      if (deviceData.deviceName.includes('مجهر') || deviceData.deviceName.includes('Microscope')) {
        return `أنا أحتاج إلى تحليل صورة ميكروسكوبية تم التقاطها من ${deviceData.deviceName}. ما رأيك في هذه الصورة؟ وهل تلاحظ أي خلايا غير طبيعية أو مؤشرات مرضية؟`;
      } else if (deviceData.deviceName.includes('أشعة') || deviceData.deviceName.includes('X-ray')) {
        return `أنا أحتاج إلى تحليل صورة الأشعة السينية من ${deviceData.deviceName}. ما رأيك في هذه الصورة؟ وهل تلاحظ أي كسور أو تشوهات أو مؤشرات مرضية؟`;
      } else if (deviceData.deviceName.includes('رنين') || deviceData.deviceName.includes('MRI')) {
        return `أنا أحتاج إلى تحليل صورة الرنين المغناطيسي من ${deviceData.deviceName}. ما رأيك في هذه الصورة؟ وهل تلاحظ أي تشوهات في الأنسجة أو الأورام؟`;
      } else if (deviceData.deviceName.includes('مقطعية') || deviceData.deviceName.includes('CT')) {
        return `أنا أحتاج إلى تحليل الصورة المقطعية المحوسبة من ${deviceData.deviceName}. ما رأيك في هذه الصورة؟ وهل تلاحظ أي تشوهات أو مؤشرات مرضية؟`;
      } else {
        return `أنا أحتاج إلى تحليل صورة طبية تم التقاطها من ${deviceData.deviceName}. ما رأيك في هذه الصورة؟ وهل تلاحظ أي مؤشرات طبية مهمة؟`;
      }
    
    case 'video':
      if (deviceData.deviceName.includes('التراساوند') || deviceData.deviceName.includes('Ultrasound')) {
        return `أنا أحتاج إلى مراجعة فيديو الموجات فوق الصوتية من ${deviceData.deviceName}. هل يمكنك تحليل حركة الأعضاء أو تدفق الدم أو أي تشوهات؟`;
      } else {
        return `أنا أحتاج إلى مراجعة فيديو طبي تم تسجيله من ${deviceData.deviceName}. هل يمكنك تحليل الحركة أو الوظائف المعروضة في هذا الفيديو؟`;
      }
    
    case 'sensor_data':
      if (deviceData.deviceName.includes('ضغط') || deviceData.deviceName.includes('Pressure')) {
        return `لدي بيانات قياس الضغط الحيوي من ${deviceData.deviceName} وتشمل القيم التالية: ${JSON.stringify(deviceData.data)}. ما تفسيرك لهذه البيانات؟ وهل هي طبيعية؟`;
      } else if (deviceData.deviceName.includes('سكر') || deviceData.deviceName.includes('Glucose')) {
        return `لدي بيانات مراقبة السكر من ${deviceData.deviceName} وتشمل القيم التالية: ${JSON.stringify(deviceData.data)}. ما تفسيرك لهذه البيانات؟ وهل هي طبيعية؟`;
      } else {
        return `لدي بيانات استشعار من ${deviceData.deviceName} وتشمل القيم التالية: ${JSON.stringify(deviceData.data)}. ما تفسيرك لهذه البيانات؟ وهل هي طبيعية؟`;
      }
    
    case 'lab_results':
      if (deviceData.deviceName.includes('دم') || deviceData.deviceName.includes('Blood')) {
        return `لدي نتائج تحليل الدم الشامل من ${deviceData.deviceName} وتشمل القيم التالية: ${JSON.stringify(deviceData.data)}. ما تحليلك لهذه النتائج؟ وهل تشير إلى أي حالات مرضية؟`;
      } else if (deviceData.deviceName.includes('بول') || deviceData.deviceName.includes('Urine')) {
        return `لدي نتائج تحليل البول من ${deviceData.deviceName} وتشمل القيم التالية: ${JSON.stringify(deviceData.data)}. ما تحليلك لهذه النتائج؟ وهل تشير إلى أي مشاكل في الكلى أو المسالك البولية؟`;
      } else if (deviceData.deviceName.includes('كيمياء') || deviceData.deviceName.includes('Chemistry')) {
        return `لدي نتائج تحليل الكيمياء الحيوية من ${deviceData.deviceName} وتشمل القيم التالية: ${JSON.stringify(deviceData.data)}. ما تحليلك لهذه النتائج؟ وهل تشير إلى أي اضطرابات في وظائف الأعضاء؟`;
      } else if (deviceData.deviceName.includes('خزعة') || deviceData.deviceName.includes('Biopsy')) {
        return `لدي نتائج تحليل الخزعة من ${deviceData.deviceName} وتشمل القيم التالية: ${JSON.stringify(deviceData.data)}. ما تحليلك لهذه النتائج؟ وهل تشير إلى وجود أورام أو تشوهات خبيثة؟`;
      } else {
        return `لدي نتائج تحاليل مختبرية من ${deviceData.deviceName} وتشمل القيم التالية: ${JSON.stringify(deviceData.data)}. ما تحليلك لهذه النتائج؟ وهل هي طبيعية؟`;
      }
    
    case 'respiratory_data':
      if (deviceData.deviceName.includes('وظائف الرئة') || deviceData.deviceName.includes('Pulmonary Function')) {
        return `لدي نتائج قياس وظائف الرئة من ${deviceData.deviceName} وتشمل القيم التالية: ${JSON.stringify(deviceData.data)}. ما تحليلك لهذه النتائج؟ وهل تشير إلى أي اضطرابات في وظائف الرئة؟`;
      } else if (deviceData.deviceName.includes('الأوكسجين') || deviceData.deviceName.includes('Oxygen')) {
        return `لدي بيانات مراقبة الأوكسجين من ${deviceData.deviceName} وتشمل القيم التالية: ${JSON.stringify(deviceData.data)}. ما تفسيرك لهذه البيانات؟ وهل مستويات الأوكسجين طبيعية؟`;
      } else if (deviceData.deviceName.includes('الغازات') || deviceData.deviceName.includes('Gas Analyzer')) {
        return `لدي نتائج تحليل الغازات في الدم من ${deviceData.deviceName} وتشمل القيم التالية: ${JSON.stringify(deviceData.data)}. ما تحليلك لهذه النتائج؟ وهل تشير إلى أي اضطرابات في التبادل الغازي؟`;
      } else if (deviceData.deviceName.includes('التنفس') || deviceData.deviceName.includes('Ventilator')) {
        return `لدي بيانات من جهاز التنفس الصناعي ${deviceData.deviceName} وتشمل القيم التالية: ${JSON.stringify(deviceData.data)}. ما تحليلك لهذه البيانات؟ وهل إعدادات التنفس مناسبة؟`;
      } else {
        return `لدي بيانات من جهاز الجهاز التنفسي ${deviceData.deviceName} وتشمل القيم التالية: ${JSON.stringify(deviceData.data)}. ما تحليلك لهذه البيانات؟`;
      }
    
    default:
      return `لدي بيانات من ${deviceData.deviceName} وتحتوي على المعلومات التالية: ${JSON.stringify(deviceData.data)}. ما رأيك في هذه البيانات؟`;
  }
};

/**
 * Simulate device data connection
 */
export const simulateDeviceData = (deviceId: string, deviceName: string): DeviceData => {
  // Randomly select data type
  const dataTypes: DeviceData['dataType'][] = ['image', 'video', 'sensor_data', 'lab_results', 'respiratory_data', 'other'];
  const randomType = dataTypes[Math.floor(Math.random() * dataTypes.length)];
  
  // Generate appropriate data based on type
  let data: any;
  let metadata: Record<string, any> | undefined;
  
  switch (randomType) {
    case 'image':
      data = `data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg==`;
      metadata = { description: 'صورة طبية ملتقطة من الجهاز', width: 1920, height: 1080 };
      break;
      
    case 'video':
      data = 'video_stream_data_placeholder';
      metadata = { duration: '00:05:30', resolution: '1080p' };
      break;
      
    case 'sensor_data':
      data = {
        heartRate: Math.floor(Math.random() * 40) + 60,
        bloodPressure: `${Math.floor(Math.random() * 40) + 110}/${Math.floor(Math.random() * 20) + 70}`,
        temperature: (Math.random() * 2 + 36).toFixed(1),
        oxygenSaturation: Math.floor(Math.random() * 5) + 95
      };
      break;
      
    case 'lab_results':
      // Generate more detailed lab results based on device type
      if (deviceName.includes('دم') || deviceName.includes('Blood')) {
        data = {
          hemoglobin: (Math.random() * 2 + 12).toFixed(1),
          whiteBloodCells: Math.floor(Math.random() * 3000) + 4000,
          redBloodCells: Math.floor(Math.random() * 1000000) + 4000000,
          platelets: Math.floor(Math.random() * 100000) + 150000,
          glucose: Math.floor(Math.random() * 30) + 70,
          cholesterol: Math.floor(Math.random() * 50) + 150
        };
      } else if (deviceName.includes('بول') || deviceName.includes('Urine')) {
        data = {
          color: ['صافِ', 'أصفر فاتح', 'أصفر داكن'][Math.floor(Math.random() * 3)],
          clarity: ['صافية', 'iotic عكرة'][Math.floor(Math.random() * 2)],
          ph: (Math.random() * 2 + 5).toFixed(1),
          protein: ['سلبي', 'إيجابي خفيف'][Math.floor(Math.random() * 2)],
          glucose: ['سلبي', 'إيجابي'][Math.floor(Math.random() * 2)],
          ketones: ['سلبي', 'إيجابي'][Math.floor(Math.random() * 2)]
        };
      } else if (deviceName.includes('كيمياء') || deviceName.includes('Chemistry')) {
        data = {
          creatinine: (Math.random() * 0.5 + 0.7).toFixed(2),
          urea: Math.floor(Math.random() * 10) + 15,
          sodium: Math.floor(Math.random() * 20) + 135,
          potassium: (Math.random() * 1 + 3.5).toFixed(1),
          calcium: (Math.random() * 0.5 + 8.5).toFixed(1),
          liverEnzymes: {
            alt: Math.floor(Math.random() * 20) + 20,
            ast: Math.floor(Math.random() * 20) + 25,
            alp: Math.floor(Math.random() * 30) + 70
          }
        };
      } else {
        data = {
          glucose: Math.floor(Math.random() * 30) + 70,
          cholesterol: Math.floor(Math.random() * 50) + 150,
          hemoglobin: (Math.random() * 2 + 12).toFixed(1),
          whiteBloodCells: Math.floor(Math.random() * 3000) + 4000
        };
      }
      break;
      
    case 'respiratory_data':
      // Generate respiratory data based on device type
      if (deviceName.includes('وظائف الرئة') || deviceName.includes('Pulmonary Function')) {
        data = {
          fev1: (Math.random() * 1.5 + 2.0).toFixed(2),
          fvc: (Math.random() * 1.8 + 3.0).toFixed(2),
          fev1_fvc: (Math.random() * 0.2 + 0.7).toFixed(2),
          dlco: (Math.random() * 3.0 + 15.0).toFixed(2),
          tlc: (Math.random() * 2.0 + 4.0).toFixed(2),
          fef25_75: (Math.random() * 1.0 + 2.0).toFixed(2)
        };
      } else if (deviceName.includes('الأوكسجين') || deviceName.includes('Oxygen')) {
        data = {
          spo2: Math.floor(Math.random() * 5) + 95,
          heartRate: Math.floor(Math.random() * 40) + 60,
          perfusionIndex: (Math.random() * 0.5 + 0.1).toFixed(2),
          pleth: 'waveform_data_placeholder'
        };
      } else if (deviceName.includes('الغازات') || deviceName.includes('Gas Analyzer')) {
        data = {
          ph: (Math.random() * 0.2 + 7.35).toFixed(2),
          paco2: Math.floor(Math.random() * 10) + 35,
          pao2: Math.floor(Math.random() * 20) + 80,
          hco3: (Math.random() * 5 + 20).toFixed(1),
          be: (Math.random() * 4 - 2).toFixed(1),
          lactate: (Math.random() * 1.5 + 0.5).toFixed(1)
        };
      } else if (deviceName.includes('التنفس') || deviceName.includes('Ventilator')) {
        data = {
          peakPressure: Math.floor(Math.random() * 10) + 20,
          peep: Math.floor(Math.random() * 5) + 5,
          tidalVolume: Math.floor(Math.random() * 100) + 400,
          respiratoryRate: Math.floor(Math.random() * 10) + 15,
          oxygenConcentration: Math.floor(Math.random() * 20) + 40,
          minuteVentilation: (Math.random() * 2 + 6).toFixed(1)
        };
      } else {
        data = {
          measurementType: 'respiratory_measurement',
          value: Math.random() * 100
        };
      }
      break;
      
    default:
      data = { message: 'بيانات عامة من الجهاز الطبي' };
  }
  
  return {
    deviceId,
    deviceName,
    dataType: randomType,
    data,
    timestamp: new Date(),
    metadata
  };
};