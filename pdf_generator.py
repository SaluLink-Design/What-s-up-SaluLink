"""
PDF Generator for SaluLink
Generates PMB-compliant claim documents
"""

import os
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import black, blue, darkblue, grey
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.platypus import Image as RLImage
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

class PDFGenerator:
    """Generates PMB-compliant claim documents"""
    
    def __init__(self):
        """Initialize PDF generator"""
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
        
        # Create output directory
        os.makedirs('generated_pdfs', exist_ok=True)
    
    def setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=18,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=darkblue
        ))
        
        # Heading style
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=12,
            spaceBefore=12,
            textColor=darkblue
        ))
        
        # Subheading style
        self.styles.add(ParagraphStyle(
            name='CustomSubHeading',
            parent=self.styles['Heading3'],
            fontSize=12,
            spaceAfter=8,
            spaceBefore=8,
            textColor=blue
        ))
        
        # Body text style
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            alignment=TA_JUSTIFY
        ))
        
        # Code style
        if 'Code' not in self.styles.byName:
            self.styles.add(ParagraphStyle(
                name='Code',
                parent=self.styles['Normal'],
                fontSize=9,
                fontName='Courier',
                textColor=black,
                backColor=grey,
                borderWidth=1,
                borderColor=black,
                leftIndent=20,
                rightIndent=20
            ))
    
    def generate_claim_pdf(self, session_data: Dict) -> str:
        """Generate a complete PMB claim document"""
        try:
            # Generate filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"PMB_Claim_{timestamp}.pdf"
            filepath = os.path.join('generated_pdfs', filename)
            
            # Create PDF document
            doc = SimpleDocTemplate(
                filepath,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            # Build content
            story = []
            
            # Header
            story.extend(self._build_header(session_data))
            
            # Patient Information
            story.extend(self._build_patient_info(session_data))
            
            # Clinical Note
            story.extend(self._build_clinical_note(session_data))
            
            # Condition Analysis
            story.extend(self._build_condition_analysis(session_data))
            
            # ICD Codes
            story.extend(self._build_icd_codes(session_data))
            
            # Treatment Baskets
            story.extend(self._build_treatment_baskets(session_data))
            
            # Evidence Documentation
            story.extend(self._build_evidence_documentation(session_data))
            
            # Footer
            story.extend(self._build_footer(session_data))
            
            # Build PDF
            doc.build(story)
            
            logger.info(f"PDF generated successfully: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error generating PDF: {e}")
            raise
    
    def _build_header(self, session_data: Dict) -> List:
        """Build PDF header"""
        story = []
        
        # Title
        story.append(Paragraph("SaluLink Specialist Aid Documentation", self.styles['CustomTitle']))
        story.append(Paragraph("PMB Compliance Claim Document", self.styles['CustomHeading']))
        story.append(Spacer(1, 20))
        
        # Document info
        doc_info = [
            ['Document Type:', 'PMB Claim'],
            ['Generated:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
            ['Session ID:', session_data.get('session_id', 'N/A')],
            ['Status:', 'PMB Compliant']
        ]
        
        doc_table = Table(doc_info, colWidths=[2*inch, 3*inch])
        doc_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        story.append(doc_table)
        story.append(Spacer(1, 20))
        
        return story
    
    def _build_patient_info(self, session_data: Dict) -> List:
        """Build patient information section"""
        story = []
        
        story.append(Paragraph("Patient Information", self.styles['CustomHeading']))
        
        # Placeholder patient info (in real app, this would come from user input)
        patient_info = [
            ['Patient ID:', 'To be filled by specialist'],
            ['Date of Birth:', 'To be filled by specialist'],
            ['Medical Scheme:', 'To be filled by specialist'],
            ['Scheme Number:', 'To be filled by specialist']
        ]
        
        patient_table = Table(patient_info, colWidths=[2*inch, 3*inch])
        patient_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, black)
        ]))
        
        story.append(patient_table)
        story.append(Spacer(1, 20))
        
        return story
    
    def _build_clinical_note(self, session_data: Dict) -> List:
        """Build clinical note section"""
        story = []
        
        story.append(Paragraph("Original Clinical Note", self.styles['CustomHeading']))
        
        original_note = session_data.get('original_note', 'No note provided')
        story.append(Paragraph(original_note, self.styles['Code']))
        story.append(Spacer(1, 20))
        
        return story
    
    def _build_condition_analysis(self, session_data: Dict) -> List:
        """Build condition analysis section"""
        story = []
        
        story.append(Paragraph("Condition Analysis", self.styles['CustomHeading']))
        
        analysis_result = session_data.get('analysis_result', {})
        conditions = analysis_result.get('conditions', [])
        
        if conditions:
            story.append(Paragraph("Detected Conditions:", self.styles['CustomSubHeading']))
            
            for i, condition in enumerate(conditions, 1):
                condition_text = f"{i}. {condition['condition'].title()}"
                confidence = condition['confidence']
                method = condition.get('method', 'unknown')
                
                story.append(Paragraph(condition_text, self.styles['CustomBody']))
                story.append(Paragraph(f"   Confidence: {confidence:.2f} | Method: {method}", self.styles['CustomBody']))
                
                if 'matched_keywords' in condition:
                    keywords = ', '.join(condition['matched_keywords'])
                    story.append(Paragraph(f"   Keywords: {keywords}", self.styles['CustomBody']))
                
                story.append(Spacer(1, 6))
        else:
            story.append(Paragraph("No conditions detected in the clinical note.", self.styles['CustomBody']))
        
        story.append(Spacer(1, 20))
        return story
    
    def _build_icd_codes(self, session_data: Dict) -> List:
        """Build ICD codes section"""
        story = []
        
        story.append(Paragraph("ICD-10 Codes", self.styles['CustomHeading']))
        
        condition_data = session_data.get('condition_data', {})
        selected_icd_codes = session_data.get('selected_icd_codes', [])
        
        if condition_data and 'icd_codes' in condition_data:
            story.append(Paragraph("Available ICD-10 Codes:", self.styles['CustomSubHeading']))
            
            # Create table for ICD codes
            icd_data = [['ICD Code', 'Description', 'Selected']]
            
            for icd_code in condition_data['icd_codes']:
                # Get description from the conditions CSV data
                description = self._get_icd_description(icd_code)
                selected = "✓" if icd_code in selected_icd_codes else ""
                icd_data.append([icd_code, description, selected])
            
            icd_table = Table(icd_data, colWidths=[1.5*inch, 3*inch, 0.8*inch])
            icd_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, black)
            ]))
            
            story.append(icd_table)
        else:
            story.append(Paragraph("No ICD codes available for the selected condition.", self.styles['CustomBody']))
        
        story.append(Spacer(1, 20))
        return story
    
    def _build_treatment_baskets(self, session_data: Dict) -> List:
        """Build treatment baskets section"""
        story = []
        
        story.append(Paragraph("PMB Treatment Baskets", self.styles['CustomHeading']))
        
        condition_data = session_data.get('condition_data', {})
        selected_treatments = session_data.get('selected_treatments', {})
        
        if not condition_data:
            story.append(Paragraph("No treatment data available.", self.styles['CustomBody']))
            story.append(Spacer(1, 20))
            return story
        
        # Diagnostic Basket
        if 'diagnostic_basket' in condition_data:
            story.append(Paragraph("Diagnostic Basket", self.styles['CustomSubHeading']))
            story.extend(self._build_treatment_table(
                condition_data['diagnostic_basket']['items'],
                selected_treatments.get('diagnostic', [])
            ))
        
        # Ongoing Management Basket
        if 'ongoing_management_basket' in condition_data:
            story.append(Paragraph("Ongoing Management Basket", self.styles['CustomSubHeading']))
            story.extend(self._build_treatment_table(
                condition_data['ongoing_management_basket']['items'],
                selected_treatments.get('ongoing', [])
            ))
        
        story.append(Spacer(1, 20))
        return story
    
    def _build_treatment_table(self, items: List[Dict], selected_items: List[str]) -> List:
        """Build treatment items table"""
        story = []
        
        if not items:
            story.append(Paragraph("No treatment items available.", self.styles['CustomBody']))
            return story
        
        # Create table data
        table_data = [['Description', 'Code', 'Coverage', 'Selected', 'Evidence']]
        
        for item in items:
            description = item.get('description', 'N/A')
            code = item.get('code', 'N/A')
            coverage = item.get('coverage_count', 0)
            specialist_coverage = item.get('specialist_coverage')
            
            coverage_text = str(coverage)
            if specialist_coverage is not None:
                coverage_text += f" (Spec: {specialist_coverage})"
            
            # Check if selected
            is_selected = "✓" if description in selected_items else ""
            
            # Check for evidence
            has_evidence = "✓" if description in selected_items else ""
            
            table_data.append([description, code, coverage_text, is_selected, has_evidence])
        
        # Create table
        treatment_table = Table(table_data, colWidths=[2.5*inch, 1*inch, 1*inch, 0.8*inch, 0.8*inch])
        treatment_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('GRID', (0, 0), (-1, -1), 1, black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ]))
        
        story.append(treatment_table)
        story.append(Spacer(1, 12))
        
        return story
    
    def _build_evidence_documentation(self, session_data: Dict) -> List:
        """Build evidence documentation section"""
        story = []
        
        story.append(Paragraph("Supporting Evidence", self.styles['CustomHeading']))
        
        evidence_files = session_data.get('evidence_files', {})
        
        if evidence_files:
            story.append(Paragraph("Uploaded Evidence Files:", self.styles['CustomSubHeading']))
            
            for treatment_id, file_info in evidence_files.items():
                filename = file_info.get('filename', 'Unknown')
                upload_time = file_info.get('upload_time', 'Unknown')
                
                story.append(Paragraph(f"• {filename}", self.styles['CustomBody']))
                story.append(Paragraph(f"  Uploaded: {upload_time}", self.styles['CustomBody']))
                story.append(Spacer(1, 6))
        else:
            story.append(Paragraph("No evidence files uploaded.", self.styles['CustomBody']))
        
        story.append(Spacer(1, 20))
        return story
    
    def _build_footer(self, session_data: Dict) -> List:
        """Build PDF footer"""
        story = []
        
        story.append(Spacer(1, 30))
        story.append(Paragraph("PMB Compliance Statement", self.styles['CustomSubHeading']))
        
        compliance_text = """
        This document has been generated using SaluLink Specialist Aid Documentation App 
        to assist with PMB compliance. All treatments listed are condition-specific and 
        based on the Prescribed Minimum Benefits guidelines for endocrine and metabolic disorders.
        
        The specialist is responsible for verifying the accuracy of all information and 
        ensuring that all treatments are medically necessary and appropriate for the patient.
        
        This system does not submit requests directly to medical aids - it serves as a 
        documentation and compliance aid for specialists.
        """
        
        story.append(Paragraph(compliance_text, self.styles['CustomBody']))
        story.append(Spacer(1, 20))
        
        # Signature section
        signature_data = [
            ['Specialist Signature:', '_________________________'],
            ['Date:', '_________________________'],
            ['Practice Number:', '_________________________']
        ]
        
        signature_table = Table(signature_data, colWidths=[2*inch, 3*inch])
        signature_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ]))
        
        story.append(signature_table)
        
        return story
    
    def _get_icd_description(self, icd_code: str) -> str:
        """Get ICD code description (placeholder - in real app, use proper ICD database)"""
        # This is a simplified mapping - in production, use a proper ICD-10 database
        icd_descriptions = {
            'E27.1': 'Primary adrenocortical insufficiency',
            'E23.2': 'Diabetes insipidus',
            'N25.1': 'Nephrogenic diabetes insipidus',
            'E10.0': 'Insulin-dependent diabetes mellitus with coma',
            'E10.1': 'Insulin-dependent diabetes mellitus with ketoacidosis',
            'E11.0': 'Non-insulin-dependent diabetes mellitus with coma',
            'E11.1': 'Non-insulin-dependent diabetes mellitus with ketoacidosis',
            'E03.0': 'Congenital hypothyroidism with diffuse goitre',
            'E03.1': 'Congenital hypothyroidism without goitre',
            'E03.9': 'Hypothyroidism, unspecified'
        }
        
        return icd_descriptions.get(icd_code, f'ICD-10 Code: {icd_code}')
