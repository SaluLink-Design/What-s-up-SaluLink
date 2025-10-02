import React, { useState } from 'react';
import { Upload, FileText, Image, File, CheckCircle, X } from 'lucide-react';
import { useDropzone } from 'react-dropzone';

const EvidenceUpload = ({ selectedTreatments, conditionData, onUpload, onGeneratePDF, loading }) => {
  const [uploadedFiles, setUploadedFiles] = useState({});
  const [uploading, setUploading] = useState({});

  const handleFileUpload = async (treatmentId, file) => {
    setUploading(prev => ({ ...prev, [treatmentId]: true }));
    
    try {
      const response = await onUpload(treatmentId, file);
      setUploadedFiles(prev => ({
        ...prev,
        [treatmentId]: {
          filename: response.filename,
          file: file,
          uploadTime: new Date().toISOString()
        }
      }));
    } catch (error) {
      console.error('Upload failed:', error);
    } finally {
      setUploading(prev => ({ ...prev, [treatmentId]: false }));
    }
  };

  const removeFile = (treatmentId) => {
    setUploadedFiles(prev => {
      const newFiles = { ...prev };
      delete newFiles[treatmentId];
      return newFiles;
    });
  };

  const getFileIcon = (file) => {
    if (file.type.startsWith('image/')) {
      return <Image className="w-5 h-5 text-blue-500" />;
    } else if (file.type === 'application/pdf') {
      return <FileText className="w-5 h-5 text-red-500" />;
    } else {
      return <File className="w-5 h-5 text-gray-500" />;
    }
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const getAllSelectedTreatments = () => {
    const allTreatments = [];
    
    if (selectedTreatments?.diagnostic) {
      selectedTreatments.diagnostic.forEach(treatment => {
        allTreatments.push({
          ...treatment,
          basketType: 'diagnostic'
        });
      });
    }
    
    if (selectedTreatments?.ongoing) {
      selectedTreatments.ongoing.forEach(treatment => {
        allTreatments.push({
          ...treatment,
          basketType: 'ongoing'
        });
      });
    }
    
    return allTreatments;
  };

  const allTreatments = getAllSelectedTreatments();
  const totalTreatments = allTreatments.length;
  const uploadedCount = Object.keys(uploadedFiles).length;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="text-center">
        <div className="w-16 h-16 bg-gradient-to-br from-purple-500 to-pink-500 rounded-2xl flex items-center justify-center mx-auto mb-4 animate-float">
          <Upload className="w-8 h-8 text-white" />
        </div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Evidence Upload</h1>
        <p className="text-gray-600 max-w-2xl mx-auto">
          Upload supporting evidence for each selected treatment. This includes lab results, 
          images, notes, or other relevant documentation.
        </p>
      </div>

      {/* Progress Summary */}
      <div className="card max-w-4xl mx-auto bg-blue-50 border-blue-200">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-lg font-semibold text-blue-900">Upload Progress</h3>
            <p className="text-blue-800">
              {uploadedCount} of {totalTreatments} treatments have evidence uploaded
            </p>
          </div>
          <div className="text-right">
            <div className="w-32 bg-gray-200 rounded-full h-2">
              <div 
                className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                style={{ width: `${totalTreatments > 0 ? (uploadedCount / totalTreatments) * 100 : 0}%` }}
              />
            </div>
            <p className="text-sm text-blue-600 mt-1">
              {totalTreatments > 0 ? Math.round((uploadedCount / totalTreatments) * 100) : 0}% complete
            </p>
          </div>
        </div>
      </div>

      {/* Treatment Evidence Upload */}
      <div className="space-y-6">
        {allTreatments.map((treatment, index) => {
          const treatmentId = `${treatment.basketType}-${treatment.description}`;
          const isUploaded = uploadedFiles[treatmentId];
          const isUploading = uploading[treatmentId];

          return (
            <div key={treatmentId} className="card max-w-4xl mx-auto">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <h3 className="text-lg font-semibold text-gray-900">
                    {treatment.description}
                  </h3>
                  <p className="text-sm text-gray-600">
                    {treatment.basketType === 'diagnostic' ? 'Diagnostic' : 'Ongoing Management'} • 
                    Code: {treatment.code} • 
                    Quantity: {treatment.quantity}
                  </p>
                </div>
                <div className="flex items-center space-x-2">
                  {isUploaded ? (
                    <span className="status-badge success">Uploaded</span>
                  ) : (
                    <span className="status-badge warning">Pending</span>
                  )}
                </div>
              </div>

              {/* File Upload Area */}
              <div className="border-2 border-dashed border-gray-300 rounded-lg p-6">
                {isUploaded ? (
                  /* Uploaded File Display */
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      {getFileIcon(isUploaded.file)}
                      <div>
                        <p className="font-medium text-gray-900">{isUploaded.filename}</p>
                        <p className="text-sm text-gray-600">
                          {formatFileSize(isUploaded.file.size)} • 
                          Uploaded {new Date(isUploaded.uploadTime).toLocaleString()}
                        </p>
                      </div>
                    </div>
                    <button
                      onClick={() => removeFile(treatmentId)}
                      className="text-red-500 hover:text-red-700 p-1"
                    >
                      <X className="w-5 h-5" />
                    </button>
                  </div>
                ) : (
                  /* Upload Dropzone */
                  <FileUploadDropzone
                    onFileSelect={(file) => handleFileUpload(treatmentId, file)}
                    isUploading={isUploading}
                    treatmentName={treatment.description}
                  />
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Generate PDF Button */}
      <div className="flex justify-center">
        <button
          onClick={onGeneratePDF}
          disabled={loading}
          className="btn-primary flex items-center space-x-2 px-8 py-3 text-lg disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {loading ? (
            <>
              <div className="spinner" />
              <span>Generating PDF...</span>
            </>
          ) : (
            <>
              <CheckCircle className="w-5 h-5" />
              <span>Generate PMB Claim Document</span>
            </>
          )}
        </button>
      </div>

      {/* Upload Guidelines */}
      <div className="card max-w-4xl mx-auto bg-yellow-50 border-yellow-200">
        <h3 className="text-lg font-semibold text-yellow-900 mb-4">Upload Guidelines</h3>
        <ul className="space-y-2 text-sm text-yellow-800">
          <li>• Supported formats: PDF, JPG, PNG, DOC, DOCX</li>
          <li>• Maximum file size: 16MB per file</li>
          <li>• Upload clear, legible images of lab results or documents</li>
          <li>• Ensure all relevant information is visible and readable</li>
          <li>• Multiple files can be uploaded for the same treatment</li>
        </ul>
      </div>
    </div>
  );
};

// File Upload Dropzone Component
const FileUploadDropzone = ({ onFileSelect, isUploading, treatmentName }) => {
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop: (acceptedFiles) => {
      if (acceptedFiles.length > 0) {
        onFileSelect(acceptedFiles[0]);
      }
    },
    accept: {
      'image/*': ['.jpeg', '.jpg', '.png', '.gif'],
      'application/pdf': ['.pdf'],
      'application/msword': ['.doc'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx']
    },
    maxSize: 16 * 1024 * 1024, // 16MB
    multiple: false
  });

  return (
    <div
      {...getRootProps()}
      className={`cursor-pointer transition-colors duration-200 ${
        isDragActive ? 'bg-blue-50 border-blue-400' : 'hover:bg-gray-50'
      }`}
    >
      <input {...getInputProps()} />
      <div className="text-center">
        {isUploading ? (
          <div className="flex items-center justify-center space-x-2">
            <div className="spinner" />
            <span className="text-gray-600">Uploading...</span>
          </div>
        ) : (
          <>
            <Upload className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <p className="text-lg font-medium text-gray-900 mb-2">
              {isDragActive ? 'Drop file here' : 'Upload evidence for ' + treatmentName}
            </p>
            <p className="text-sm text-gray-600">
              Drag and drop a file here, or click to select
            </p>
            <p className="text-xs text-gray-500 mt-2">
              PDF, JPG, PNG, DOC, DOCX up to 16MB
            </p>
          </>
        )}
      </div>
    </div>
  );
};

export default EvidenceUpload;
