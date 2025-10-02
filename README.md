# SaluLink Specialist Aid Documentation App

A comprehensive application designed to assist medical specialists and their assistant teams in accurately documenting endocrine and metabolic disorder cases for Prescribed Minimum Benefit (PMB) compliance.

## Features

### 🔍 Clinical Note Analysis

- **ClinicalBERT Integration**: Advanced AI analysis of clinical notes
- **Condition Detection**: Identifies 5 specific endocrine and metabolic conditions:
  - Addison's disease
  - Diabetes insipidus
  - Diabetes mellitus type 1
  - Diabetes mellitus type 2
  - Hypothyroidism
- **Confidence Scoring**: Provides confidence levels for detected conditions
- **Rule-based Fallback**: Ensures reliable detection even without model access

### 🏥 PMB Compliance Mapping

- **Authi 1.0 Integration**: Links conditions to ICD-10 codes and treatment baskets
- **ICD-10 Code Selection**: Comprehensive code mapping with descriptions
- **Treatment Baskets**:
  - Diagnostic basket for initial assessment
  - Ongoing management basket for long-term care
- **Coverage Information**: Details on procedure coverage and specialist requirements

### 📄 Evidence Management

- **File Upload**: Support for multiple file formats (PDF, JPG, PNG, DOC, DOCX)
- **Treatment-specific Evidence**: Link evidence files to specific treatments
- **File Validation**: Size and format validation
- **Progress Tracking**: Visual progress indicators for evidence collection

### 📋 PDF Generation

- **PMB-compliant Documents**: Structured claim documents
- **Comprehensive Content**: Includes all required sections for PMB compliance
- **Professional Formatting**: Clean, medical-standard document layout
- **Download & Preview**: Easy access to generated documents

## Technology Stack

### Backend

- **Flask**: Python web framework
- **ClinicalBERT**: Medical text analysis
- **Authi 1.0**: PMB compliance mapping
- **ReportLab**: PDF generation
- **Pandas**: Data processing

### Frontend

- **React**: Modern UI framework
- **Tailwind CSS**: Utility-first styling
- **Lucide React**: Icon library
- **React Dropzone**: File upload handling
- **Axios**: HTTP client

## Installation

### Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn

### Backend Setup

```bash
# Install Python dependencies
pip install -r requirements.txt

# Run the Flask application
python app.py
```

### Frontend Setup

```bash
# Install Node.js dependencies
npm install

# Start the development server
npm start
```

## Usage

### 1. Clinical Note Analysis

1. Paste or type your clinical note in the text area
2. Click "Analyse Note" to process with ClinicalBERT
3. Review detected conditions and confidence scores

### 2. Condition Confirmation

1. Select the appropriate condition from detected results
2. Choose relevant ICD-10 codes
3. Confirm your selection

### 3. Treatment Selection

1. Review diagnostic and ongoing management baskets
2. Select appropriate treatments
3. Specify quantities for each treatment
4. Continue to evidence upload

### 4. Evidence Upload

1. Upload supporting evidence for each selected treatment
2. Supported formats: PDF, JPG, PNG, DOC, DOCX
3. Maximum file size: 16MB per file
4. Track upload progress

### 5. PDF Generation

1. Generate the PMB-compliant claim document
2. Preview the document
3. Download for submission

## API Endpoints

### Core Endpoints

- `POST /api/analyze-note` - Analyze clinical note
- `POST /api/confirm-condition` - Confirm condition and ICD codes
- `POST /api/select-treatments` - Select treatments from baskets
- `POST /api/upload-evidence` - Upload evidence files
- `POST /api/generate-pdf` - Generate PDF document
- `GET /api/download-pdf/<filename>` - Download generated PDF

### Utility Endpoints

- `GET /api/health` - Health check
- `GET /api/conditions` - List available conditions
- `GET /api/session/<session_id>` - Get session data

## Data Models

### Condition Detection

```json
{
  "condition": "addison's disease",
  "confidence": 0.85,
  "method": "hybrid",
  "matched_keywords": ["addison", "adrenal insufficiency"]
}
```

### Treatment Selection

```json
{
  "description": "U & E only",
  "code": "4171",
  "coverage_count": 1,
  "specialist_coverage": null,
  "quantity": 1
}
```

## Configuration

### Environment Variables

- `SECRET_KEY`: Flask secret key
- `REACT_APP_API_URL`: API base URL for frontend

### File Upload Settings

- Maximum file size: 16MB
- Allowed formats: PDF, JPG, PNG, DOC, DOCX
- Upload directory: `uploads/`

## PMB Compliance

This application assists with PMB compliance for the following conditions:

- **Addison's Disease** (E27.1)
- **Diabetes Insipidus** (E23.2, N25.1)
- **Diabetes Mellitus Type 1** (E10.x, E12.x, E13.x, E14.x, O24.x)
- **Diabetes Mellitus Type 2** (E11.x, E12.x, O24.x)
- **Hypothyroidism** (E01.x, E02, E03.x, E89.0)

## Important Notes

### Medical Disclaimer

- This system does not submit requests directly to medical aids
- Serves as a documentation and compliance aid for specialists
- All information should be verified by qualified medical professionals
- The specialist is responsible for the accuracy of all information

### Data Privacy

- Clinical notes are processed locally
- No patient data is stored permanently
- Session data is cleared after PDF generation
- All uploads are temporary and removed after processing

## Development

### Project Structure

```
salulink/
├── app.py                 # Main Flask application
├── clinical_bert_processor.py  # ClinicalBERT integration
├── authi_interface.py     # Authi 1.0 interface
├── pdf_generator.py       # PDF generation
├── requirements.txt       # Python dependencies
├── src/                  # React frontend
│   ├── components/       # React components
│   ├── services/         # API services
│   └── App.js           # Main app component
└── README.md            # This file
```

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:

- Create an issue in the repository
- Contact the development team
- Check the documentation

## Version History

- **v1.0.0** - Initial release with core functionality
  - ClinicalBERT integration
  - Authi 1.0 PMB mapping
  - PDF generation
  - Evidence upload
  - React frontend
