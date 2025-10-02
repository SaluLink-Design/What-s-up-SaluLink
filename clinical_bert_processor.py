"""
ClinicalBERT Processor for SaluLink
Processes clinical notes to detect endocrine and metabolic conditions
"""

import torch
import numpy as np
from transformers import BertTokenizer, BertForSequenceClassification
import logging
from typing import Dict, List, Optional
import re

logger = logging.getLogger(__name__)

class ClinicalBERTProcessor:
    """Processes clinical notes using ClinicalBERT for condition detection"""
    
    def __init__(self, model_path: str = None):
        """Initialize the ClinicalBERT processor"""
        self.model = None
        self.tokenizer = None
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Define the 5 target conditions
        self.target_conditions = [
            "addison's disease",
            "diabetes insipidus", 
            "diabetes mellitus type 1",
            "diabetes mellitus type 2",
            "hypothyroidism"
        ]
        
        # Condition keywords for rule-based fallback
        self.condition_keywords = {
            "addison's disease": [
                "addison", "adrenal insufficiency", "adrenocortical", "cortisol deficiency",
                "primary adrenal", "adrenal crisis", "hypocortisolism"
            ],
            "diabetes insipidus": [
                "diabetes insipidus", "vasopressin deficiency", "adh deficiency",
                "nephrogenic diabetes insipidus", "central diabetes insipidus"
            ],
            "diabetes mellitus type 1": [
                "type 1 diabetes", "insulin dependent diabetes", "iddm", "t1dm",
                "juvenile diabetes", "autoimmune diabetes"
            ],
            "diabetes mellitus type 2": [
                "type 2 diabetes", "non-insulin dependent diabetes", "niddm", "t2dm",
                "adult onset diabetes", "diabetes mellitus"
            ],
            "hypothyroidism": [
                "hypothyroidism", "underactive thyroid", "low thyroid", "thyroid deficiency",
                "myxedema", "hashimoto", "thyroiditis"
            ]
        }
        
        # Load model if path provided
        if model_path:
            self.load_model(model_path)
        else:
            # Use rule-based approach as fallback
            logger.info("No model path provided, using rule-based condition detection")
    
    def load_model(self, model_path: str):
        """Load the ClinicalBERT model"""
        try:
            self.tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
            self.model = BertForSequenceClassification.from_pretrained(model_path)
            self.model.to(self.device)
            self.model.eval()
            logger.info(f"ClinicalBERT model loaded from {model_path}")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            logger.info("Falling back to rule-based detection")
    
    def preprocess_text(self, text: str) -> str:
        """Preprocess clinical note text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Remove common medical note artifacts
        text = re.sub(r'\[.*?\]', '', text)  # Remove bracketed notes
        text = re.sub(r'\(.*?\)', '', text)  # Remove parenthetical notes
        
        # Normalize common abbreviations
        text = re.sub(r'\bDM\b', 'diabetes mellitus', text, flags=re.IGNORECASE)
        text = re.sub(r'\bT1DM\b', 'type 1 diabetes mellitus', text, flags=re.IGNORECASE)
        text = re.sub(r'\bT2DM\b', 'type 2 diabetes mellitus', text, flags=re.IGNORECASE)
        text = re.sub(r'\bIDDM\b', 'insulin dependent diabetes mellitus', text, flags=re.IGNORECASE)
        text = re.sub(r'\bNIDDM\b', 'non-insulin dependent diabetes mellitus', text, flags=re.IGNORECASE)
        
        return text.lower()
    
    def rule_based_detection(self, text: str) -> List[Dict]:
        """Rule-based condition detection using keywords"""
        detected_conditions = []
        text_lower = text.lower()
        
        for condition, keywords in self.condition_keywords.items():
            matches = []
            for keyword in keywords:
                if keyword.lower() in text_lower:
                    matches.append(keyword)
            
            if matches:
                # Calculate confidence based on number of matches
                confidence = min(len(matches) / len(keywords) + 0.3, 1.0)
                
                detected_conditions.append({
                    'condition': condition,
                    'confidence': confidence,
                    'matched_keywords': matches,
                    'method': 'rule_based'
                })
        
        # Sort by confidence
        detected_conditions.sort(key=lambda x: x['confidence'], reverse=True)
        return detected_conditions
    
    def bert_based_detection(self, text: str) -> List[Dict]:
        """BERT-based condition detection"""
        if not self.model or not self.tokenizer:
            return []
        
        try:
            # Tokenize input
            inputs = self.tokenizer(
                text,
                return_tensors='pt',
                max_length=512,
                truncation=True,
                padding=True
            )
            
            # Move to device
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Get predictions
            with torch.no_grad():
                outputs = self.model(**inputs)
                predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
            
            # Map predictions to conditions
            detected_conditions = []
            for i, condition in enumerate(self.target_conditions):
                confidence = predictions[0][i].item()
                if confidence > 0.1:  # Threshold for detection
                    detected_conditions.append({
                        'condition': condition,
                        'confidence': confidence,
                        'method': 'bert'
                    })
            
            # Sort by confidence
            detected_conditions.sort(key=lambda x: x['confidence'], reverse=True)
            return detected_conditions
            
        except Exception as e:
            logger.error(f"BERT detection failed: {e}")
            return []
    
    def analyze_note(self, note_text: str) -> Dict:
        """Analyze clinical note and detect conditions"""
        try:
            # Preprocess text
            processed_text = self.preprocess_text(note_text)
            
            # Try BERT-based detection first
            bert_results = self.bert_based_detection(processed_text)
            
            # Use rule-based detection as fallback or supplement
            rule_results = self.rule_based_detection(processed_text)
            
            # Combine results
            all_conditions = []
            
            # Add BERT results
            for result in bert_results:
                all_conditions.append(result)
            
            # Add rule-based results that weren't already detected
            for rule_result in rule_results:
                condition_name = rule_result['condition']
                already_detected = any(
                    result['condition'] == condition_name 
                    for result in all_conditions
                )
                
                if not already_detected:
                    all_conditions.append(rule_result)
            
            # Remove duplicates and sort by confidence
            unique_conditions = {}
            for condition in all_conditions:
                condition_name = condition['condition']
                if condition_name not in unique_conditions:
                    unique_conditions[condition_name] = condition
                else:
                    # Keep the one with higher confidence
                    if condition['confidence'] > unique_conditions[condition_name]['confidence']:
                        unique_conditions[condition_name] = condition
            
            final_conditions = list(unique_conditions.values())
            final_conditions.sort(key=lambda x: x['confidence'], reverse=True)
            
            return {
                'conditions': final_conditions,
                'processed_text': processed_text,
                'analysis_method': 'hybrid',
                'total_conditions_found': len(final_conditions)
            }
            
        except Exception as e:
            logger.error(f"Error analyzing note: {e}")
            return {
                'conditions': [],
                'error': str(e),
                'analysis_method': 'failed'
            }
    
    def get_condition_confidence(self, note_text: str, condition: str) -> float:
        """Get confidence score for a specific condition"""
        analysis = self.analyze_note(note_text)
        
        for result in analysis['conditions']:
            if result['condition'].lower() == condition.lower():
                return result['confidence']
        
        return 0.0
    
    def validate_condition(self, note_text: str, condition: str) -> bool:
        """Validate if a condition is present in the note"""
        confidence = self.get_condition_confidence(note_text, condition)
        return confidence > 0.3  # Threshold for validation
