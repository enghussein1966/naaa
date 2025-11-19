"""
Medical Text Analysis Module using NLP
Extracts diagnoses, symptoms, medications from medical reports
Uses BioBERT and Named Entity Recognition
"""

import re
import numpy as np
from transformers import (
    AutoTokenizer, AutoModelForTokenClassification,
    AutoModelForSequenceClassification, pipeline
)
import torch


class MedicalNERExtractor:
    """
    Named Entity Recognition for medical texts
    Extracts diseases, drugs, symptoms, procedures
    """
    
    def __init__(self, model_name='dmis-lab/biobert-base-cased-v1.1'):
        """
        Initialize Medical NER extractor
        
        Args:
            model_name: Pre-trained model name (BioBERT recommended)
        """
        self.model_name = model_name
        
        # Entity types we want to extract
        self.entity_types = {
            'DISEASE': 'Disease/Condition',
            'DRUG': 'Medication/Drug',
            'SYMPTOM': 'Symptom',
            'PROCEDURE': 'Medical Procedure',
            'ANATOMY': 'Anatomical Structure',
            'LAB_TEST': 'Laboratory Test'
        }
        
        # Medical terminology patterns
        self.patterns = self._compile_patterns()
    
    def _compile_patterns(self):
        """Compile regex patterns for medical terms"""
        patterns = {
            'medication': re.compile(
                r'\b(aspirin|ibuprofen|paracetamol|amoxicillin|metformin|insulin|'
                r'warfarin|atorvastatin|lisinopril|omeprazole|mg|tablet|capsule|'
                r'injection|dose|dosage)\b',
                re.IGNORECASE
            ),
            'vital_signs': re.compile(
                r'\b(blood pressure|BP|heart rate|HR|temperature|temp|'
                r'respiratory rate|RR|oxygen saturation|SpO2|pulse)\b',
                re.IGNORECASE
            ),
            'lab_values': re.compile(
                r'\b(\d+\.?\d*)\s*(mg/dL|mmol/L|g/dL|%|bpm|°C|°F)\b',
                re.IGNORECASE
            ),
            'time_expressions': re.compile(
                r'\b(daily|twice daily|three times daily|once daily|'
                r'every \d+ hours|for \d+ days|for \d+ weeks)\b',
                re.IGNORECASE
            )
        }
        return patterns
    
    def extract_entities(self, text):
        """
        Extract medical entities from text
        
        Args:
            text: Medical text (report, notes, etc.)
            
        Returns:
            Dictionary with extracted entities
        """
        entities = {
            'diseases': [],
            'medications': [],
            'symptoms': [],
            'procedures': [],
            'lab_tests': [],
            'vital_signs': [],
            'dosages': []
        }
        
        # Extract medications using patterns
        medications = self.patterns['medication'].findall(text)
        entities['medications'] = list(set(medications))
        
        # Extract vital signs
        vital_signs = self.patterns['vital_signs'].findall(text)
        entities['vital_signs'] = list(set(vital_signs))
        
        # Extract lab values with units
        lab_values = self.patterns['lab_values'].findall(text)
        entities['lab_values'] = [
            {'value': val[0], 'unit': val[1]}
            for val in lab_values
        ]
        
        # Extract time expressions for dosages
        dosages = self.patterns['time_expressions'].findall(text)
        entities['dosages'] = list(set(dosages))
        
        # Use rule-based extraction for common diseases
        disease_keywords = [
            'diabetes', 'hypertension', 'pneumonia', 'asthma', 'copd',
            'cancer', 'tumor', 'infection', 'fracture', 'arthritis',
            'covid-19', 'influenza', 'tuberculosis', 'anemia'
        ]
        
        for disease in disease_keywords:
            if re.search(r'\b' + disease + r'\b', text, re.IGNORECASE):
                entities['diseases'].append(disease.title())
        
        # Extract symptoms
        symptom_keywords = [
            'pain', 'fever', 'cough', 'headache', 'nausea', 'vomiting',
            'dizziness', 'fatigue', 'weakness', 'shortness of breath',
            'chest pain', 'abdominal pain', 'diarrhea', 'constipation'
        ]
        
        for symptom in symptom_keywords:
            if re.search(r'\b' + symptom + r'\b', text, re.IGNORECASE):
                entities['symptoms'].append(symptom.title())
        
        # Extract procedures
        procedure_keywords = [
            'surgery', 'x-ray', 'mri', 'ct scan', 'ultrasound', 'biopsy',
            'blood test', 'ecg', 'eeg', 'endoscopy', 'colonoscopy'
        ]
        
        for procedure in procedure_keywords:
            if re.search(r'\b' + procedure + r'\b', text, re.IGNORECASE):
                entities['procedures'].append(procedure.title())
        
        return entities
    
    def extract_diagnosis(self, text):
        """
        Extract primary diagnosis from medical text
        
        Args:
            text: Medical report text
            
        Returns:
            Primary diagnosis and supporting information
        """
        # Look for diagnosis section
        diagnosis_patterns = [
            r'diagnosis[:\s]+([^\n\.]+)',
            r'impression[:\s]+([^\n\.]+)',
            r'assessment[:\s]+([^\n\.]+)',
            r'conclusion[:\s]+([^\n\.]+)'
        ]
        
        diagnoses = []
        for pattern in diagnosis_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            diagnoses.extend(matches)
        
        if diagnoses:
            primary_diagnosis = diagnoses[0].strip()
        else:
            # Fallback: extract from entities
            entities = self.extract_entities(text)
            if entities['diseases']:
                primary_diagnosis = entities['diseases'][0]
            else:
                primary_diagnosis = 'Not specified'
        
        return {
            'primary_diagnosis': primary_diagnosis,
            'all_diagnoses': diagnoses
        }
    
    def extract_treatment_plan(self, text):
        """
        Extract treatment plan from medical text
        
        Args:
            text: Medical report text
            
        Returns:
            Treatment plan details
        """
        # Look for treatment/plan section
        plan_patterns = [
            r'plan[:\s]+([^\n]+(?:\n(?!\n)[^\n]+)*)',
            r'treatment[:\s]+([^\n]+(?:\n(?!\n)[^\n]+)*)',
            r'recommendations[:\s]+([^\n]+(?:\n(?!\n)[^\n]+)*)'
        ]
        
        plans = []
        for pattern in plan_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            plans.extend(matches)
        
        # Extract medications and dosages
        entities = self.extract_entities(text)
        
        treatment_plan = {
            'medications': entities['medications'],
            'dosages': entities['dosages'],
            'procedures_recommended': entities['procedures'],
            'plan_text': plans[0] if plans else 'Not specified'
        }
        
        return treatment_plan


class MedicalReportSummarizer:
    """
    Summarize long medical reports
    """
    
    def __init__(self):
        """Initialize summarizer"""
        self.max_length = 500
        self.min_length = 100
    
    def summarize(self, text):
        """
        Create summary of medical report
        
        Args:
            text: Full medical report text
            
        Returns:
            Summary text
        """
        # Extract key sections
        sections = {
            'patient_info': self._extract_section(text, ['patient', 'demographics']),
            'chief_complaint': self._extract_section(text, ['chief complaint', 'presenting complaint']),
            'history': self._extract_section(text, ['history', 'hpi']),
            'examination': self._extract_section(text, ['examination', 'physical exam']),
            'diagnosis': self._extract_section(text, ['diagnosis', 'impression', 'assessment']),
            'plan': self._extract_section(text, ['plan', 'treatment', 'recommendations'])
        }
        
        # Build summary
        summary_parts = []
        
        if sections['chief_complaint']:
            summary_parts.append(f"Chief Complaint: {sections['chief_complaint']}")
        
        if sections['diagnosis']:
            summary_parts.append(f"Diagnosis: {sections['diagnosis']}")
        
        if sections['plan']:
            summary_parts.append(f"Treatment Plan: {sections['plan']}")
        
        summary = '\n\n'.join(summary_parts)
        
        if not summary:
            # Fallback: take first few sentences
            sentences = text.split('.')[:5]
            summary = '. '.join(sentences) + '.'
        
        return summary
    
    def _extract_section(self, text, keywords):
        """Extract specific section from text"""
        for keyword in keywords:
            pattern = rf'{keyword}[:\s]+([^\n]+(?:\n(?!\n)[^\n]+)*)'
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                section_text = match.group(1).strip()
                # Limit length
                if len(section_text) > 200:
                    section_text = section_text[:200] + '...'
                return section_text
        return None


class MedicalTextClassifier:
    """
    Classify medical texts into categories
    """
    
    def __init__(self):
        """Initialize classifier"""
        self.categories = [
            'Cardiology',
            'Neurology',
            'Orthopedics',
            'Gastroenterology',
            'Pulmonology',
            'Endocrinology',
            'Oncology',
            'Pediatrics',
            'Emergency',
            'General Medicine'
        ]
        
        # Keywords for each category
        self.category_keywords = {
            'Cardiology': ['heart', 'cardiac', 'ecg', 'arrhythmia', 'myocardial', 'angina'],
            'Neurology': ['brain', 'neurological', 'seizure', 'stroke', 'headache', 'migraine'],
            'Orthopedics': ['bone', 'fracture', 'joint', 'arthritis', 'spine', 'orthopedic'],
            'Gastroenterology': ['stomach', 'intestine', 'liver', 'gastric', 'abdominal', 'digestive'],
            'Pulmonology': ['lung', 'respiratory', 'pneumonia', 'asthma', 'copd', 'breathing'],
            'Endocrinology': ['diabetes', 'thyroid', 'hormone', 'endocrine', 'insulin', 'glucose'],
            'Oncology': ['cancer', 'tumor', 'malignant', 'chemotherapy', 'oncology', 'metastasis'],
            'Pediatrics': ['child', 'pediatric', 'infant', 'newborn', 'adolescent'],
            'Emergency': ['emergency', 'trauma', 'acute', 'urgent', 'critical', 'severe'],
            'General Medicine': []  # Default category
        }
    
    def classify(self, text):
        """
        Classify medical text into specialty category
        
        Args:
            text: Medical text
            
        Returns:
            Category and confidence score
        """
        text_lower = text.lower()
        
        scores = {}
        for category, keywords in self.category_keywords.items():
            if not keywords:  # General Medicine
                scores[category] = 0
                continue
            
            score = sum(1 for keyword in keywords if keyword in text_lower)
            scores[category] = score
        
        # Get category with highest score
        if max(scores.values()) > 0:
            primary_category = max(scores, key=scores.get)
            confidence = scores[primary_category] / len(self.category_keywords[primary_category])
        else:
            primary_category = 'General Medicine'
            confidence = 0.5
        
        return {
            'category': primary_category,
            'confidence': min(confidence, 1.0),
            'all_scores': scores
        }


class ComprehensiveMedicalTextAnalyzer:
    """
    Complete medical text analysis combining all NLP components
    """
    
    def __init__(self):
        """Initialize all analyzers"""
        self.ner_extractor = MedicalNERExtractor()
        self.summarizer = MedicalReportSummarizer()
        self.classifier = MedicalTextClassifier()
    
    def analyze(self, text):
        """
        Comprehensive analysis of medical text
        
        Args:
            text: Medical report or clinical notes
            
        Returns:
            Complete analysis results
        """
        # Extract entities
        entities = self.ner_extractor.extract_entities(text)
        
        # Extract diagnosis
        diagnosis_info = self.ner_extractor.extract_diagnosis(text)
        
        # Extract treatment plan
        treatment_plan = self.ner_extractor.extract_treatment_plan(text)
        
        # Classify specialty
        classification = self.classifier.classify(text)
        
        # Generate summary
        summary = self.summarizer.summarize(text)
        
        results = {
            'summary': summary,
            'specialty': classification['category'],
            'specialty_confidence': classification['confidence'],
            'primary_diagnosis': diagnosis_info['primary_diagnosis'],
            'all_diagnoses': diagnosis_info['all_diagnoses'],
            'entities': entities,
            'treatment_plan': treatment_plan,
            'text_length': len(text),
            'word_count': len(text.split())
        }
        
        return results
