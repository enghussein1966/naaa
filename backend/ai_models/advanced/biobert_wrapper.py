"""
BioBERT Integration Wrapper
Biomedical Language Representation Model
"""

import os
import torch
import numpy as np
from typing import Dict, Any, List, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BioBERTWrapper:
    """
    Wrapper for BioBERT model integration
    Specialized for biomedical and clinical text processing
    """
    
    def __init__(self, model_name: str = "dmis-lab/biobert-base-cased-v1.2"):
        """
        Initialize BioBERT wrapper
        
        Args:
            model_name: Hugging Face model name
        """
        self.model_name = model_name
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.tokenizer = None
        self.model = None
        
        logger.info(f"BioBERT Wrapper initialized on device: {self.device}")
    
    def load_model(self, task: str = "ner") -> bool:
        """
        Load BioBERT model for specific task
        
        Args:
            task: Task type (ner, qa, classification)
            
        Returns:
            Success status
        """
        try:
            from transformers import AutoTokenizer, AutoModelForTokenClassification, AutoModelForQuestionAnswering, AutoModelForSequenceClassification
            
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            
            if task == "ner":
                self.model = AutoModelForTokenClassification.from_pretrained(
                    self.model_name,
                    num_labels=9  # Biomedical entities
                ).to(self.device)
                
            elif task == "qa":
                self.model = AutoModelForQuestionAnswering.from_pretrained(
                    self.model_name
                ).to(self.device)
                
            elif task == "classification":
                self.model = AutoModelForSequenceClassification.from_pretrained(
                    self.model_name,
                    num_labels=10
                ).to(self.device)
            
            self.model.eval()
            logger.info(f"BioBERT model loaded for task: {task}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading BioBERT model: {e}")
            return False
    
    def extract_biomedical_entities(self, text: str) -> Dict[str, Any]:
        """
        Extract biomedical named entities from text
        
        Args:
            text: Input clinical/biomedical text
            
        Returns:
            Extracted entities
        """
        try:
            if self.model is None or self.tokenizer is None:
                self.load_model(task="ner")
            
            # Tokenize
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True
            ).to(self.device)
            
            # Inference
            with torch.no_grad():
                outputs = self.model(**inputs)
                predictions = torch.argmax(outputs.logits, dim=2)
            
            # Decode predictions
            tokens = self.tokenizer.convert_ids_to_tokens(inputs["input_ids"][0])
            labels = predictions[0].cpu().numpy()
            
            entities = self._extract_entities_from_labels(tokens, labels)
            
            return {
                'success': True,
                'entities': entities,
                'entity_count': len(entities),
                'text_length': len(text)
            }
            
        except Exception as e:
            logger.error(f"Error in entity extraction: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def answer_medical_question(
        self,
        question: str,
        context: str
    ) -> Dict[str, Any]:
        """
        Answer medical question based on context
        
        Args:
            question: Medical question
            context: Clinical context/document
            
        Returns:
            Answer and confidence
        """
        try:
            if self.model is None or self.tokenizer is None:
                self.load_model(task="qa")
            
            # Tokenize
            inputs = self.tokenizer(
                question,
                context,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True
            ).to(self.device)
            
            # Inference
            with torch.no_grad():
                outputs = self.model(**inputs)
                start_scores = outputs.start_logits
                end_scores = outputs.end_logits
            
            # Get answer
            start_idx = torch.argmax(start_scores)
            end_idx = torch.argmax(end_scores)
            
            answer_tokens = inputs["input_ids"][0][start_idx:end_idx+1]
            answer = self.tokenizer.decode(answer_tokens, skip_special_tokens=True)
            
            confidence = float(torch.max(start_scores) + torch.max(end_scores)) / 2
            
            return {
                'success': True,
                'answer': answer,
                'confidence': confidence,
                'question': question
            }
            
        except Exception as e:
            logger.error(f"Error in question answering: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def classify_medical_text(self, text: str) -> Dict[str, Any]:
        """
        Classify medical text into categories
        
        Args:
            text: Input medical text
            
        Returns:
            Classification results
        """
        try:
            if self.model is None or self.tokenizer is None:
                self.load_model(task="classification")
            
            # Tokenize
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True
            ).to(self.device)
            
            # Inference
            with torch.no_grad():
                outputs = self.model(**inputs)
                predictions = torch.softmax(outputs.logits, dim=1)
            
            predicted_class = torch.argmax(predictions, dim=1).item()
            confidence = predictions[0][predicted_class].item()
            
            # Map to category names
            categories = [
                "Cardiology", "Neurology", "Oncology", "Radiology",
                "Pathology", "Surgery", "Emergency", "Pediatrics",
                "Psychiatry", "General Medicine"
            ]
            
            return {
                'success': True,
                'category': categories[predicted_class],
                'confidence': confidence,
                'all_scores': predictions[0].cpu().numpy().tolist()
            }
            
        except Exception as e:
            logger.error(f"Error in classification: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _extract_entities_from_labels(
        self,
        tokens: List[str],
        labels: np.ndarray
    ) -> List[Dict[str, Any]]:
        """
        Extract entities from token labels
        
        Args:
            tokens: List of tokens
            labels: Predicted labels
            
        Returns:
            List of entities
        """
        entity_labels = {
            0: "O",
            1: "B-DISEASE",
            2: "I-DISEASE",
            3: "B-DRUG",
            4: "I-DRUG",
            5: "B-SYMPTOM",
            6: "I-SYMPTOM",
            7: "B-GENE",
            8: "I-GENE"
        }
        
        entities = []
        current_entity = None
        
        for token, label_id in zip(tokens, labels):
            label = entity_labels.get(label_id, "O")
            
            if label.startswith("B-"):
                if current_entity:
                    entities.append(current_entity)
                current_entity = {
                    'text': token,
                    'type': label[2:],
                    'confidence': 0.9
                }
            elif label.startswith("I-") and current_entity:
                current_entity['text'] += f" {token}"
            else:
                if current_entity:
                    entities.append(current_entity)
                    current_entity = None
        
        if current_entity:
            entities.append(current_entity)
        
        return entities


# Global instance
biobert_wrapper = BioBERTWrapper()
