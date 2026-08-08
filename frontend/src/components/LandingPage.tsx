import React from 'react';
import { FileText, Brain, Calendar, MessageSquare, ArrowRight } from 'lucide-react';

interface LandingPageProps {
  onStartUpload: () => void;
}

export const LandingPage: React.FC<LandingPageProps> = ({ onStartUpload }) => {
  return (
    <div className="fade-in">
      <div className="hero">
        <h2>
          Unravel Complex Documents with <span className="glow-text">DocuLens</span>
        </h2>
        <p>
          Upload medical reports, university announcements, legal contracts, or bank statements. 
          DocuLens automatically extracts information, translates jargon, and highlights 
          actionable deadlines, so you remain completely in control.
        </p>
        <button 
          id="btn-landing-upload-cta"
          className="hero-cta" 
          onClick={onStartUpload}
        >
          Analyze a Document <ArrowRight size={18} />
        </button>
      </div>

      <div className="features-grid">
        <div className="glass-card">
          <div className="feature-icon-wrapper">
            <Brain size={24} />
          </div>
          <h3>AI Document Classification</h3>
          <p>
            Instantly categories your uploads into Medical, Financial, Legal, Educational, 
            or Official buckets, choosing the optimized prompt analysis model.
          </p>
        </div>

        <div className="glass-card">
          <div className="feature-icon-wrapper">
            <FileText size={24} />
          </div>
          <h3>Native OCR Pipeline</h3>
          <p>
            Supports text-based PDFs, scanned documents, and direct camera images. 
            Runs multimodal AI character recognition to read layout and values.
          </p>
        </div>

        <div className="glass-card">
          <div className="feature-icon-wrapper">
            <Calendar size={24} />
          </div>
          <h3>Deadline & Timeline Detection</h3>
          <p>
            Extracts important milestones and converts them into chronological timelines. 
            Creates structured action checklists you can check off.
          </p>
        </div>

        <div className="glass-card">
          <div className="feature-icon-wrapper">
            <MessageSquare size={24} />
          </div>
          <h3>Interactive RAG Chat</h3>
          <p>
            Ask follow-up questions about files in natural language. Answers are strictly grounded 
            in the document content to guarantee zero hallucinations.
          </p>
        </div>
      </div>
    </div>
  );
};
export default LandingPage;
