import numpy as np
import pandas as pd
from typing import Dict, List, Any
from PIL import Image
import io
import base64
import random
from datetime import datetime

# --- 1. Mock Lab Data Analysis ---
def mock_lab_data_analysis(lab_values: Dict[str, float], algorithm: str = "ensemble") -> Dict[str, Any]:
    """
    يحاكي تحليل البيانات المخبرية الأساسية باستخدام خوارزميات وهمية.
    النتائج تعتمد على قيم المدخلات بشكل عشوائي ومحاكاة.
    """
    # تحويل القيم إلى مصفوفة وهمية
    values = np.array(list(lab_values.values()))
    
    # توليد نتائج عشوائية بناءً على مجموع القيم
    base_score = np.mean(values) / 100.0 if values.size > 0 else 0.5
    
    # محاكاة تنبؤات الخوارزميات الفردية
    individual_predictions = {
        'logistic': min(1.0, max(0.0, base_score + random.uniform(-0.1, 0.1))),
        'random_forest': min(1.0, max(0.0, base_score + random.uniform(-0.05, 0.05))),
        'svm': min(1.0, max(0.0, base_score + random.uniform(-0.08, 0.08))),
        'knn': min(1.0, max(0.0, base_score + random.uniform(-0.12, 0.12))),
        'naive_bayes': min(1.0, max(0.0, base_score + random.uniform(-0.15, 0.15))),
        'decision_tree': min(1.0, max(0.0, base_score + random.uniform(-0.03, 0.03)))
    }
    
    # حساب متوسط التنبؤات للمجموعة (Ensemble)
    ensemble_probability = np.mean(list(individual_predictions.values()))
    
    # تحديد مستوى الثقة والتوصية
    confidence = 0.7 + random.uniform(0.0, 0.3)
    
    if ensemble_probability > 0.8:
        urgency = 'عاجل'
        action = 'يجب مراجعة الطبيب فوراً'
        follow_up = 'خلال 24 ساعة'
    elif ensemble_probability > 0.6:
        urgency = 'مرتفع'
        action = 'يُنصح بمراجعة الطبيب قريباً'
        follow_up = 'خلال أسبوع'
    else:
        urgency = 'منخفض'
        action = 'النتائج ضمن النطاق المقبول، يُنصح بالمتابعة الروتينية'
        follow_up = 'خلال 6 أشهر'

    return {
        'ensemble_probability': round(ensemble_probability, 4),
        'individual_predictions': {k: round(v, 4) for k, v in individual_predictions.items()},
        'confidence': round(confidence, 4),
        'recommendation': {
            'urgency': urgency,
            'action': action,
            'follow_up': follow_up
        },
        'input_summary': {k: round(v, 2) for k, v in lab_values.items()}
    }

# --- 2. Mock Image Analysis ---
def mock_image_analysis(image_base64: str) -> Dict[str, Any]:
    """
    يحاكي تحليل الصور الطبية (مثل الأشعة السينية) من خلال فك تشفير Base64.
    """
    try:
        # فك تشفير الصورة
        image_data = base64.b64decode(image_base64)
        image = Image.open(io.BytesIO(image_data))
        
        # محاكاة تحليل الصورة
        width, height = image.size
        
        # توليد احتمال شذوذ بناءً على حجم الصورة (مجرد محاكاة)
        # كلما كانت الصورة أكبر، زاد "تعقيد" التحليل، مما قد يزيد من احتمال الشذوذ الوهمي
        complexity_score = (width * height) / 1000000.0
        abnormality_probability = min(0.95, random.uniform(0.1, 0.4) + complexity_score * 0.05)
        
        if abnormality_probability > 0.6:
            classification = 'غير طبيعي - يتطلب فحصاً عاجلاً'
            details = f"تم اكتشاف نمط غير طبيعي (احتمال {round(abnormality_probability*100)}%)، قد يشير إلى ورم أو التهاب."
        elif abnormality_probability > 0.4:
            classification = 'غير طبيعي - يتطلب متابعة'
            details = f"تم اكتشاف تغيرات طفيفة (احتمال {round(abnormality_probability*100)}%)، يُنصح بإعادة الفحص."
        else:
            classification = 'طبيعي'
            details = f"لا توجد تغيرات واضحة في الصورة. حجم الصورة: {width}x{height} بكسل."
            
        return {
            'abnormality_probability': round(abnormality_probability, 4),
            'classification': classification,
            'confidence': round(0.8 + random.uniform(-0.1, 0.1), 4),
            'details': details,
            'image_size': f"{width}x{height}",
            'image_format': image.format
        }
    except Exception as e:
        return {
            'abnormality_probability': 0.0,
            'classification': 'خطأ في التحليل',
            'confidence': 0.0,
            'details': f"فشل في معالجة الصورة: {str(e)}"
        }

# --- 3. Mock Time Series Analysis ---
def mock_timeseries_analysis(time_values: List[float]) -> Dict[str, Any]:
    """
    يحاكي تحليل البيانات الزمنية (مثل قراءات جهاز مراقبة).
    """
    if not time_values:
        return {
            'future_trend': 0.5,
            'trend_direction': 'غير محدد',
            'stability_score': 0.0,
            'recommendations': 'لا توجد بيانات كافية للتحليل الزمني.'
        }
        
    series = np.array(time_values)
    
    # محاكاة الاتجاه (Trend)
    # حساب الانحدار الخطي (Linear Regression) لتقدير الاتجاه
    x = np.arange(len(series))
    slope, intercept = np.polyfit(x, series, 1)
    
    # محاكاة التنبؤ المستقبلي (Future Trend)
    # التنبؤ بالقيمة التالية
    future_value = slope * len(series) + intercept
    
    # تحويل الميل إلى اتجاه
    if slope > 0.5:
        trend_direction = 'تصاعدي قوي'
    elif slope > 0.1:
        trend_direction = 'تصاعدي'
    elif slope < -0.5:
        trend_direction = 'تنازلي قوي'
    elif slope < -0.1:
        trend_direction = 'تنازلي'
    else:
        trend_direction = 'مستقر'
        
    # محاكاة درجة الاستقرار (Stability Score)
    # استخدام الانحراف المعياري (Standard Deviation) كمعيار للاستقرار
    stability_score = max(0.0, 1.0 - np.std(series) / np.mean(series) if np.mean(series) != 0 else 0.0)
    
    # التوصيات
    if 'قوي' in trend_direction:
        recommendations = f"النتائج تظهر اتجاهاً {trend_direction} (ميل: {round(slope, 2)})، يُنصح بالمتابعة الدقيقة."
    elif stability_score < 0.5:
        recommendations = f"البيانات غير مستقرة (درجة الاستقرار: {round(stability_score, 2)})، يُنصح بضبط جهاز المراقبة."
    else:
        recommendations = f"البيانات مستقرة نسبياً (درجة الاستقرار: {round(stability_score, 2)})، الاتجاه {trend_direction}."
        
    return {
        'future_trend_prediction': round(future_value, 4),
        'trend_direction': trend_direction,
        'stability_score': round(stability_score, 4),
        'recommendations': recommendations,
        'slope': round(slope, 4),
        'mean_value': round(np.mean(series), 4)
    }

# --- 4. Mock Anomaly Detection ---
def mock_anomaly_detection(values: List[float]) -> Dict[str, Any]:
    """
    يحاكي كشف الشذوذ (Outlier Detection) في مجموعة من القيم.
    """
    if len(values) < 5:
        return {
            'anomaly_detected': False,
            'anomaly_indices': [],
            'anomaly_scores': [],
            'severity': "بيانات غير كافية",
            'recommendations': "يتطلب كشف الشذوذ المزيد من نقاط البيانات."
        }
        
    series = np.array(values)
    
    # استخدام طريقة الانحراف المعياري (Z-Score) البسيطة للكشف الوهمي
    mean = np.mean(series)
    std_dev = np.std(series)
    
    # تحديد عتبة الشذوذ (مثلاً، 2.5 انحراف معياري)
    threshold = 2.5
    
    anomaly_indices = []
    anomaly_scores = []
    
    for i, val in enumerate(series):
        z_score = abs(val - mean) / std_dev if std_dev != 0 else 0
        if z_score > threshold:
            anomaly_indices.append(i)
            anomaly_scores.append(round(z_score, 4))
            
    anomaly_detected = len(anomaly_indices) > 0
    
    # تحديد مستوى الخطورة والتوصيات
    if len(anomaly_indices) > 2:
        severity = "شذوذ حاد"
        recommendations = f"تم اكتشاف {len(anomaly_indices)} نقطة شاذة. يجب التحقق من مصدر البيانات أو الحالة الطبية فوراً."
    elif len(anomaly_indices) == 1:
        severity = "شذوذ متوسط"
        recommendations = f"تم اكتشاف نقطة شاذة واحدة في الفهرس {anomaly_indices[0]}. يُنصح بمراجعة القيمة."
    else:
        severity = "لا يوجد شذوذ"
        recommendations = "جميع القيم ضمن النطاق المتوقع."
        
    return {
        'anomaly_detected': anomaly_detected,
        'anomaly_indices': anomaly_indices,
        'anomaly_scores': anomaly_scores,
        'severity': severity,
        'recommendations': recommendations,
        'mean': round(mean, 4),
        'std_dev': round(std_dev, 4)
    }
