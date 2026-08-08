import React, { useState, useRef } from 'react';
import { UploadCloud, AlertCircle } from 'lucide-react';

interface UploadZoneProps {
  onUploadSuccess: (docId: string) => void;
  backendUrl: string;
}

export const UploadZone: React.FC<UploadZoneProps> = ({ onUploadSuccess, backendUrl }) => {
  const [isDragging, setIsDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [statusMessage, setStatusMessage] = useState('');
  const [errorMessage, setErrorMessage] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      processFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      processFile(e.target.files[0]);
    }
  };

  const triggerBrowse = () => {
    fileInputRef.current?.click();
  };

  const processFile = async (file: File) => {
    const ext = file.name.split('.').pop()?.toLowerCase();
    if (!ext || !['pdf', 'png', 'jpg', 'jpeg'].includes(ext)) {
      setErrorMessage(`Unsupported format: .${ext}. Please upload a PDF, PNG, JPG, or JPEG file.`);
      return;
    }

    if (file.size > 15 * 1024 * 1024) {
      setErrorMessage("File exceeds 15MB size limit. Please upload a smaller document.");
      return;
    }

    setLoading(true);
    setErrorMessage('');
    setStatusMessage('Uploading document...');

    const formData = new FormData();
    formData.append('file', file);

    // Simulate progress phases to make the UI engaging
    const timer1 = setTimeout(() => setStatusMessage('Reading file content...'), 2000);
    const timer2 = setTimeout(() => setStatusMessage('Executing OCR pipeline & character mapping...'), 5000);
    const timer3 = setTimeout(() => setStatusMessage('Analyzing semantic layout with Gemini AI...'), 9000);

    try {
      const response = await fetch(`${backendUrl}/api/documents/upload`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to process document.');
      }

      const result = await response.json();
      setStatusMessage('Saving records and preparing dashboard...');
      setTimeout(() => {
        onUploadSuccess(result.id);
      }, 1000);

    } catch (err: any) {
      console.error(err);
      setErrorMessage(err.message || 'Server connection failed. Make sure the backend is running.');
      setLoading(false);
    } finally {
      clearTimeout(timer1);
      clearTimeout(timer2);
      clearTimeout(timer3);
    }
  };

  return (
    <div className="upload-wrapper fade-in">
      <div 
        id="dropzone-area"
        className={`upload-area ${isDragging ? 'dragging' : ''}`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={!loading ? triggerBrowse : undefined}
      >
        <input 
          type="file" 
          ref={fileInputRef} 
          style={{ display: 'none' }} 
          onChange={handleFileChange}
          accept=".pdf,.png,.jpg,.jpeg"
          disabled={loading}
          id="input-file-select"
        />
        
        {loading ? (
          <div className="loading-box">
            <div className="spinner"></div>
            <p className="pulse-text">{statusMessage}</p>
            <div className="progress-bar-container">
              <div 
                className="progress-bar-fill" 
                style={{ 
                  width: statusMessage.includes('Uploading') ? '20%' : 
                         statusMessage.includes('Reading') ? '45%' : 
                         statusMessage.includes('OCR') ? '70%' : 
                         statusMessage.includes('Gemini') ? '90%' : '98%' 
                }}
              ></div>
            </div>
          </div>
        ) : (
          <>
            <UploadCloud size={64} className="upload-icon" />
            <p>Drag & drop your document here, or <strong>browse files</strong></p>
            <span>Supports PDF, PNG, JPG, and JPEG up to 15MB</span>
          </>
        )}
      </div>

      {errorMessage && (
        <div id="upload-error-banner" className="error-message">
          <AlertCircle size={20} />
          <span>{errorMessage}</span>
        </div>
      )}
    </div>
  );
};
export default UploadZone;
