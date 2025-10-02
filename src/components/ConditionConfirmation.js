import React, { useState, useEffect } from 'react';
import { CheckCircle, AlertCircle, ChevronDown, ChevronUp } from 'lucide-react';

const ConditionConfirmation = ({ analysisResult, availableConditions, onConfirm, loading }) => {
  const [selectedCondition, setSelectedCondition] = useState('');
  const [selectedIcdCodes, setSelectedIcdCodes] = useState([]);
  const [expandedCondition, setExpandedCondition] = useState(null);

  useEffect(() => {
    // Auto-select the highest confidence condition if available
    if (analysisResult?.conditions?.length > 0) {
      const topCondition = analysisResult.conditions[0];
      setSelectedCondition(topCondition.condition);
    }
  }, [analysisResult]);

  const handleConditionSelect = (condition) => {
    setSelectedCondition(condition);
    setSelectedIcdCodes([]); // Reset ICD codes when condition changes
  };

  const handleIcdCodeToggle = (icdCode) => {
    setSelectedIcdCodes(prev => 
      prev.includes(icdCode) 
        ? prev.filter(code => code !== icdCode)
        : [...prev, icdCode]
    );
  };

  const handleConfirm = () => {
    if (!selectedCondition) return;
    onConfirm(selectedCondition, selectedIcdCodes);
  };

  const getConditionData = (conditionName) => {
    // This would normally come from the API
    // For now, we'll use placeholder data
    return {
      icd_codes: [
        { code: 'E27.1', description: 'Primary adrenocortical insufficiency' },
        { code: 'E23.2', description: 'Diabetes insipidus' },
        { code: 'E10.0', description: 'Insulin-dependent diabetes mellitus with coma' },
        { code: 'E11.0', description: 'Non-insulin-dependent diabetes mellitus with coma' },
        { code: 'E03.9', description: 'Hypothyroidism, unspecified' }
      ]
    };
  };

  const detectedConditions = analysisResult?.conditions || [];
  const conditionData = selectedCondition ? getConditionData(selectedCondition) : null;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="text-center">
        <div className="w-16 h-16 bg-gradient-to-br from-green-500 to-blue-500 rounded-2xl flex items-center justify-center mx-auto mb-4 animate-float">
          <CheckCircle className="w-8 h-8 text-white" />
        </div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Condition Confirmation</h1>
        <p className="text-gray-600 max-w-2xl mx-auto">
          Review the detected conditions and select the appropriate one along with relevant ICD-10 codes.
        </p>
      </div>

      {/* Detected Conditions */}
      {detectedConditions.length > 0 ? (
        <div className="card max-w-4xl mx-auto">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Detected Conditions</h3>
          <div className="space-y-3">
            {detectedConditions.map((condition, index) => (
              <div
                key={index}
                className={`p-4 rounded-lg border-2 transition-all duration-200 cursor-pointer ${
                  selectedCondition === condition.condition
                    ? 'border-primary-500 bg-primary-50'
                    : 'border-gray-200 hover:border-gray-300'
                }`}
                onClick={() => handleConditionSelect(condition.condition)}
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <div className={`w-4 h-4 rounded-full border-2 ${
                      selectedCondition === condition.condition
                        ? 'border-primary-500 bg-primary-500'
                        : 'border-gray-300'
                    }`}>
                      {selectedCondition === condition.condition && (
                        <div className="w-full h-full rounded-full bg-white scale-50" />
                      )}
                    </div>
                    <div>
                      <h4 className="font-semibold text-gray-900 capitalize">
                        {condition.condition}
                      </h4>
                      <p className="text-sm text-gray-600">
                        Confidence: {(condition.confidence * 100).toFixed(1)}% | 
                        Method: {condition.method}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    <span className="status-badge success">
                      {(condition.confidence * 100).toFixed(0)}% confidence
                    </span>
                  </div>
                </div>
                
                {condition.matched_keywords && (
                  <div className="mt-3 pt-3 border-t border-gray-200">
                    <p className="text-sm text-gray-600">
                      <strong>Matched keywords:</strong> {condition.matched_keywords.join(', ')}
                    </p>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="card max-w-4xl mx-auto">
          <div className="text-center py-8">
            <AlertCircle className="w-12 h-12 text-yellow-500 mx-auto mb-4" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">No Conditions Detected</h3>
            <p className="text-gray-600">
              No endocrine or metabolic conditions were detected in the clinical note. 
              You can still proceed with manual condition selection.
            </p>
          </div>
        </div>
      )}

      {/* Manual Condition Selection */}
      <div className="card max-w-4xl mx-auto">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Manual Condition Selection</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {availableConditions.map((condition) => (
            <button
              key={condition}
              onClick={() => handleConditionSelect(condition)}
              className={`p-3 text-left rounded-lg border-2 transition-all duration-200 ${
                selectedCondition === condition
                  ? 'border-primary-500 bg-primary-50'
                  : 'border-gray-200 hover:border-gray-300'
              }`}
            >
              <div className="flex items-center space-x-2">
                <div className={`w-3 h-3 rounded-full ${
                  selectedCondition === condition ? 'bg-primary-500' : 'bg-gray-300'
                }`} />
                <span className="font-medium text-gray-900 capitalize">{condition}</span>
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* ICD Code Selection */}
      {selectedCondition && conditionData && (
        <div className="card max-w-4xl mx-auto">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            ICD-10 Codes for {selectedCondition}
          </h3>
          <div className="space-y-3">
            {conditionData.icd_codes.map((icd, index) => (
              <div
                key={index}
                className="p-4 rounded-lg border border-gray-200 hover:border-gray-300 transition-colors duration-200"
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <input
                      type="checkbox"
                      id={`icd-${index}`}
                      checked={selectedIcdCodes.includes(icd.code)}
                      onChange={() => handleIcdCodeToggle(icd.code)}
                      className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
                    />
                    <div>
                      <label htmlFor={`icd-${index}`} className="font-medium text-gray-900 cursor-pointer">
                        {icd.code}
                      </label>
                      <p className="text-sm text-gray-600">{icd.description}</p>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Confirm Button */}
      <div className="flex justify-center">
        <button
          onClick={handleConfirm}
          disabled={!selectedCondition || loading}
          className="btn-primary flex items-center space-x-2 px-8 py-3 text-lg disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {loading ? (
            <>
              <div className="spinner" />
              <span>Confirming...</span>
            </>
          ) : (
            <>
              <CheckCircle className="w-5 h-5" />
              <span>Confirm Condition</span>
            </>
          )}
        </button>
      </div>

      {/* Selected Summary */}
      {selectedCondition && (
        <div className="card max-w-4xl mx-auto bg-blue-50 border-blue-200">
          <h3 className="text-lg font-semibold text-blue-900 mb-2">Selection Summary</h3>
          <div className="space-y-2">
            <p className="text-blue-800">
              <strong>Condition:</strong> {selectedCondition}
            </p>
            <p className="text-blue-800">
              <strong>Selected ICD Codes:</strong> {selectedIcdCodes.length > 0 ? selectedIcdCodes.join(', ') : 'None selected'}
            </p>
          </div>
        </div>
      )}
    </div>
  );
};

export default ConditionConfirmation;
