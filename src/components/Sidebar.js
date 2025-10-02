import React from 'react';
import { 
  FileText, 
  CheckCircle, 
  Stethoscope, 
  Upload, 
  FileDown,
  Plus,
  Trash2,
  Sun,
  User,
  ArrowSquareOut,
  SignOut
} from 'lucide-react';

const Sidebar = ({ currentStep }) => {
  const steps = [
    { id: 'analysis', label: 'Note Analysis', icon: FileText },
    { id: 'confirmation', label: 'Condition Confirmation', icon: CheckCircle },
    { id: 'treatment', label: 'Treatment Selection', icon: Stethoscope },
    { id: 'evidence', label: 'Evidence Upload', icon: Upload },
    { id: 'complete', label: 'PDF Generation', icon: FileDown },
  ];

  const getStepIndex = (stepId) => {
    return steps.findIndex(step => step.id === stepId);
  };

  const currentStepIndex = getStepIndex(currentStep);

  return (
    <div className="w-72 bg-gradient-to-b from-gray-200 to-gray-400 border-r border-gray-300 min-h-screen flex flex-col">
      {/* Header */}
      <div className="p-5 border-b border-gray-300">
        <button className="w-full flex items-center space-x-3 px-4 py-3 bg-black text-white rounded-xl hover:bg-gray-800 transition-colors duration-200">
          <Plus className="w-5 h-5" />
          <span className="font-medium">New conversation</span>
        </button>
      </div>

      {/* Navigation Steps */}
      <div className="flex-1 p-5">
        <div className="space-y-2">
          {steps.map((step, index) => {
            const Icon = step.icon;
            const isActive = step.id === currentStep;
            const isCompleted = index < currentStepIndex;
            const isUpcoming = index > currentStepIndex;

            return (
              <div
                key={step.id}
                className={`sidebar-item ${isActive ? 'active' : ''} ${
                  isCompleted ? 'opacity-100' : isUpcoming ? 'opacity-60' : ''
                }`}
              >
                <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
                  isActive 
                    ? 'bg-primary-600 text-white' 
                    : isCompleted 
                    ? 'bg-green-500 text-white' 
                    : 'bg-gray-300 text-gray-600'
                }`}>
                  {isCompleted ? (
                    <CheckCircle className="w-4 h-4" />
                  ) : (
                    <Icon className="w-4 h-4" />
                  )}
                </div>
                <span className="font-medium">{step.label}</span>
              </div>
            );
          })}
        </div>
      </div>

      {/* Footer Actions */}
      <div className="p-5 border-t border-gray-300 space-y-2">
        <div className="sidebar-item">
          <Trash2 className="w-6 h-6 text-gray-600" />
          <span className="text-sm">Clear conversations</span>
        </div>
        
        <div className="sidebar-item">
          <Sun className="w-6 h-6 text-gray-600" />
          <span className="text-sm">Light mode</span>
        </div>
        
        <div className="sidebar-item">
          <User className="w-6 h-6 text-gray-600" />
          <span className="text-sm">My account</span>
        </div>
        
        <div className="sidebar-item">
          <ArrowSquareOut className="w-6 h-6 text-gray-600" />
          <span className="text-sm">Updates & FAQ</span>
        </div>
        
        <div className="sidebar-item">
          <SignOut className="w-6 h-6 text-gray-600" />
          <span className="text-sm">Log out</span>
        </div>
      </div>
    </div>
  );
};

export default Sidebar;
