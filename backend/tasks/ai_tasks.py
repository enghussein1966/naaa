"""
AI analysis tasks for background processing
"""
import numpy as np
from PIL import Image
import base64
import io
from typing import Dict, List, Any
from sklearn.ensemble import IsolationForest
from tensorflow.keras.models import Sequential


def predict_disease_probability(
    models: Dict[str, Any],
    scaler: Any,
    lab_data: Dict[str, float],
    algorithm: str = 'ensemble'
) -> Dict[str, Any]:
    """Background task for disease probability prediction"""
    try:
        if isinstance(lab_data, dict):
            # تحويل البيانات إلى array
            features = np.array(list(lab_data.values())).reshape(1, -1)
        else:
            features = np.array(lab_data).reshape(1, -1)
        
        features_scaled = scaler.transform(features)
        
        if algorithm == 'ensemble':
            # استخدام جميع النماذج للتصويت
            predictions = {}
            model_names = [
                'logistic', 'random_forest', 'svm', 
                'knn', 'naive_bayes', 'decision_tree'
            ]
            for name in model_names:
                model = models.get(name)
                if model is not None and hasattr(model, 'predict_proba'):
                    pred = model.predict_proba(features_scaled)[0][1]
                elif model is not None:
                    pred = model.predict(features_scaled)[0]
                else:
                    pred = 0.0
                predictions[name] = float(pred)
            
            # حساب المتوسط المرجح
            ensemble_pred = np.mean(list(predictions.values()))
            ensemble_prob = float(ensemble_pred)
            
            # Fix line length
            conf = calculate_confidence(predictions)
            recommendation = get_medical_recommendation(ensemble_prob)
            
            return {
                'ensemble_probability': ensemble_prob,
                'individual_predictions': predictions,
                'confidence': conf,
                'recommendation': recommendation
            }
        else:
            # استخدام خوارزمية محددة
            model = models.get(algorithm)
            if model is not None and hasattr(model, 'predict_proba'):
                pred = model.predict_proba(features_scaled)[0][1]
                prob = float(pred)
                conf = float(abs(pred - 0.5) * 2)
                recommendation = get_medical_recommendation(prob)
                
                return {
                    'probability': prob,
                    'algorithm': algorithm,
                    'confidence': conf,
                    'recommendation': recommendation
                }
            else:
                return {'error': 'Model not found or not properly loaded'}
    except Exception as e:
        return {'error': f'خطأ في التنبؤ: {str(e)}'}


def analyze_medical_image(
    models: Dict[str, Sequential],
    image_data: str
) -> Dict[str, Any]:
    """Background task for medical image analysis"""
    try:
        # تحويل base64 إلى صورة
        image_bytes = base64.b64decode(image_data.split(',')[1])
        image = Image.open(io.BytesIO(image_bytes))
        image = image.resize((224, 224))
        image_array = np.array(image) / 255.0
        
        if len(image_array.shape) == 2:  # صورة رمادية
            image_array = np.stack([image_array] * 3, axis=-1)
        
        image_array = np.expand_dims(image_array, axis=0)
        
        # التنبؤ باستخدام CNN
        cnn_model = models.get('cnn')
        if cnn_model is None:
            return {'error': 'CNN model not loaded'}
            
        prediction = cnn_model.predict(image_array)[0][0]
        
        return {
            'abnormality_probability': float(prediction),
            'classification': 'غير طبيعي' if prediction > 0.5 else 'طبيعي',
            'confidence': float(abs(prediction - 0.5) * 2),
            'details': get_image_analysis_details(float(prediction))
        }
    except Exception as e:
        return {'error': f'خطأ في تحليل الصورة: {str(e)}'}


def analyze_time_series(
    models: Dict[str, Sequential],
    time_data: List[float]
) -> Dict[str, Any]:
    """Background task for time series analysis"""
    try:
        # تحضير البيانات الزمنية
        data = np.array(time_data).reshape(-1, 1)
        if len(data) < 30:
            # إضافة padding إذا كانت البيانات قليلة
            padding = np.zeros((30 - len(data), 1))
            data = np.vstack([padding, data])
        else:
            data = data[-30:]  # أخذ آخر 30 قراءة
        
        data_scaled = (data - np.mean(data)) / (np.std(data) + 1e-8)
        data_input = np.expand_dims(data_scaled, axis=0)
        
        # التنبؤ باستخدام LSTM
        lstm_model = models.get('lstm')
        if lstm_model is None:
            return {'error': 'LSTM model not loaded'}
            
        prediction = lstm_model.predict(data_input)[0][0]
        
        result = {
            'future_trend': float(prediction),
            'trend_direction': 'تصاعدي' if prediction > 0.5 else 'تنازلي',
            'stability_score': calculate_stability(time_data),
        }
        
        # Fix line length issue
        pred_float = float(prediction)
        time_rec = get_time_series_recommendations(pred_float, time_data)
        result['recommendations'] = time_rec
        
        return result
    except Exception as e:
        return {'error': f'خطأ في تحليل البيانات الزمنية: {str(e)}'}


def detect_anomalies(
    lab_values: List[float]
) -> Dict[str, Any]:
    """Background task for anomaly detection"""
    try:
        data = np.array(lab_values).reshape(-1, 1)
        
        # نموذج كشف الشذوذ
        contamination_val: float = 0.1
        anomaly_detector = IsolationForest(
            contamination=contamination_val, 
            random_state=42
        )
        anomaly_scores = anomaly_detector.fit_predict(data)
        anomaly_probs = anomaly_detector.score_samples(data)
        
        # Convert numpy arrays to Python lists
        anomaly_indices = np.where(anomaly_scores == -1)[0].tolist()
        scores_list = anomaly_probs.tolist()
        
        return {
            'anomaly_detected': bool(np.any(anomaly_scores == -1)),
            'anomaly_indices': [int(idx) for idx in anomaly_indices],
            'anomaly_scores': [float(score) for score in scores_list],
            'severity': calculate_anomaly_severity(anomaly_probs),
            'recommendations': get_anomaly_recommendations(anomaly_scores)
        }
    except Exception as e:
        return {'error': f'خطأ في كشف الشذوذ: {str(e)}'}


# Helper functions (copied from main.py)
def calculate_confidence(predictions: Dict[str, float]) -> float:
    """حساب مستوى الثقة"""
    values = list(predictions.values())
    std_dev = float(np.std(values))
    return float(max(0, 1 - std_dev * 2))  # كلما قل التباين، زادت الثقة


def get_medical_recommendation(probability: float) -> Dict[str, str]:
    """توصيات طبية بناء على الاحتمالية"""
    if probability > 0.8:
        return {
            'urgency': 'عاجل جداً',
            'action': 'يُنصح بمراجعة الطبيب فوراً',
            'follow_up': 'خلال 24 ساعة'
        }
    elif probability > 0.6:
        return {
            'urgency': 'متوسط',
            'action': 'يُنصح بمراجعة الطبيب قريباً',
            'follow_up': 'خلال أسبوع'
        }
    else:
        return {
            'urgency': 'منخفض',
            'action': 'متابعة دورية',
            'follow_up': 'خلال شهر'
        }


def get_image_analysis_details(probability: float) -> str:
    """تفاصيل تحليل الصورة"""
    if probability > 0.7:
        return "تم اكتشاف تغيرات غير طبيعية واضحة في الصورة"
    elif probability > 0.4:
        return "تغيرات طفيفة قد تحتاج لمراجعة طبية"
    else:
        return "لا توجد تغيرات واضحة في الصورة"


def calculate_stability(time_data: List[float]) -> float:
    """حساب استقرار البيانات الزمنية"""
    if len(time_data) < 2:
        return 1.0
    
    changes = np.diff(time_data)
    stability = 1.0 / (1.0 + np.std(changes))
    return float(stability)


def get_time_series_recommendations(
    prediction: float, 
    time_data: List[float]
) -> str:
    """توصيات للبيانات الزمنية"""
    trend = np.polyfit(range(len(time_data)), time_data, 1)[0]
    
    if trend > 0.1:
        return "النتائج تظهر اتجاهاً تصاعدياً، يُنصح بالمتابعة الدقيقة"
    elif trend < -0.1:
        return "النتائج تظهر اتجاهاً تنازلياً، قد يدل على تحسن"
    else:
        return "النتائج مستقرة، استمر في الخطة العلاجية الحالية"


def calculate_anomaly_severity(scores: np.ndarray) -> str:
    """حساب شدة الشذوذ"""
    min_score = np.min(scores)
    if min_score < -0.5:
        return "شذوذ شديد"
    elif min_score < -0.3:
        return "شذوذ متوسط"
    else:
        return "شذوذ طفيف"


def get_anomaly_recommendations(anomaly_scores: np.ndarray) -> str:
    """توصيات لحالات الشذوذ"""
    if np.any(anomaly_scores == -1):
        return "تم اكتشاف قيم شاذة، يُنصح بإعادة الفحص والمراجعة الطبية"
    else:
        return "جميع القيم ضمن النطاق المتوقع"