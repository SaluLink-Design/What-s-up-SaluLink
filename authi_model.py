"""
Authi 1.0: AI Model for Endocrine & Metabolic Disorders Treatment Mapping

This model maps medical conditions to their corresponding diagnostic and ongoing 
management treatment baskets based on Prescribed Minimum Benefits (PMB) data.
"""

import pandas as pd
import json
import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class TreatmentItem:
    """Represents a single treatment item with description, code, and coverage."""
    description: str
    code: str
    coverage_count: int
    specialist_coverage: Optional[int] = None

@dataclass
class TreatmentBasket:
    """Represents a treatment basket (diagnostic or ongoing management)."""
    items: List[TreatmentItem]
    
    def to_dict(self):
        return {
            'items': [asdict(item) for item in self.items]
        }

@dataclass
class ConditionMapping:
    """Represents a complete mapping of a condition to its treatment baskets."""
    condition_name: str
    icd_codes: List[str]
    diagnostic_basket: TreatmentBasket
    ongoing_management_basket: TreatmentBasket
    
    def to_dict(self):
        return {
            'condition_name': self.condition_name,
            'icd_codes': self.icd_codes,
            'diagnostic_basket': self.diagnostic_basket.to_dict(),
            'ongoing_management_basket': self.ongoing_management_basket.to_dict()
        }

class AuthiModel:
    """Main Authi 1.0 model for condition-treatment mapping."""
    
    def __init__(self):
        self.condition_mappings: Dict[str, ConditionMapping] = {}
        self.training_data = None
        self.is_trained = False
        
    def load_data(self, conditions_file: str, treatments_file: str) -> None:
        """Load and process the condition and treatment data files."""
        logger.info("Loading condition and treatment data...")
        
        # Load conditions data
        conditions_df = pd.read_csv(conditions_file)
        logger.info(f"Loaded {len(conditions_df)} condition records")
        
        # Load treatments data - handle multi-line cells
        treatments_df = pd.read_csv(treatments_file, quoting=1)  # quoting=1 handles quoted fields
        logger.info(f"Loaded {len(treatments_df)} treatment records")
        
        self.training_data = {
            'conditions': conditions_df,
            'treatments': treatments_df
        }
        
    def _clean_condition_name(self, name: str) -> str:
        """Clean and standardize condition names."""
        # Remove extra whitespace and standardize
        cleaned = re.sub(r'\s+', ' ', name.strip())
        # Normalize apostrophes
        cleaned = cleaned.replace("'", "'").replace("'", "'")
        return cleaned
    
    def _parse_codes(self, code_string: str) -> List[str]:
        """Parse procedure/test codes from the CSV format."""
        if pd.isna(code_string) or code_string == '':
            return []
        
        # Split by common delimiters and clean
        codes = re.split(r'[,\n\r]+', str(code_string))
        codes = [code.strip() for code in codes if code.strip()]
        return codes
    
    def _parse_coverage_count(self, coverage_str) -> int:
        """Parse coverage count from string format."""
        if pd.isna(coverage_str) or coverage_str == '':
            return 0
        
        # Extract numeric value
        match = re.search(r'\d+', str(coverage_str))
        return int(match.group()) if match else 0
    
    def _parse_specialist_coverage(self, specialist_str) -> Optional[int]:
        """Parse specialist coverage from string format."""
        if pd.isna(specialist_str) or specialist_str == '':
            return None
        
        # Extract numeric value
        match = re.search(r'\d+', str(specialist_str))
        return int(match.group()) if match else None
    
    def train(self) -> None:
        """Train the model by processing the loaded data and creating mappings."""
        if self.training_data is None:
            raise ValueError("No training data loaded. Call load_data() first.")
        
        logger.info("Training Authi 1.0 model...")
        
        conditions_df = self.training_data['conditions']
        treatments_df = self.training_data['treatments']
        
        # Group conditions by name
        condition_groups = conditions_df.groupby('CHRONIC CONDITIONS')
        
        for condition_name, group in condition_groups:
            clean_name = self._clean_condition_name(condition_name)
            icd_codes = group['ICD-CODE'].tolist()
            
            # Get treatment data for this condition
            # Normalize apostrophes in treatment data for comparison
            treatments_df_normalized = treatments_df.copy()
            treatments_df_normalized['CONDITION_NORMALIZED'] = treatments_df_normalized['CONDITION'].str.replace(chr(8217), "'").str.replace(chr(8216), "'")
            
            # Also normalize the condition name we're looking for
            normalized_condition_name = condition_name.replace("'", "'").replace("'", "'")
            
            condition_treatments = treatments_df_normalized[
                (treatments_df_normalized['CONDITION_NORMALIZED'].str.lower() == normalized_condition_name.lower()) |
                (treatments_df_normalized['CONDITION_NORMALIZED'].str.contains(normalized_condition_name, case=False, na=False))
            ]
            
            if condition_treatments.empty:
                # Debug: show available conditions in treatment data
                available_conditions = treatments_df['CONDITION'].dropna().unique()
                logger.warning(f"No treatment data found for condition: {condition_name}")
                logger.warning(f"Available conditions in treatment data: {list(available_conditions)}")
                continue
            
            # Build diagnostic basket
            diagnostic_items = []
            ongoing_items = []
            
            for _, row in condition_treatments.iterrows():
                # Diagnostic basket items
                if pd.notna(row['DIAGNOSTIC BASKET']) and row['DIAGNOSTIC BASKET'] != '':
                    diagnostic_item = TreatmentItem(
                        description=str(row['DIAGNOSTIC BASKET']),
                        code=str(row['DIAGNOSTIC BASKET.1']) if pd.notna(row['DIAGNOSTIC BASKET.1']) else '',
                        coverage_count=self._parse_coverage_count(row['DIAGNOSTIC BASKET.2'])
                    )
                    diagnostic_items.append(diagnostic_item)
                
                # Ongoing management basket items
                if pd.notna(row['ONGOING MANAGEMENT BASKET']) and row['ONGOING MANAGEMENT BASKET'] != '':
                    ongoing_item = TreatmentItem(
                        description=str(row['ONGOING MANAGEMENT BASKET']),
                        code=str(row['ONGOING MANAGEMENT BASKET.1']) if pd.notna(row['ONGOING MANAGEMENT BASKET.1']) else '',
                        coverage_count=self._parse_coverage_count(row['ONGOING MANAGEMENT BASKET.2']),
                        specialist_coverage=self._parse_specialist_coverage(row['ONGOING MANAGEMENT BASKET.3'])
                    )
                    ongoing_items.append(ongoing_item)
            
            # Create condition mapping
            condition_mapping = ConditionMapping(
                condition_name=clean_name,
                icd_codes=icd_codes,
                diagnostic_basket=TreatmentBasket(diagnostic_items),
                ongoing_management_basket=TreatmentBasket(ongoing_items)
            )
            
            self.condition_mappings[clean_name.lower()] = condition_mapping
        
        self.is_trained = True
        logger.info(f"Training completed. Mapped {len(self.condition_mappings)} conditions.")
    
    def query_condition(self, condition_name: str) -> Optional[Dict]:
        """Query treatment information for a specific condition."""
        if not self.is_trained:
            raise ValueError("Model not trained. Call train() first.")
        
        # Try exact match first
        condition_key = condition_name.lower().strip()
        if condition_key in self.condition_mappings:
            return self.condition_mappings[condition_key].to_dict()
        
        # Try partial matches
        for key, mapping in self.condition_mappings.items():
            if condition_name.lower() in key or key in condition_name.lower():
                return mapping.to_dict()
        
        return None
    
    def list_conditions(self) -> List[str]:
        """List all available conditions."""
        if not self.is_trained:
            raise ValueError("Model not trained. Call train() first.")
        
        return list(self.condition_mappings.keys())
    
    def get_diagnostic_basket(self, condition_name: str) -> Optional[Dict]:
        """Get only the diagnostic basket for a condition."""
        condition_data = self.query_condition(condition_name)
        if condition_data:
            return condition_data['diagnostic_basket']
        return None
    
    def get_ongoing_management_basket(self, condition_name: str) -> Optional[Dict]:
        """Get only the ongoing management basket for a condition."""
        condition_data = self.query_condition(condition_name)
        if condition_data:
            return condition_data['ongoing_management_basket']
        return None
    
    def save_model(self, filepath: str) -> None:
        """Save the trained model to a JSON file."""
        if not self.is_trained:
            raise ValueError("Model not trained. Call train() first.")
        
        model_data = {
            'condition_mappings': {
                key: mapping.to_dict() 
                for key, mapping in self.condition_mappings.items()
            },
            'is_trained': self.is_trained
        }
        
        with open(filepath, 'w') as f:
            json.dump(model_data, f, indent=2)
        
        logger.info(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str) -> None:
        """Load a trained model from a JSON file."""
        with open(filepath, 'r') as f:
            model_data = json.load(f)
        
        self.condition_mappings = {}
        for key, mapping_data in model_data['condition_mappings'].items():
            # Reconstruct ConditionMapping object
            diagnostic_items = [
                TreatmentItem(**item) 
                for item in mapping_data['diagnostic_basket']['items']
            ]
            ongoing_items = [
                TreatmentItem(**item) 
                for item in mapping_data['ongoing_management_basket']['items']
            ]
            
            mapping = ConditionMapping(
                condition_name=mapping_data['condition_name'],
                icd_codes=mapping_data['icd_codes'],
                diagnostic_basket=TreatmentBasket(diagnostic_items),
                ongoing_management_basket=TreatmentBasket(ongoing_items)
            )
            
            self.condition_mappings[key] = mapping
        
        self.is_trained = model_data['is_trained']
        logger.info(f"Model loaded from {filepath}")
    
    def get_model_stats(self) -> Dict:
        """Get statistics about the trained model."""
        if not self.is_trained:
            return {'error': 'Model not trained'}
        
        total_conditions = len(self.condition_mappings)
        total_diagnostic_items = sum(
            len(mapping.diagnostic_basket.items) 
            for mapping in self.condition_mappings.values()
        )
        total_ongoing_items = sum(
            len(mapping.ongoing_management_basket.items) 
            for mapping in self.condition_mappings.values()
        )
        
        return {
            'total_conditions': total_conditions,
            'total_diagnostic_items': total_diagnostic_items,
            'total_ongoing_items': total_ongoing_items,
            'conditions': list(self.condition_mappings.keys())
        }

def main():
    """Main function to demonstrate Authi 1.0 usage."""
    # Initialize the model
    authi = AuthiModel()
    
    # Load training data
    conditions_file = "Endocrine & Metabolic Disorders.csv"
    treatments_file = "Endocrine & Metabolic Disorders Treatment.csv"
    
    try:
        authi.load_data(conditions_file, treatments_file)
        
        # Train the model
        authi.train()
        
        # Save the trained model
        authi.save_model("authi_model.json")
        
        # Display model statistics
        stats = authi.get_model_stats()
        print("\n=== Authi 1.0 Model Statistics ===")
        print(f"Total Conditions: {stats['total_conditions']}")
        print(f"Total Diagnostic Items: {stats['total_diagnostic_items']}")
        print(f"Total Ongoing Management Items: {stats['total_ongoing_items']}")
        print(f"Available Conditions: {', '.join(stats['conditions'])}")
        
        # Example queries
        print("\n=== Example Queries ===")
        test_conditions = ["addison's disease", "diabetes mellitus type 1", "hypothyroidism"]
        
        for condition in test_conditions:
            result = authi.query_condition(condition)
            if result:
                print(f"\n{condition.upper()}:")
                print(f"  Diagnostic Basket: {len(result['diagnostic_basket']['items'])} items")
                print(f"  Ongoing Management Basket: {len(result['ongoing_management_basket']['items'])} items")
            else:
                print(f"\n{condition.upper()}: Not found")
        
    except Exception as e:
        logger.error(f"Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())