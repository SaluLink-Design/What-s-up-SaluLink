import React, { useState } from 'react';
import { FileText, Search, AlertCircle, CheckCircle } from 'lucide-react';

const NoteAnalysis = ({ onAnalyze, loading }) => {
  const [noteText, setNoteText] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!noteText.trim()) return;

    setIsAnalyzing(true);
    try {
      await onAnalyze(noteText);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const sampleNotes = [
    "Patient presents with fatigue, weight loss, and hyperpigmentation. Laboratory results show low cortisol levels and elevated ACTH. Diagnosis: Addison's disease.",
    "45-year-old male with polyuria, polydipsia, and nocturia. Urine osmolality is low despite high serum osmolality. Suspected diabetes insipidus.",
    "Patient with type 1 diabetes mellitus presents for routine follow-up. HbA1c is 7.2%. No complications noted.",
    "Elderly patient with hypothyroidism on levothyroxine. TSH levels are within normal range. Continue current treatment."
  ];

  const handleSampleNote = (sample) => {
    setNoteText(sample);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="text-center">
        <div className="w-16 h-16 bg-gradient-to-br from-primary-500 to-accent-500 rounded-2xl flex items-center justify-center mx-auto mb-4 animate-float">
          <FileText className="w-8 h-8 text-white" />
        </div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Clinical Note Analysis</h1>
        <p className="text-gray-600 max-w-2xl mx-auto">
          Paste or type your clinical note below. Our ClinicalBERT system will analyze it to detect 
          endocrine and metabolic conditions for PMB compliance.
        </p>
      </div>

      {/* Main Form */}
      <div className="card max-w-4xl mx-auto">
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Text Input */}
          <div>
            <label htmlFor="note" className="block text-sm font-medium text-gray-700 mb-2">
              Patient Notes:
            </label>
            <textarea
              id="note"
              value={noteText}
              onChange={(e) => setNoteText(e.target.value)}
              placeholder="Enter your clinical note here..."
              className="textarea-field"
              rows={8}
              disabled={isAnalyzing || loading}
            />
            <p className="mt-2 text-sm text-gray-500">
              {noteText.length} characters
            </p>
          </div>

          {/* Analyze Button */}
          <div className="flex justify-center">
            <button
              type="submit"
              disabled={!noteText.trim() || isAnalyzing || loading}
              className="btn-primary flex items-center space-x-2 px-8 py-3 text-lg disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isAnalyzing || loading ? (
                <>
                  <div className="spinner" />
                  <span>Analyzing...</span>
                </>
              ) : (
                <>
                  <Search className="w-5 h-5" />
                  <span>Analyse Note</span>
                </>
              )}
            </button>
          </div>
        </form>
      </div>

      {/* Sample Notes */}
      <div className="card max-w-4xl mx-auto">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Sample Clinical Notes</h3>
        <div className="grid gap-3">
          {sampleNotes.map((sample, index) => (
            <button
              key={index}
              onClick={() => handleSampleNote(sample)}
              className="text-left p-4 bg-gray-50 hover:bg-gray-100 rounded-lg border border-gray-200 transition-colors duration-200"
              disabled={isAnalyzing || loading}
            >
              <p className="text-sm text-gray-700 line-clamp-2">{sample}</p>
            </button>
          ))}
        </div>
      </div>

      {/* Information Cards */}
      <div className="grid md:grid-cols-2 gap-6 max-w-4xl mx-auto">
        <div className="card">
          <div className="flex items-start space-x-3">
            <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center">
              <CheckCircle className="w-5 h-5 text-blue-600" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900">Supported Conditions</h3>
              <p className="text-sm text-gray-600 mt-1">
                Our system detects 5 specific endocrine and metabolic conditions:
                Addison's disease, Diabetes insipidus, Diabetes mellitus type 1 & 2, and Hypothyroidism.
              </p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-start space-x-3">
            <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center">
              <AlertCircle className="w-5 h-5 text-green-600" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900">PMB Compliance</h3>
              <p className="text-sm text-gray-600 mt-1">
                All detected conditions are PMB-eligible and will be mapped to appropriate 
                diagnostic and ongoing management treatment baskets.
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Disclaimer */}
      <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 max-w-4xl mx-auto">
        <div className="flex items-start space-x-3">
          <AlertCircle className="w-5 h-5 text-yellow-600 mt-0.5" />
          <div>
            <h4 className="font-medium text-yellow-800">Important Notice</h4>
            <p className="text-sm text-yellow-700 mt-1">
              This system does not submit requests directly to medical aids. It serves as a 
              documentation and compliance aid for specialists. All information should be 
              verified by qualified medical professionals.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default NoteAnalysis;
