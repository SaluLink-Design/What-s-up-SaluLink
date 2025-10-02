import React from 'react';
import { RotateCcw, Download, FileText } from 'lucide-react';

const Header = ({ currentStep, sessionData, onReset }) => {
  const getStepTitle = () => {
    switch (currentStep) {
      case 'analysis':
        return 'Clinical Note Analysis';
      case 'confirmation':
        return 'Condition Confirmation';
      case 'treatment':
        return 'Treatment Selection';
      case 'evidence':
        return 'Evidence Upload';
      case 'complete':
        return 'PDF Generation Complete';
      default:
        return 'SaluLink Specialist Aid';
    }
  };

  const getStepDescription = () => {
    switch (currentStep) {
      case 'analysis':
        return 'Paste or type your clinical note to begin analysis';
      case 'confirmation':
        return 'Review detected conditions and select appropriate ICD codes';
      case 'treatment':
        return 'Select treatments from diagnostic and ongoing management baskets';
      case 'evidence':
        return 'Upload supporting evidence for selected treatments';
      case 'complete':
        return 'Your PMB-compliant claim document is ready';
      default:
        return 'Documentation aid for PMB compliance';
    }
  };

  const handleDownloadPDF = async () => {
    if (sessionData?.pdf_path) {
      try {
        // In a real app, this would download the generated PDF
        window.open(`/api/download-pdf/${sessionData.pdf_path}`, '_blank');
      } catch (error) {
        console.error('Download failed:', error);
      }
    }
  };

  return (
    <header className="bg-white border-b border-gray-200 px-6 py-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          {/* Logo */}
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 bg-gradient-to-br from-primary-500 to-accent-500 rounded-lg flex items-center justify-center">
              <FileText className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-gray-900">SaluLink</h1>
              <p className="text-sm text-gray-500">Specialist Aid Documentation</p>
            </div>
          </div>
        </div>

        <div className="flex items-center space-x-4">
          {/* Step Info */}
          <div className="text-right">
            <h2 className="text-lg font-semibold text-gray-900">{getStepTitle()}</h2>
            <p className="text-sm text-gray-600">{getStepDescription()}</p>
          </div>

          {/* Action Buttons */}
          <div className="flex items-center space-x-2">
            {currentStep === 'complete' && sessionData?.pdf_path && (
              <button
                onClick={handleDownloadPDF}
                className="btn-primary flex items-center space-x-2"
              >
                <Download className="w-4 h-4" />
                <span>Download PDF</span>
              </button>
            )}
            
            <button
              onClick={onReset}
              className="btn-secondary flex items-center space-x-2"
            >
              <RotateCcw className="w-4 h-4" />
              <span>New Case</span>
            </button>
          </div>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="mt-4">
        <div className="flex items-center space-x-2">
          <div className="flex-1 bg-gray-200 rounded-full h-2">
            <div 
              className="bg-gradient-to-r from-primary-500 to-accent-500 h-2 rounded-full transition-all duration-500"
              style={{ 
                width: `${((['analysis', 'confirmation', 'treatment', 'evidence', 'complete'].indexOf(currentStep) + 1) / 5) * 100}%` 
              }}
            />
          </div>
          <span className="text-sm text-gray-600 font-medium">
            {['analysis', 'confirmation', 'treatment', 'evidence', 'complete'].indexOf(currentStep) + 1}/5
          </span>
        </div>
      </div>
    </header>
  );
};

export default Header;
