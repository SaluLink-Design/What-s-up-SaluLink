import React, { useState } from 'react';
import { Stethoscope, CheckCircle, Plus, Minus } from 'lucide-react';

const TreatmentSelection = ({ conditionData, onSelect, loading }) => {
  const [selectedTreatments, setSelectedTreatments] = useState({
    diagnostic: [],
    ongoing: []
  });
  const [treatmentQuantities, setTreatmentQuantities] = useState({});

  const handleTreatmentToggle = (basketType, treatment) => {
    setSelectedTreatments(prev => {
      const currentBasket = prev[basketType] || [];
      const isSelected = currentBasket.some(t => t.description === treatment.description);
      
      if (isSelected) {
        // Remove treatment
        const newBasket = currentBasket.filter(t => t.description !== treatment.description);
        return {
          ...prev,
          [basketType]: newBasket
        };
      } else {
        // Add treatment
        return {
          ...prev,
          [basketType]: [...currentBasket, treatment]
        };
      }
    });

    // Initialize quantity to 1 when selecting
    if (!treatmentQuantities[treatment.description]) {
      setTreatmentQuantities(prev => ({
        ...prev,
        [treatment.description]: 1
      }));
    }
  };

  const handleQuantityChange = (treatmentDescription, quantity) => {
    if (quantity < 1) return;
    setTreatmentQuantities(prev => ({
      ...prev,
      [treatmentDescription]: quantity
    }));
  };

  const isTreatmentSelected = (basketType, treatment) => {
    return selectedTreatments[basketType]?.some(t => t.description === treatment.description) || false;
  };

  const handleSubmit = () => {
    // Add quantities to selected treatments
    const treatmentsWithQuantities = {
      diagnostic: selectedTreatments.diagnostic.map(treatment => ({
        ...treatment,
        quantity: treatmentQuantities[treatment.description] || 1
      })),
      ongoing: selectedTreatments.ongoing.map(treatment => ({
        ...treatment,
        quantity: treatmentQuantities[treatment.description] || 1
      }))
    };

    onSelect(treatmentsWithQuantities);
  };

  const getTotalSelectedTreatments = () => {
    return selectedTreatments.diagnostic.length + selectedTreatments.ongoing.length;
  };

  const renderTreatmentItem = (treatment, basketType) => {
    const isSelected = isTreatmentSelected(basketType, treatment);
    const quantity = treatmentQuantities[treatment.description] || 1;

    return (
      <div
        key={treatment.description}
        className={`p-4 rounded-lg border-2 transition-all duration-200 ${
          isSelected
            ? 'border-primary-500 bg-primary-50'
            : 'border-gray-200 hover:border-gray-300'
        }`}
      >
        <div className="flex items-start justify-between">
          <div className="flex items-start space-x-3 flex-1">
            <input
              type="checkbox"
              checked={isSelected}
              onChange={() => handleTreatmentToggle(basketType, treatment)}
              className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500 mt-1"
            />
            <div className="flex-1">
              <h4 className="font-medium text-gray-900">{treatment.description}</h4>
              <p className="text-sm text-gray-600 mt-1">
                <strong>Code:</strong> {treatment.code}
              </p>
              <p className="text-sm text-gray-600">
                <strong>Coverage:</strong> {treatment.coverage_count} times
                {treatment.specialist_coverage !== null && (
                  <span> (Specialist: {treatment.specialist_coverage})</span>
                )}
              </p>
            </div>
          </div>
        </div>

        {/* Quantity Selector */}
        {isSelected && (
          <div className="mt-4 pt-4 border-t border-gray-200">
            <div className="flex items-center space-x-3">
              <span className="text-sm font-medium text-gray-700">Quantity:</span>
              <div className="flex items-center space-x-2">
                <button
                  onClick={() => handleQuantityChange(treatment.description, quantity - 1)}
                  className="w-8 h-8 rounded-full border border-gray-300 flex items-center justify-center hover:bg-gray-50"
                  disabled={quantity <= 1}
                >
                  <Minus className="w-4 h-4" />
                </button>
                <span className="w-12 text-center font-medium">{quantity}</span>
                <button
                  onClick={() => handleQuantityChange(treatment.description, quantity + 1)}
                  className="w-8 h-8 rounded-full border border-gray-300 flex items-center justify-center hover:bg-gray-50"
                  disabled={quantity >= treatment.coverage_count}
                >
                  <Plus className="w-4 h-4" />
                </button>
              </div>
              <span className="text-sm text-gray-500">
                (Max: {treatment.coverage_count})
              </span>
            </div>
          </div>
        )}
      </div>
    );
  };

  if (!conditionData) {
    return (
      <div className="text-center py-12">
        <AlertCircle className="w-12 h-12 text-yellow-500 mx-auto mb-4" />
        <h3 className="text-lg font-semibold text-gray-900 mb-2">No Treatment Data</h3>
        <p className="text-gray-600">No treatment data available for the selected condition.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="text-center">
        <div className="w-16 h-16 bg-gradient-to-br from-blue-500 to-purple-500 rounded-2xl flex items-center justify-center mx-auto mb-4 animate-float">
          <Stethoscope className="w-8 h-8 text-white" />
        </div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Treatment Selection</h1>
        <p className="text-gray-600 max-w-2xl mx-auto">
          Select treatments from the diagnostic and ongoing management baskets. 
          Specify quantities for each selected treatment.
        </p>
      </div>

      {/* Selection Summary */}
      <div className="card max-w-4xl mx-auto bg-blue-50 border-blue-200">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-lg font-semibold text-blue-900">Selection Progress</h3>
            <p className="text-blue-800">
              {getTotalSelectedTreatments()} treatments selected
            </p>
          </div>
          <div className="text-right">
            <p className="text-sm text-blue-600">
              Diagnostic: {selectedTreatments.diagnostic.length} | 
              Ongoing: {selectedTreatments.ongoing.length}
            </p>
          </div>
        </div>
      </div>

      {/* Diagnostic Basket */}
      {conditionData.diagnostic_basket?.items && (
        <div className="card max-w-4xl mx-auto">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            Diagnostic Basket
          </h3>
          <p className="text-sm text-gray-600 mb-6">
            Select diagnostic procedures and tests for initial assessment and diagnosis.
          </p>
          
          <div className="space-y-4">
            {conditionData.diagnostic_basket.items.map((treatment) =>
              renderTreatmentItem(treatment, 'diagnostic')
            )}
          </div>
        </div>
      )}

      {/* Ongoing Management Basket */}
      {conditionData.ongoing_management_basket?.items && (
        <div className="card max-w-4xl mx-auto">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            Ongoing Management Basket
          </h3>
          <p className="text-sm text-gray-600 mb-6">
            Select ongoing management procedures and tests for long-term care and monitoring.
          </p>
          
          <div className="space-y-4">
            {conditionData.ongoing_management_basket.items.map((treatment) =>
              renderTreatmentItem(treatment, 'ongoing')
            )}
          </div>
        </div>
      )}

      {/* Submit Button */}
      <div className="flex justify-center">
        <button
          onClick={handleSubmit}
          disabled={getTotalSelectedTreatments() === 0 || loading}
          className="btn-primary flex items-center space-x-2 px-8 py-3 text-lg disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {loading ? (
            <>
              <div className="spinner" />
              <span>Processing...</span>
            </>
          ) : (
            <>
              <CheckCircle className="w-5 h-5" />
              <span>Continue to Evidence Upload</span>
            </>
          )}
        </button>
      </div>

      {/* Selected Treatments Summary */}
      {getTotalSelectedTreatments() > 0 && (
        <div className="card max-w-4xl mx-auto bg-green-50 border-green-200">
          <h3 className="text-lg font-semibold text-green-900 mb-4">Selected Treatments Summary</h3>
          
          {selectedTreatments.diagnostic.length > 0 && (
            <div className="mb-4">
              <h4 className="font-medium text-green-800 mb-2">Diagnostic Treatments:</h4>
              <ul className="space-y-1">
                {selectedTreatments.diagnostic.map((treatment, index) => (
                  <li key={index} className="text-sm text-green-700">
                    • {treatment.description} (Qty: {treatmentQuantities[treatment.description] || 1})
                  </li>
                ))}
              </ul>
            </div>
          )}

          {selectedTreatments.ongoing.length > 0 && (
            <div>
              <h4 className="font-medium text-green-800 mb-2">Ongoing Management Treatments:</h4>
              <ul className="space-y-1">
                {selectedTreatments.ongoing.map((treatment, index) => (
                  <li key={index} className="text-sm text-green-700">
                    • {treatment.description} (Qty: {treatmentQuantities[treatment.description] || 1})
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default TreatmentSelection;
