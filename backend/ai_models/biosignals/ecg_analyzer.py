"""
ECG (Electrocardiogram) Analysis Module
Detects arrhythmias and heart conditions using 1D-CNN and LSTM
"""

import numpy as np
import tensorflow as tf
from tensorflow.keras.layers import (
    Conv1D, MaxPooling1D, LSTM, Dense, Dropout,
    BatchNormalization, Input, Bidirectional, Flatten
)
from tensorflow.keras.models import Model
from scipy import signal
from scipy.signal import butter, filtfilt
import pywt


class ECGAnalyzer:
    """
    ECG signal analyzer using 1D-CNN + LSTM architecture
    Detects various types of arrhythmias
    """
    
    def __init__(self, sampling_rate=360, model_path=None):
        """
        Initialize ECG analyzer
        
        Args:
            sampling_rate: ECG sampling rate in Hz
            model_path: Path to pre-trained model weights
        """
        self.sampling_rate = sampling_rate
        self.sequence_length = 1800  # 5 seconds at 360 Hz
        
        self.arrhythmia_classes = [
            'Normal',
            'Atrial_Fibrillation',
            'Atrial_Flutter',
            'Ventricular_Tachycardia',
            'Ventricular_Fibrillation',
            'Premature_Ventricular_Contraction',
            'Premature_Atrial_Contraction',
            'Sinus_Bradycardia',
            'Sinus_Tachycardia',
            'AV_Block'
        ]
        
        self.model = self._build_model()
        
        if model_path:
            self.model.load_weights(model_path)
    
    def _build_model(self):
        """Build 1D-CNN + LSTM model for ECG classification"""
        inputs = Input(shape=(self.sequence_length, 1))
        
        # 1D-CNN layers for feature extraction
        x = Conv1D(64, kernel_size=7, activation='relu', padding='same')(inputs)
        x = BatchNormalization()(x)
        x = MaxPooling1D(pool_size=2)(x)
        x = Dropout(0.3)(x)
        
        x = Conv1D(128, kernel_size=5, activation='relu', padding='same')(x)
        x = BatchNormalization()(x)
        x = MaxPooling1D(pool_size=2)(x)
        x = Dropout(0.3)(x)
        
        x = Conv1D(256, kernel_size=3, activation='relu', padding='same')(x)
        x = BatchNormalization()(x)
        x = MaxPooling1D(pool_size=2)(x)
        x = Dropout(0.4)(x)
        
        # Bidirectional LSTM for temporal patterns
        x = Bidirectional(LSTM(128, return_sequences=True))(x)
        x = Dropout(0.4)(x)
        x = Bidirectional(LSTM(64))(x)
        x = Dropout(0.4)(x)
        
        # Dense layers
        x = Dense(128, activation='relu')(x)
        x = Dropout(0.3)(x)
        x = Dense(64, activation='relu')(x)
        
        # Output layer
        outputs = Dense(len(self.arrhythmia_classes), activation='softmax')(x)
        
        model = Model(inputs=inputs, outputs=outputs)
        
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy', 'AUC']
        )
        
        return model
    
    def preprocess_ecg(self, ecg_signal):
        """
        Preprocess ECG signal
        
        Args:
            ecg_signal: Raw ECG signal array
            
        Returns:
            Preprocessed ECG signal
        """
        # Remove baseline wander (high-pass filter at 0.5 Hz)
        ecg_signal = self._highpass_filter(ecg_signal, cutoff=0.5)
        
        # Remove high-frequency noise (low-pass filter at 40 Hz)
        ecg_signal = self._lowpass_filter(ecg_signal, cutoff=40)
        
        # Normalize signal
        ecg_signal = self._normalize_signal(ecg_signal)
        
        # Segment into fixed length
        ecg_signal = self._segment_signal(ecg_signal)
        
        return ecg_signal
    
    def _highpass_filter(self, signal_data, cutoff=0.5, order=5):
        """Apply high-pass Butterworth filter"""
        nyquist = 0.5 * self.sampling_rate
        normal_cutoff = cutoff / nyquist
        b, a = butter(order, normal_cutoff, btype='high', analog=False)
        filtered_signal = filtfilt(b, a, signal_data)
        return filtered_signal
    
    def _lowpass_filter(self, signal_data, cutoff=40, order=5):
        """Apply low-pass Butterworth filter"""
        nyquist = 0.5 * self.sampling_rate
        normal_cutoff = cutoff / nyquist
        b, a = butter(order, normal_cutoff, btype='low', analog=False)
        filtered_signal = filtfilt(b, a, signal_data)
        return filtered_signal
    
    def _normalize_signal(self, signal_data):
        """Normalize signal to zero mean and unit variance"""
        mean = np.mean(signal_data)
        std = np.std(signal_data)
        normalized = (signal_data - mean) / (std + 1e-8)
        return normalized
    
    def _segment_signal(self, signal_data):
        """Segment signal into fixed length"""
        if len(signal_data) < self.sequence_length:
            # Pad with zeros
            padded = np.zeros(self.sequence_length)
            padded[:len(signal_data)] = signal_data
            return padded
        elif len(signal_data) > self.sequence_length:
            # Take middle segment
            start = (len(signal_data) - self.sequence_length) // 2
            return signal_data[start:start + self.sequence_length]
        else:
            return signal_data
    
    def extract_features(self, ecg_signal):
        """
        Extract time-domain and frequency-domain features
        
        Args:
            ecg_signal: Preprocessed ECG signal
            
        Returns:
            Dictionary of features
        """
        features = {}
        
        # Time-domain features
        features['mean'] = float(np.mean(ecg_signal))
        features['std'] = float(np.std(ecg_signal))
        features['max'] = float(np.max(ecg_signal))
        features['min'] = float(np.min(ecg_signal))
        features['range'] = float(np.ptp(ecg_signal))
        
        # Detect R-peaks
        r_peaks = self._detect_r_peaks(ecg_signal)
        
        if len(r_peaks) > 1:
            # Heart rate variability features
            rr_intervals = np.diff(r_peaks) / self.sampling_rate * 1000  # in ms
            
            features['mean_rr'] = float(np.mean(rr_intervals))
            features['std_rr'] = float(np.std(rr_intervals))
            features['rmssd'] = float(np.sqrt(np.mean(np.square(np.diff(rr_intervals)))))
            features['heart_rate'] = float(60000 / np.mean(rr_intervals))
            
            # pNN50 (percentage of successive RR intervals that differ by more than 50 ms)
            nn50 = np.sum(np.abs(np.diff(rr_intervals)) > 50)
            features['pnn50'] = float(nn50 / len(rr_intervals) * 100)
        else:
            features['mean_rr'] = 0
            features['std_rr'] = 0
            features['rmssd'] = 0
            features['heart_rate'] = 0
            features['pnn50'] = 0
        
        # Frequency-domain features (using Welch's method)
        freqs, psd = signal.welch(ecg_signal, fs=self.sampling_rate, nperseg=256)
        
        # Power in different frequency bands
        vlf_power = np.trapz(psd[(freqs >= 0.003) & (freqs < 0.04)])
        lf_power = np.trapz(psd[(freqs >= 0.04) & (freqs < 0.15)])
        hf_power = np.trapz(psd[(freqs >= 0.15) & (freqs < 0.4)])
        
        features['vlf_power'] = float(vlf_power)
        features['lf_power'] = float(lf_power)
        features['hf_power'] = float(hf_power)
        features['lf_hf_ratio'] = float(lf_power / (hf_power + 1e-8))
        
        return features
    
    def _detect_r_peaks(self, ecg_signal):
        """Detect R-peaks in ECG signal"""
        # Use scipy find_peaks
        peaks, _ = signal.find_peaks(
            ecg_signal,
            distance=self.sampling_rate * 0.6,  # Minimum 0.6 seconds between peaks
            height=0.5  # Minimum height
        )
        return peaks
    
    def analyze(self, ecg_signal):
        """
        Comprehensive ECG analysis
        
        Args:
            ecg_signal: Raw ECG signal array
            
        Returns:
            Analysis results with diagnosis and features
        """
        # Preprocess
        processed_signal = self.preprocess_ecg(ecg_signal)
        
        # Extract features
        features = self.extract_features(processed_signal)
        
        # Prepare for model prediction
        signal_input = processed_signal.reshape(1, self.sequence_length, 1)
        
        # Predict arrhythmia
        predictions = self.model.predict(signal_input, verbose=0)[0]
        
        # Get top 3 predictions
        top_indices = np.argsort(predictions)[-3:][::-1]
        
        # Determine severity
        primary_class = self.arrhythmia_classes[top_indices[0]]
        confidence = float(predictions[top_indices[0]])
        
        severity = self._assess_severity(primary_class, features)
        recommendations = self._generate_recommendations(primary_class, features)
        
        results = {
            'primary_diagnosis': primary_class,
            'confidence': confidence,
            'alternative_diagnoses': [
                {
                    'diagnosis': self.arrhythmia_classes[idx],
                    'confidence': float(predictions[idx])
                }
                for idx in top_indices[1:]
            ],
            'features': features,
            'severity': severity,
            'recommendations': recommendations,
            'urgent_attention_required': severity == 'Critical'
        }
        
        return results
    
    def _assess_severity(self, diagnosis, features):
        """Assess severity of the condition"""
        critical_conditions = [
            'Ventricular_Fibrillation',
            'Ventricular_Tachycardia'
        ]
        
        high_risk_conditions = [
            'Atrial_Fibrillation',
            'AV_Block'
        ]
        
        if diagnosis in critical_conditions:
            return 'Critical'
        elif diagnosis in high_risk_conditions:
            return 'High'
        elif diagnosis == 'Normal':
            # Check for abnormal heart rate
            hr = features.get('heart_rate', 70)
            if hr < 50 or hr > 120:
                return 'Moderate'
            return 'Normal'
        else:
            return 'Moderate'
    
    def _generate_recommendations(self, diagnosis, features):
        """Generate medical recommendations"""
        recommendations_map = {
            'Normal': [
                'ECG appears normal',
                'Continue regular health monitoring',
                'Maintain heart-healthy lifestyle'
            ],
            'Atrial_Fibrillation': [
                'Immediate cardiologist consultation required',
                'Risk of stroke - anticoagulation may be needed',
                'Monitor for symptoms: palpitations, shortness of breath',
                'Avoid excessive caffeine and alcohol'
            ],
            'Ventricular_Tachycardia': [
                'EMERGENCY: Immediate medical attention required',
                'Call emergency services',
                'High risk of cardiac arrest',
                'Do not delay treatment'
            ],
            'Ventricular_Fibrillation': [
                'CRITICAL EMERGENCY: Life-threatening condition',
                'Immediate defibrillation required',
                'Call emergency services immediately',
                'CPR may be necessary'
            ],
            'Sinus_Bradycardia': [
                'Heart rate is slower than normal',
                'May be normal for athletes',
                'Consult cardiologist if symptomatic',
                'Monitor for dizziness or fatigue'
            ],
            'Sinus_Tachycardia': [
                'Heart rate is faster than normal',
                'Identify underlying cause (stress, fever, dehydration)',
                'Reduce caffeine intake',
                'Consult doctor if persistent'
            ]
        }
        
        return recommendations_map.get(
            diagnosis,
            ['Consult with cardiologist for detailed evaluation']
        )
    
    def train(self, train_data, val_data, epochs=50, callbacks=None):
        """Train the ECG model"""
        history = self.model.fit(
            train_data,
            validation_data=val_data,
            epochs=epochs,
            callbacks=callbacks
        )
        return history
    
    def save_model(self, path):
        """Save model weights"""
        self.model.save_weights(path)
    
    def load_model(self, path):
        """Load model weights"""
        self.model.load_weights(path)
