import React, { useState, useEffect } from 'react';
import { ToastContainer, toast } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';

import Sidebar from './components/Sidebar';
import Header from './components/Header';
import NoteAnalysis from './components/NoteAnalysis';
import ConditionConfirmation from './components/ConditionConfirmation';
import TreatmentSelection from './components/TreatmentSelection';
import EvidenceUpload from './components/EvidenceUpload';
import PDFGeneration from './components/PDFGeneration';
import { apiService } from './services/apiService';

function App() {
  const [currentStep, setCurrentStep] = useState('analysis');
  const [sessionData, setSessionData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [availableConditions, setAvailableConditions] = useState([]);

  useEffect(() => {
    // Load available conditions on app start
    loadAvailableConditions();
  }, []);

  const loadAvailableConditions = async () => {
    try {
      const response = await apiService.getConditions();
      setAvailableConditions(response.conditions || []);
    } catch (error) {
      console.error('Failed to load conditions:', error);
      toast.error('Failed to load available conditions');
    }
  };

  const handleNoteAnalysis = async (noteText) => {
    setLoading(true);
    try {
      const response = await apiService.analyzeNote(noteText);
      setSessionData(response);
      setCurrentStep('confirmation');
      toast.success('Note analyzed successfully');
    } catch (error) {
      console.error('Analysis failed:', error);
      toast.error('Failed to analyze note');
    } finally {
      setLoading(false);
    }
  };

  const handleConditionConfirmation = async (condition, selectedIcdCodes) => {
    setLoading(true);
    try {
      const response = await apiService.confirmCondition(
        sessionData.session_id,
        condition,
        selectedIcdCodes
      );
      
      setSessionData(prev => ({
        ...prev,
        confirmed_condition: condition,
        selected_icd_codes: selectedIcdCodes,
        condition_data: response.condition_data
      }));
      
      setCurrentStep('treatment');
      toast.success('Condition confirmed successfully');
    } catch (error) {
      console.error('Confirmation failed:', error);
      toast.error('Failed to confirm condition');
    } finally {
      setLoading(false);
    }
  };

  const handleTreatmentSelection = async (selectedTreatments) => {
    setLoading(true);
    try {
      await apiService.selectTreatments(sessionData.session_id, selectedTreatments);
      
      setSessionData(prev => ({
        ...prev,
        selected_treatments: selectedTreatments
      }));
      
      setCurrentStep('evidence');
      toast.success('Treatments selected successfully');
    } catch (error) {
      console.error('Treatment selection failed:', error);
      toast.error('Failed to select treatments');
    } finally {
      setLoading(false);
    }
  };

  const handleEvidenceUpload = async (treatmentId, file) => {
    try {
      const response = await apiService.uploadEvidence(
        sessionData.session_id,
        treatmentId,
        file
      );
      
      setSessionData(prev => ({
        ...prev,
        evidence_files: {
          ...prev.evidence_files,
          [treatmentId]: {
            filename: response.filename,
            upload_time: new Date().toISOString()
          }
        }
      }));
      
      toast.success('Evidence uploaded successfully');
    } catch (error) {
      console.error('Upload failed:', error);
      toast.error('Failed to upload evidence');
    }
  };

  const handlePDFGeneration = async () => {
    setLoading(true);
    try {
      const response = await apiService.generatePDF(sessionData.session_id);
      setCurrentStep('complete');
      toast.success('PDF generated successfully');
    } catch (error) {
      console.error('PDF generation failed:', error);
      toast.error('Failed to generate PDF');
    } finally {
      setLoading(false);
    }
  };

  const resetApp = () => {
    setCurrentStep('analysis');
    setSessionData(null);
    setLoading(false);
  };

  const renderCurrentStep = () => {
    switch (currentStep) {
      case 'analysis':
        return (
          <NoteAnalysis
            onAnalyze={handleNoteAnalysis}
            loading={loading}
          />
        );
      
      case 'confirmation':
        return (
          <ConditionConfirmation
            analysisResult={sessionData?.analysis_result}
            availableConditions={availableConditions}
            onConfirm={handleConditionConfirmation}
            loading={loading}
          />
        );
      
      case 'treatment':
        return (
          <TreatmentSelection
            conditionData={sessionData?.condition_data}
            onSelect={handleTreatmentSelection}
            loading={loading}
          />
        );
      
      case 'evidence':
        return (
          <EvidenceUpload
            selectedTreatments={sessionData?.selected_treatments}
            conditionData={sessionData?.condition_data}
            onUpload={handleEvidenceUpload}
            onGeneratePDF={handlePDFGeneration}
            loading={loading}
          />
        );
      
      case 'complete':
        return (
          <PDFGeneration
            sessionData={sessionData}
            onReset={resetApp}
          />
        );
      
      default:
        return (
          <NoteAnalysis
            onAnalyze={handleNoteAnalysis}
            loading={loading}
          />
        );
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="flex">
        {/* Sidebar */}
        <Sidebar currentStep={currentStep} />
        
        {/* Main Content */}
        <div className="flex-1 flex flex-col">
          <Header 
            currentStep={currentStep}
            sessionData={sessionData}
            onReset={resetApp}
          />
          
          <main className="flex-1 p-6">
            <div className="max-w-4xl mx-auto">
              {renderCurrentStep()}
            </div>
          </main>
        </div>
      </div>
      
      {/* Toast Notifications */}
      <ToastContainer
        position="top-right"
        autoClose={5000}
        hideProgressBar={false}
        newestOnTop={false}
        closeOnClick
        rtl={false}
        pauseOnFocusLoss
        draggable
        pauseOnHover
      />
    </div>
  );
}

export default App;
