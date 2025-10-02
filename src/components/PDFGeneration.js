import React, { useState } from 'react';
import { FileDown, CheckCircle, RotateCcw, Eye, Download } from 'lucide-react';

const PDFGeneration = ({ sessionData, onReset }) => {
  const [isDownloading, setIsDownloading] = useState(false);

  const handleDownload = async () => {
    setIsDownloading(true);
    try {
      // In a real app, this would download the generated PDF
      // For now, we'll simulate the download
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      // Create a mock download
      const link = document.createElement('a');
      link.href = '#';
      link.download = 'PMB_Claim_Document.pdf';
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    } catch (error) {
      console.error('Download failed:', error);
    } finally {
      setIsDownloading(false);
    }
  };

  const handlePreview = () => {
    // In a real app, this would open a PDF preview
    window.open('#', '_blank');
  };

  const getSummaryData = () => {
    if (!sessionData) return null;

    const analysisResult = sessionData.analysis_result || {};
    const conditionData = sessionData.condition_data || {};
    const selectedTreatments = sessionData.selected_treatments || {};
    const evidenceFiles = sessionData.evidence_files || {};

    return {
      originalNote: sessionData.original_note || '',
      detectedConditions: analysisResult.conditions || [],
      confirmedCondition: sessionData.confirmed_condition || '',
      selectedIcdCodes: sessionData.selected_icd_codes || [],
      diagnosticTreatments: selectedTreatments.diagnostic || [],
      ongoingTreatments: selectedTreatments.ongoing || [],
      evidenceCount: Object.keys(evidenceFiles).length,
      totalTreatments: (selectedTreatments.diagnostic || []).length + (selectedTreatments.ongoing || []).length
    };
  };

  const summaryData = getSummaryData();

  return (
    <div className="space-y-6">
      {/* Success Header */}
      <div className="text-center">
        <div className="w-20 h-20 bg-gradient-to-br from-green-500 to-blue-500 rounded-full flex items-center justify-center mx-auto mb-6 animate-float">
          <CheckCircle className="w-10 h-10 text-white" />
        </div>
        <h1 className="text-4xl font-bold text-gray-900 mb-4">PDF Generated Successfully!</h1>
        <p className="text-xl text-gray-600 max-w-2xl mx-auto">
          Your PMB-compliant claim document has been generated and is ready for download.
        </p>
      </div>

      {/* Summary Card */}
      {summaryData && (
        <div className="card max-w-4xl mx-auto bg-green-50 border-green-200">
          <h3 className="text-lg font-semibold text-green-900 mb-4">Document Summary</h3>
          <div className="grid md:grid-cols-2 gap-6">
            <div>
              <h4 className="font-medium text-green-800 mb-2">Case Information</h4>
              <ul className="space-y-1 text-sm text-green-700">
                <li>• Condition: {summaryData.confirmedCondition}</li>
                <li>• ICD Codes: {summaryData.selectedIcdCodes.length} selected</li>
                <li>• Total Treatments: {summaryData.totalTreatments}</li>
                <li>• Evidence Files: {summaryData.evidenceCount} uploaded</li>
              </ul>
            </div>
            <div>
              <h4 className="font-medium text-green-800 mb-2">Treatment Breakdown</h4>
              <ul className="space-y-1 text-sm text-green-700">
                <li>• Diagnostic: {summaryData.diagnosticTreatments.length} treatments</li>
                <li>• Ongoing Management: {summaryData.ongoingTreatments.length} treatments</li>
                <li>• Session ID: {sessionData.session_id}</li>
                <li>• Generated: {new Date().toLocaleString()}</li>
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* Action Buttons */}
      <div className="flex justify-center space-x-4">
        <button
          onClick={handlePreview}
          className="btn-secondary flex items-center space-x-2 px-6 py-3"
        >
          <Eye className="w-5 h-5" />
          <span>Preview PDF</span>
        </button>
        
        <button
          onClick={handleDownload}
          disabled={isDownloading}
          className="btn-primary flex items-center space-x-2 px-6 py-3 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isDownloading ? (
            <>
              <div className="spinner" />
              <span>Downloading...</span>
            </>
          ) : (
            <>
              <Download className="w-5 h-5" />
              <span>Download PDF</span>
            </>
          )}
        </button>
      </div>

      {/* Document Details */}
      <div className="card max-w-4xl mx-auto">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Document Contents</h3>
        <div className="space-y-4">
          <div className="flex items-start space-x-3">
            <CheckCircle className="w-5 h-5 text-green-500 mt-0.5" />
            <div>
              <h4 className="font-medium text-gray-900">Original Clinical Note</h4>
              <p className="text-sm text-gray-600">Complete clinical note as provided by the specialist</p>
            </div>
          </div>
          
          <div className="flex items-start space-x-3">
            <CheckCircle className="w-5 h-5 text-green-500 mt-0.5" />
            <div>
              <h4 className="font-medium text-gray-900">Condition Analysis</h4>
              <p className="text-sm text-gray-600">AI-detected conditions with confidence scores and methodology</p>
            </div>
          </div>
          
          <div className="flex items-start space-x-3">
            <CheckCircle className="w-5 h-5 text-green-500 mt-0.5" />
            <div>
              <h4 className="font-medium text-gray-900">ICD-10 Codes</h4>
              <p className="text-sm text-gray-600">Selected ICD-10 codes with descriptions for billing</p>
            </div>
          </div>
          
          <div className="flex items-start space-x-3">
            <CheckCircle className="w-5 h-5 text-green-500 mt-0.5" />
            <div>
              <h4 className="font-medium text-gray-900">PMB Treatment Baskets</h4>
              <p className="text-sm text-gray-600">Diagnostic and ongoing management treatments with codes and coverage</p>
            </div>
          </div>
          
          <div className="flex items-start space-x-3">
            <CheckCircle className="w-5 h-5 text-green-500 mt-0.5" />
            <div>
              <h4 className="font-medium text-gray-900">Supporting Evidence</h4>
              <p className="text-sm text-gray-600">Uploaded evidence files and documentation</p>
            </div>
          </div>
          
          <div className="flex items-start space-x-3">
            <CheckCircle className="w-5 h-5 text-green-500 mt-0.5" />
            <div>
              <h4 className="font-medium text-gray-900">PMB Compliance Statement</h4>
              <p className="text-sm text-gray-600">Compliance verification and specialist signature section</p>
            </div>
          </div>
        </div>
      </div>

      {/* Next Steps */}
      <div className="card max-w-4xl mx-auto bg-blue-50 border-blue-200">
        <h3 className="text-lg font-semibold text-blue-900 mb-4">Next Steps</h3>
        <ol className="space-y-3 text-sm text-blue-800">
          <li className="flex items-start space-x-3">
            <span className="w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center text-xs font-bold">1</span>
            <span>Review the generated PDF document for accuracy</span>
          </li>
          <li className="flex items-start space-x-3">
            <span className="w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center text-xs font-bold">2</span>
            <span>Add any additional patient information or notes as needed</span>
          </li>
          <li className="flex items-start space-x-3">
            <span className="w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center text-xs font-bold">3</span>
            <span>Sign the document and submit to your medical scheme</span>
          </li>
          <li className="flex items-start space-x-3">
            <span className="w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center text-xs font-bold">4</span>
            <span>Keep a copy for your records</span>
          </li>
        </ol>
      </div>

      {/* Disclaimer */}
      <div className="card max-w-4xl mx-auto bg-yellow-50 border-yellow-200">
        <h3 className="text-lg font-semibold text-yellow-900 mb-4">Important Reminders</h3>
        <ul className="space-y-2 text-sm text-yellow-800">
          <li>• This document is generated for PMB compliance assistance only</li>
          <li>• All information should be verified by qualified medical professionals</li>
          <li>• The specialist is responsible for the accuracy of all information</li>
          <li>• This system does not submit claims directly to medical schemes</li>
          <li>• Keep all original documentation for audit purposes</li>
        </ul>
      </div>

      {/* New Case Button */}
      <div className="flex justify-center">
        <button
          onClick={onReset}
          className="btn-secondary flex items-center space-x-2 px-8 py-3 text-lg"
        >
          <RotateCcw className="w-5 h-5" />
          <span>Start New Case</span>
        </button>
      </div>
    </div>
  );
};

export default PDFGeneration;
