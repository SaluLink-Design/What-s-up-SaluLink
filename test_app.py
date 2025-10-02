#!/usr/bin/env python3
"""
Test script for SaluLink application
Tests the core functionality without requiring the full web interface
"""

import json
import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from clinical_bert_processor import ClinicalBERTProcessor
from authi_interface import AuthiInterface
from pdf_generator import PDFGenerator

def test_clinical_bert():
    """Test ClinicalBERT processor"""
    print("Testing ClinicalBERT Processor...")
    
    processor = ClinicalBERTProcessor()
    
    # Test notes
    test_notes = [
        "Patient presents with fatigue, weight loss, and hyperpigmentation. Laboratory results show low cortisol levels and elevated ACTH. Diagnosis: Addison's disease.",
        "45-year-old male with polyuria, polydipsia, and nocturia. Urine osmolality is low despite high serum osmolality. Suspected diabetes insipidus.",
        "Patient with type 1 diabetes mellitus presents for routine follow-up. HbA1c is 7.2%. No complications noted.",
        "Elderly patient with hypothyroidism on levothyroxine. TSH levels are within normal range. Continue current treatment."
    ]
    
    for i, note in enumerate(test_notes, 1):
        print(f"\nTest Note {i}:")
        print(f"Input: {note[:100]}...")
        
        result = processor.analyze_note(note)
        
        if result.get('conditions'):
            print("Detected Conditions:")
            for condition in result['conditions']:
                print(f"  - {condition['condition']} (confidence: {condition['confidence']:.2f})")
        else:
            print("No conditions detected")
    
    print("\n✅ ClinicalBERT Processor test completed")

def test_authi_interface():
    """Test Authi interface"""
    print("\nTesting Authi Interface...")
    
    try:
        authi = AuthiInterface()
        
        # Test conditions
        test_conditions = [
            "addison's disease",
            "diabetes mellitus type 1",
            "hypothyroidism"
        ]
        
        for condition in test_conditions:
            print(f"\nTesting condition: {condition}")
            result = authi.model.query_condition(condition)
            
            if result and isinstance(result, dict):
                print(f"  ✅ Found: {result.get('condition_name', 'Unknown')}")
                print(f"  ICD Codes: {len(result.get('icd_codes', []))} codes")
                print(f"  Diagnostic items: {len(result.get('diagnostic_basket', {}).get('items', []))}")
                print(f"  Ongoing items: {len(result.get('ongoing_management_basket', {}).get('items', []))}")
            else:
                print(f"  ❌ Not found or invalid result: {type(result)}")
        
        # Test condition listing
        conditions = authi.model.list_conditions()
        print(f"\nAvailable conditions: {len(conditions)}")
        for condition in conditions[:10]:  # Show first 10
            print(f"  - {condition}")
        if len(conditions) > 10:
            print(f"  ... and {len(conditions) - 10} more")
        
        print("\n✅ Authi Interface test completed")
        
    except Exception as e:
        print(f"❌ Authi Interface test failed: {e}")

def test_pdf_generator():
    """Test PDF generator"""
    print("\nTesting PDF Generator...")
    
    try:
        generator = PDFGenerator()
        
        # Create mock session data
        mock_session_data = {
            'session_id': 'test-session-123',
            'original_note': 'Patient presents with fatigue, weight loss, and hyperpigmentation. Laboratory results show low cortisol levels and elevated ACTH. Diagnosis: Addison\'s disease.',
            'analysis_result': {
                'conditions': [
                    {
                        'condition': "addison's disease",
                        'confidence': 0.85,
                        'method': 'hybrid'
                    }
                ]
            },
            'confirmed_condition': "addison's disease",
            'selected_icd_codes': ['E27.1'],
            'condition_data': {
                'condition_name': "Addison's Disease",
                'icd_codes': ['E27.1'],
                'diagnostic_basket': {
                    'items': [
                        {
                            'description': 'U & E only',
                            'code': '4171',
                            'coverage_count': 1
                        },
                        {
                            'description': 'Creatinine',
                            'code': '4032 or 4221 or 4223',
                            'coverage_count': 1
                        }
                    ]
                },
                'ongoing_management_basket': {
                    'items': [
                        {
                            'description': 'U & E only',
                            'code': '4171',
                            'coverage_count': 3,
                            'specialist_coverage': 1
                        }
                    ]
                }
            },
            'selected_treatments': {
                'diagnostic': [
                    {
                        'description': 'U & E only',
                        'code': '4171',
                        'coverage_count': 1,
                        'quantity': 1
                    }
                ],
                'ongoing': [
                    {
                        'description': 'U & E only',
                        'code': '4171',
                        'coverage_count': 3,
                        'specialist_coverage': 1,
                        'quantity': 1
                    }
                ]
            },
            'evidence_files': {
                'diagnostic-U & E only': {
                    'filename': 'test_lab_results.pdf',
                    'upload_time': '2024-01-01T12:00:00Z'
                }
            }
        }
        
        # Generate PDF
        pdf_path = generator.generate_claim_pdf(mock_session_data)
        print(f"✅ PDF generated successfully: {pdf_path}")
        
        # Check if file exists
        if os.path.exists(pdf_path):
            file_size = os.path.getsize(pdf_path)
            print(f"  File size: {file_size} bytes")
        else:
            print("❌ PDF file not found")
        
        print("\n✅ PDF Generator test completed")
        
    except Exception as e:
        print(f"❌ PDF Generator test failed: {e}")

def main():
    """Run all tests"""
    print("🧪 SaluLink Application Test Suite")
    print("=" * 50)
    
    # Test ClinicalBERT
    test_clinical_bert()
    
    # Test Authi Interface
    test_authi_interface()
    
    # Test PDF Generator
    test_pdf_generator()
    
    print("\n" + "=" * 50)
    print("🎉 All tests completed!")
    print("\nTo start the full application, run:")
    print("  ./start.sh")
    print("\nOr manually:")
    print("  python3 app.py  # Backend")
    print("  npm start       # Frontend")

if __name__ == "__main__":
    main()
