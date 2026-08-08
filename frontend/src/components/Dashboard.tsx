import React from 'react';
import { 
  Calendar, Key, AlertTriangle, HelpCircle, 
  BookOpen, Sparkles, BookCheck, Info 
} from 'lucide-react';
import { ActionList } from './ActionList';
import { ChatPanel } from './ChatPanel';

interface ActionItem {
  id: number;
  document_id: string;
  action_text: string;
  deadline: string | null;
  status: string;
}

interface ChatMessage {
  id: number;
  document_id: string;
  role: string;
  message: string;
  created_at: string;
}

interface DocumentDetail {
  id: string;
  filename: string;
  file_size: number;
  file_type: string;
  category: string;
  extracted_text: string;
  summary: string | null;
  analysis_json: any | null;
  created_at: string;
  action_items: ActionItem[];
  chat_messages: ChatMessage[];
}

interface DashboardProps {
  document: DocumentDetail;
  onToggleActionItem: (itemId: number, newStatus: string) => Promise<void>;
  backendUrl: string;
}

export const Dashboard: React.FC<DashboardProps> = ({ document, onToggleActionItem, backendUrl }) => {
  const analysis = document.analysis_json || {};
  
  const formatSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const formatDate = (isoString: string) => {
    return new Date(isoString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getBadgeClass = (category: string) => {
    switch (category.toLowerCase()) {
      case 'medical': return 'badge-medical';
      case 'education': return 'badge-education';
      case 'banking/finance': return 'badge-finance';
      case 'insurance': return 'badge-insurance';
      case 'rental/legal': return 'badge-legal';
      case 'government/official': return 'badge-gov';
      default: return 'badge-general';
    }
  };

  // Extract variables safely from the analysis dictionary
  const summary = document.summary || analysis.summary || "No summary available.";
  const keyInfo = analysis.key_information || {};
  const importantDates = analysis.important_dates || [];
  const importantPoints = analysis.important_points_clauses || [];
  const simplifiedExplanation = analysis.simplified_explanation || "";
  const categorySpecific = analysis.category_specific_insights || {};
  const questions = analysis.questions_to_consider || [];
  const disclaimer = analysis.disclaimer || "";

  return (
    <div className="fade-in">
      <div className="dashboard-header">
        <div className="doc-info">
          <h2>{document.filename}</h2>
          <div className="doc-meta">
            <span className={`badge ${getBadgeClass(document.category)}`}>
              {document.category}
            </span>
            <span>•</span>
            <span>Size: {formatSize(document.file_size)}</span>
            <span>•</span>
            <span>Format: {document.file_type}</span>
            <span>•</span>
            <span>Processed: {formatDate(document.created_at)}</span>
          </div>
        </div>
      </div>

      {disclaimer && (
        <div id="safety-disclaimer-banner" className="disclaimer-banner fade-in">
          <AlertTriangle size={20} />
          <div>
            <p><strong>Safety Notice:</strong> {disclaimer}</p>
          </div>
        </div>
      )}

      <div className="dashboard-layout">
        {/* Left Column: Analysis Sections */}
        <div className="analysis-column">
          {/* Summary Card */}
          <div className="glass-card">
            <h3 className="dashboard-card-title">
              <Sparkles size={18} />
              Quick Summary
            </h3>
            <p className="text-secondary" style={{ fontSize: '14px', lineHeight: '1.6' }}>
              {summary}
            </p>
          </div>

          {/* Key Information */}
          {Object.keys(keyInfo).length > 0 && (
            <div className="glass-card">
              <h3 className="dashboard-card-title">
                <Key size={18} />
                Key Information
              </h3>
              <div className="key-info-list">
                {Object.entries(keyInfo).map(([key, val]) => (
                  <div key={key} className="key-info-item">
                    <span className="key-info-label">{key}</span>
                    <span className="key-info-value">{String(val)}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Important Dates */}
          {importantDates.length > 0 && (
            <div className="glass-card">
              <h3 className="dashboard-card-title">
                <Calendar size={18} />
                Important Dates & Milestones
              </h3>
              <div className="timeline">
                {importantDates.map((item: any, idx: number) => (
                  <div key={idx} className="timeline-item">
                    <div className="timeline-dot"></div>
                    <div className="timeline-date">{item.date}</div>
                    <div className="timeline-desc">{item.description}</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Important Points & Clauses */}
          {importantPoints.length > 0 && (
            <div className="glass-card">
              <h3 className="dashboard-card-title">
                <BookCheck size={18} />
                Important Points & Clauses
              </h3>
              <div className="bullet-list">
                {importantPoints.map((point: string, idx: number) => (
                  <div key={idx} className="bullet-item">
                    <span>•</span>
                    <div>{point}</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Simplified Terminology Explanation */}
          {simplifiedExplanation && (
            <div className="glass-card">
              <h3 className="dashboard-card-title">
                <BookOpen size={18} />
                Simplified Explanation
              </h3>
              <p className="text-secondary" style={{ fontSize: '14px', lineHeight: '1.6' }}>
                {simplifiedExplanation}
              </p>
            </div>
          )}

          {/* Category-Specific Insights */}
          {Object.keys(categorySpecific).length > 0 && (
            <div className="glass-card">
              <h3 className="dashboard-card-title">
                <Info size={18} />
                {document.category} Insights
              </h3>
              <div className="key-info-list">
                {Object.entries(categorySpecific).map(([key, val]) => {
                  if (key === 'test_results' && Array.isArray(val)) {
                    return (
                      <div key={key} className="key-info-item" style={{ gridColumn: '1 / -1' }}>
                        <span className="key-info-label" style={{ color: 'var(--accent-secondary)', display: 'block', marginBottom: '12px' }}>
                          {key.replace(/_/g, ' ')}
                        </span>
                        <div style={{ overflowX: 'auto' }}>
                          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '14px', textAlign: 'left' }}>
                            <thead>
                              <tr style={{ borderBottom: '1px solid var(--border-color)', color: 'var(--text-muted)' }}>
                                <th style={{ padding: '8px 12px', fontWeight: '500' }}>Test Name</th>
                                <th style={{ padding: '8px 12px', fontWeight: '500' }}>Value</th>
                                <th style={{ padding: '8px 12px', fontWeight: '500' }}>Unit</th>
                                <th style={{ padding: '8px 12px', fontWeight: '500' }}>Reference Range</th>
                              </tr>
                            </thead>
                            <tbody>
                              {val.map((item: any, idx: number) => {
                                if (typeof item !== 'object' || item === null) {
                                  return (
                                    <tr key={idx} style={{ borderBottom: idx === val.length - 1 ? 'none' : '1px solid var(--border-color)' }}>
                                      <td colSpan={4} style={{ padding: '8px 12px', color: 'var(--text-primary)' }}>{String(item)}</td>
                                    </tr>
                                  );
                                }
                                
                                const name = item.test_name || item.name || item.test || item.label || item['test name'] || '';
                                const value = item.value || item.result || item.val || '';
                                const unit = item.unit || item.units || '';
                                const refRange = item.reference_range || item.range || item.ref_range || item['reference range'] || item.referenceRange || '';
                                
                                return (
                                  <tr key={idx} style={{ borderBottom: idx === val.length - 1 ? 'none' : '1px solid var(--border-color)' }}>
                                    <td style={{ padding: '8px 12px', fontWeight: '600', color: 'var(--text-primary)' }}>{name || '-'}</td>
                                    <td style={{ padding: '8px 12px', color: 'var(--text-primary)' }}>{value || '-'}</td>
                                    <td style={{ padding: '8px 12px', color: 'var(--text-secondary)' }}>{unit || '-'}</td>
                                    <td style={{ padding: '8px 12px', color: 'var(--text-secondary)' }}>{refRange || '-'}</td>
                                  </tr>
                                );
                              })}
                            </tbody>
                          </table>
                        </div>
                      </div>
                    );
                  }

                  return (
                    <div key={key} className="key-info-item">
                      <span className="key-info-label" style={{ color: 'var(--accent-secondary)' }}>
                        {key.replace(/_/g, ' ')}
                      </span>
                      <span className="key-info-value">{String(val)}</span>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* Questions to Consider */}
          {questions.length > 0 && (
            <div className="glass-card">
              <h3 className="dashboard-card-title">
                <HelpCircle size={18} />
                Questions to Consider Asking
              </h3>
              <div className="bullet-list">
                {questions.map((question: string, idx: number) => (
                  <div key={idx} className="bullet-item">
                    <span style={{ color: 'var(--accent-secondary)' }}>?</span>
                    <div style={{ fontStyle: 'italic' }}>{question}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Right Column: Interaction Checklist & Chat */}
        <div className="analysis-column">
          <ActionList 
            items={document.action_items} 
            onToggleStatus={onToggleActionItem} 
          />
          
          <ChatPanel 
            docId={document.id}
            initialMessages={document.chat_messages}
            backendUrl={backendUrl}
            filename={document.filename}
          />
        </div>
      </div>
    </div>
  );
};
export default Dashboard;
