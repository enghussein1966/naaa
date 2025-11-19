"""
Laboratory Test Analysis Module
Analyzes CBC, liver/kidney function, biochemistry tests
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import xgboost as xgb
import joblib


class CBCAnalyzer:
    """
    Complete Blood Count (CBC) Analyzer
    Detects anemia, infections, blood disorders
    """
    
    def __init__(self, model_path=None):
        """Initialize CBC analyzer"""
        self.model = GradientBoostingClassifier(
            n_estimators=200,
            learning_rate=0.1,
            max_depth=5,
            random_state=42
        )
        self.scaler = StandardScaler()
        
        # Normal ranges for CBC parameters
        self.normal_ranges = {
            'wbc': (4.0, 11.0),  # White Blood Cells (10^9/L)
            'rbc_male': (4.5, 5.9),  # Red Blood Cells (10^12/L) - Male
            'rbc_female': (4.1, 5.1),  # Red Blood Cells (10^12/L) - Female
            'hemoglobin_male': (13.5, 17.5),  # g/dL - Male
            'hemoglobin_female': (12.0, 15.5),  # g/dL - Female
            'hematocrit_male': (38.8, 50.0),  # % - Male
            'hematocrit_female': (34.9, 44.5),  # % - Female
            'mcv': (80.0, 100.0),  # Mean Corpuscular Volume (fL)
            'mch': (27.0, 33.0),  # Mean Corpuscular Hemoglobin (pg)
            'mchc': (32.0, 36.0),  # Mean Corpuscular Hemoglobin Concentration (g/dL)
            'platelets': (150.0, 400.0),  # 10^9/L
            'neutrophils': (40.0, 70.0),  # %
            'lymphocytes': (20.0, 40.0),  # %
            'monocytes': (2.0, 10.0),  # %
            'eosinophils': (1.0, 6.0),  # %
            'basophils': (0.0, 2.0),  # %
        }
        
        self.conditions = [
            'Normal',
            'Iron_Deficiency_Anemia',
            'Vitamin_B12_Deficiency_Anemia',
            'Bacterial_Infection',
            'Viral_Infection',
            'Leukemia',
            'Thrombocytopenia',
            'Polycythemia'
        ]
        
        if model_path:
            self.load_model(model_path)
    
    def engineer_features(self, cbc_data):
        """
        Create derived features from CBC data
        
        Args:
            cbc_data: Dictionary with CBC test values
            
        Returns:
            Feature array
        """
        features = []
        
        # Basic features
        features.extend([
            cbc_data.get('wbc', 0),
            cbc_data.get('rbc', 0),
            cbc_data.get('hemoglobin', 0),
            cbc_data.get('hematocrit', 0),
            cbc_data.get('mcv', 0),
            cbc_data.get('mch', 0),
            cbc_data.get('mchc', 0),
            cbc_data.get('platelets', 0),
            cbc_data.get('neutrophils', 0),
            cbc_data.get('lymphocytes', 0),
            cbc_data.get('monocytes', 0),
            cbc_data.get('eosinophils', 0),
            cbc_data.get('basophils', 0),
        ])
        
        # Derived features
        # Neutrophil-to-Lymphocyte Ratio (NLR) - inflammation marker
        nlr = cbc_data.get('neutrophils', 0) / max(cbc_data.get('lymphocytes', 1), 0.1)
        features.append(nlr)
        
        # Platelet-to-Lymphocyte Ratio (PLR)
        plr = cbc_data.get('platelets', 0) / max(cbc_data.get('lymphocytes', 1), 0.1)
        features.append(plr)
        
        # Red Cell Distribution Width (if available)
        rdw = cbc_data.get('rdw', 13.0)
        features.append(rdw)
        
        return np.array(features).reshape(1, -1)
    
    def check_abnormalities(self, cbc_data, gender='male'):
        """
        Check for abnormal values in CBC
        
        Args:
            cbc_data: Dictionary with CBC test values
            gender: Patient gender ('male' or 'female')
            
        Returns:
            Dictionary with abnormalities
        """
        abnormalities = []
        
        for param, value in cbc_data.items():
            if param in self.normal_ranges:
                min_val, max_val = self.normal_ranges[param]
                
                if value < min_val:
                    abnormalities.append({
                        'parameter': param,
                        'value': value,
                        'status': 'Low',
                        'normal_range': f'{min_val}-{max_val}',
                        'deviation': f'{((min_val - value) / min_val * 100):.1f}% below normal'
                    })
                elif value > max_val:
                    abnormalities.append({
                        'parameter': param,
                        'value': value,
                        'status': 'High',
                        'normal_range': f'{min_val}-{max_val}',
                        'deviation': f'{((value - max_val) / max_val * 100):.1f}% above normal'
                    })
            
            # Gender-specific checks
            if gender == 'male':
                if param == 'rbc':
                    min_val, max_val = self.normal_ranges['rbc_male']
                elif param == 'hemoglobin':
                    min_val, max_val = self.normal_ranges['hemoglobin_male']
                elif param == 'hematocrit':
                    min_val, max_val = self.normal_ranges['hematocrit_male']
                else:
                    continue
            else:
                if param == 'rbc':
                    min_val, max_val = self.normal_ranges['rbc_female']
                elif param == 'hemoglobin':
                    min_val, max_val = self.normal_ranges['hemoglobin_female']
                elif param == 'hematocrit':
                    min_val, max_val = self.normal_ranges['hematocrit_female']
                else:
                    continue
            
            if value < min_val or value > max_val:
                status = 'Low' if value < min_val else 'High'
                deviation = ((min_val - value) / min_val * 100) if status == 'Low' else ((value - max_val) / max_val * 100)
                
                # Check if already added
                if not any(a['parameter'] == param for a in abnormalities):
                    abnormalities.append({
                        'parameter': param,
                        'value': value,
                        'status': status,
                        'normal_range': f'{min_val}-{max_val}',
                        'deviation': f'{abs(deviation):.1f}% {"below" if status == "Low" else "above"} normal'
                    })
        
        return abnormalities
    
    def analyze(self, cbc_data, gender='male', age=None):
        """
        Comprehensive CBC analysis
        
        Args:
            cbc_data: Dictionary with CBC test values
            gender: Patient gender
            age: Patient age (optional)
            
        Returns:
            Analysis results with diagnosis and recommendations
        """
        # Check abnormalities
        abnormalities = self.check_abnormalities(cbc_data, gender)
        
        # Engineer features
        features = self.engineer_features(cbc_data)
        
        # Scale features
        features_scaled = self.scaler.transform(features)
        
        # Predict condition (if model is trained)
        try:
            prediction_proba = self.model.predict_proba(features_scaled)[0]
            predicted_condition = self.conditions[np.argmax(prediction_proba)]
            confidence = float(np.max(prediction_proba))
        except:
            # Fallback to rule-based diagnosis
            predicted_condition, confidence = self._rule_based_diagnosis(cbc_data, abnormalities)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            predicted_condition,
            abnormalities,
            cbc_data
        )
        
        results = {
            'predicted_condition': predicted_condition,
            'confidence': confidence,
            'abnormalities': abnormalities,
            'abnormality_count': len(abnormalities),
            'severity': self._assess_severity(abnormalities),
            'recommendations': recommendations,
            'follow_up_required': len(abnormalities) > 0 or confidence < 0.7
        }
        
        return results
    
    def _rule_based_diagnosis(self, cbc_data, abnormalities):
        """Rule-based diagnosis when ML model is not available"""
        hb = cbc_data.get('hemoglobin', 15)
        mcv = cbc_data.get('mcv', 90)
        wbc = cbc_data.get('wbc', 7)
        platelets = cbc_data.get('platelets', 250)
        
        # Anemia detection
        if hb < 12:
            if mcv < 80:
                return 'Iron_Deficiency_Anemia', 0.75
            elif mcv > 100:
                return 'Vitamin_B12_Deficiency_Anemia', 0.75
        
        # Infection detection
        if wbc > 11:
            neutrophils = cbc_data.get('neutrophils', 50)
            if neutrophils > 70:
                return 'Bacterial_Infection', 0.70
        elif wbc < 4:
            return 'Viral_Infection', 0.65
        
        # Platelet disorders
        if platelets < 150:
            return 'Thrombocytopenia', 0.70
        
        # Polycythemia
        if hb > 17:
            return 'Polycythemia', 0.70
        
        return 'Normal', 0.80
    
    def _assess_severity(self, abnormalities):
        """Assess severity based on abnormalities"""
        if len(abnormalities) == 0:
            return 'Normal'
        elif len(abnormalities) <= 2:
            return 'Mild'
        elif len(abnormalities) <= 4:
            return 'Moderate'
        else:
            return 'Severe'
    
    def _generate_recommendations(self, condition, abnormalities, cbc_data):
        """Generate medical recommendations"""
        recommendations = []
        
        condition_recommendations = {
            'Normal': ['Maintain healthy lifestyle', 'Regular check-ups recommended'],
            'Iron_Deficiency_Anemia': [
                'Iron supplementation recommended',
                'Increase iron-rich foods (red meat, spinach, lentils)',
                'Check for sources of blood loss',
                'Retest in 4-6 weeks'
            ],
            'Vitamin_B12_Deficiency_Anemia': [
                'Vitamin B12 supplementation',
                'Consider B12 injections if severe',
                'Check for absorption issues',
                'Dietary counseling'
            ],
            'Bacterial_Infection': [
                'Antibiotic therapy may be required',
                'Identify source of infection',
                'Monitor WBC count',
                'Rest and hydration'
            ],
            'Viral_Infection': [
                'Supportive care',
                'Rest and hydration',
                'Monitor symptoms',
                'Retest if symptoms persist'
            ],
            'Leukemia': [
                'URGENT: Immediate hematologist consultation',
                'Bone marrow biopsy may be needed',
                'Further specialized testing required'
            ],
            'Thrombocytopenia': [
                'Avoid activities with bleeding risk',
                'Hematologist consultation',
                'Investigate underlying cause',
                'Monitor platelet count closely'
            ],
            'Polycythemia': [
                'Hematologist consultation',
                'Investigate secondary causes',
                'Monitor for complications',
                'May require phlebotomy'
            ]
        }
        
        recommendations = condition_recommendations.get(
            condition,
            ['Consult with healthcare provider for detailed evaluation']
        )
        
        return recommendations
    
    def train(self, X_train, y_train):
        """Train the model"""
        self.scaler.fit(X_train)
        X_train_scaled = self.scaler.transform(X_train)
        self.model.fit(X_train_scaled, y_train)
    
    def save_model(self, model_path, scaler_path):
        """Save model and scaler"""
        joblib.dump(self.model, model_path)
        joblib.dump(self.scaler, scaler_path)
    
    def load_model(self, model_path, scaler_path=None):
        """Load model and scaler"""
        self.model = joblib.load(model_path)
        if scaler_path:
            self.scaler = joblib.load(scaler_path)
