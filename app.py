"""
SaluLink Specialist Aid Documentation App
Main Flask application for PMB compliance documentation
"""

import os
import json
import logging
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import tempfile
import uuid
from datetime import datetime

# Import our custom modules
from clinical_bert_processor import ClinicalBERTProcessor
from authi_interface import AuthiInterface
from pdf_generator import PDFGenerator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')

# Create upload directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize processors
clinical_bert = ClinicalBERTProcessor()
authi_interface = AuthiInterface()
pdf_generator = PDFGenerator()

# In-memory storage for session data (in production, use Redis or database)
sessions = {}

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

@app.route('/api/analyze-note', methods=['POST'])
def analyze_note():
    """Analyze clinical note using ClinicalBERT"""
    try:
        data = request.get_json()
        if not data or 'note' not in data:
            return jsonify({'error': 'Note text is required'}), 400
        
        note_text = data['note']
        if not note_text.strip():
            return jsonify({'error': 'Note text cannot be empty'}), 400
        
        # Create session
        session_id = str(uuid.uuid4())
        sessions[session_id] = {
            'original_note': note_text,
            'timestamp': datetime.now().isoformat(),
            'status': 'analyzing'
        }
        
        # Analyze note with ClinicalBERT
        analysis_result = clinical_bert.analyze_note(note_text)
        
        # Update session
        sessions[session_id].update({
            'analysis_result': analysis_result,
            'status': 'condition_detected' if analysis_result['conditions'] else 'no_condition_detected'
        })
        
        return jsonify({
            'session_id': session_id,
            'analysis_result': analysis_result,
            'status': 'success'
        })
        
    except Exception as e:
        logger.error(f"Error analyzing note: {e}")
        return jsonify({'error': 'Failed to analyze note'}), 500

@app.route('/api/confirm-condition', methods=['POST'])
def confirm_condition():
    """Confirm condition and get ICD codes and treatment baskets"""
    try:
        data = request.get_json()
        if not data or 'session_id' not in data or 'condition' not in data:
            return jsonify({'error': 'Session ID and condition are required'}), 400
        
        session_id = data['session_id']
        condition = data['condition']
        selected_icd_codes = data.get('selected_icd_codes', [])
        
        if session_id not in sessions:
            return jsonify({'error': 'Invalid session ID'}), 404
        
        # Get condition details from Authi
        condition_data = authi_interface.model.query_condition(condition)
        if not condition_data:
            return jsonify({'error': f'Condition "{condition}" not found'}), 404
        
        # Update session
        sessions[session_id].update({
            'confirmed_condition': condition,
            'selected_icd_codes': selected_icd_codes,
            'condition_data': condition_data,
            'status': 'condition_confirmed'
        })
        
        return jsonify({
            'condition_data': condition_data,
            'status': 'success'
        })
        
    except Exception as e:
        logger.error(f"Error confirming condition: {e}")
        return jsonify({'error': 'Failed to confirm condition'}), 500

@app.route('/api/select-treatments', methods=['POST'])
def select_treatments():
    """Select treatments from diagnostic and ongoing management baskets"""
    try:
        data = request.get_json()
        if not data or 'session_id' not in data:
            return jsonify({'error': 'Session ID is required'}), 400
        
        session_id = data['session_id']
        selected_treatments = data.get('selected_treatments', {})
        
        if session_id not in sessions:
            return jsonify({'error': 'Invalid session ID'}), 404
        
        # Update session
        sessions[session_id].update({
            'selected_treatments': selected_treatments,
            'status': 'treatments_selected'
        })
        
        return jsonify({
            'status': 'success',
            'message': 'Treatments selected successfully'
        })
        
    except Exception as e:
        logger.error(f"Error selecting treatments: {e}")
        return jsonify({'error': 'Failed to select treatments'}), 500

@app.route('/api/upload-evidence', methods=['POST'])
def upload_evidence():
    """Upload evidence files for treatments"""
    try:
        session_id = request.form.get('session_id')
        treatment_id = request.form.get('treatment_id')
        
        if not session_id or not treatment_id:
            return jsonify({'error': 'Session ID and treatment ID are required'}), 400
        
        if session_id not in sessions:
            return jsonify({'error': 'Invalid session ID'}), 404
        
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if file:
            filename = secure_filename(file.filename)
            # Add timestamp to avoid conflicts
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{timestamp}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Update session with file info
            if 'evidence_files' not in sessions[session_id]:
                sessions[session_id]['evidence_files'] = {}
            
            sessions[session_id]['evidence_files'][treatment_id] = {
                'filename': filename,
                'filepath': filepath,
                'upload_time': datetime.now().isoformat()
            }
            
            return jsonify({
                'status': 'success',
                'filename': filename,
                'message': 'File uploaded successfully'
            })
        
    except Exception as e:
        logger.error(f"Error uploading evidence: {e}")
        return jsonify({'error': 'Failed to upload evidence'}), 500

@app.route('/api/generate-pdf', methods=['POST'])
def generate_pdf():
    """Generate PDF claim document"""
    try:
        data = request.get_json()
        if not data or 'session_id' not in data:
            return jsonify({'error': 'Session ID is required'}), 400
        
        session_id = data['session_id']
        
        if session_id not in sessions:
            return jsonify({'error': 'Invalid session ID'}), 404
        
        session_data = sessions[session_id]
        
        # Generate PDF
        pdf_path = pdf_generator.generate_claim_pdf(session_data)
        
        return jsonify({
            'status': 'success',
            'pdf_path': pdf_path,
            'message': 'PDF generated successfully'
        })
        
    except Exception as e:
        logger.error(f"Error generating PDF: {e}")
        return jsonify({'error': 'Failed to generate PDF'}), 500

@app.route('/api/download-pdf/<path:filename>', methods=['GET'])
def download_pdf(filename):
    """Download generated PDF"""
    try:
        pdf_path = os.path.join('generated_pdfs', filename)
        if os.path.exists(pdf_path):
            return send_file(pdf_path, as_attachment=True)
        else:
            return jsonify({'error': 'PDF not found'}), 404
    except Exception as e:
        logger.error(f"Error downloading PDF: {e}")
        return jsonify({'error': 'Failed to download PDF'}), 500

@app.route('/api/session/<session_id>', methods=['GET'])
def get_session(session_id):
    """Get session data"""
    if session_id not in sessions:
        return jsonify({'error': 'Session not found'}), 404
    
    return jsonify({
        'session_id': session_id,
        'data': sessions[session_id]
    })

@app.route('/api/conditions', methods=['GET'])
def get_conditions():
    """Get list of available conditions"""
    try:
        conditions = authi_interface.model.list_conditions()
        return jsonify({
            'conditions': conditions,
            'status': 'success'
        })
    except Exception as e:
        logger.error(f"Error getting conditions: {e}")
        return jsonify({'error': 'Failed to get conditions'}), 500

@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large'}), 413

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('generated_pdfs', exist_ok=True)
    
    # Run the app
    app.run(debug=True, host='0.0.0.0', port=5000)
