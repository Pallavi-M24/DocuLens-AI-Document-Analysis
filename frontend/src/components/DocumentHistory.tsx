import React from 'react';
import { History, Trash2, Calendar, HardDrive } from 'lucide-react';

interface DocumentHistoryItem {
  id: string;
  filename: string;
  file_size: number;
  file_type: string;
  category: string;
  created_at: string;
}

interface DocumentHistoryProps {
  documents: DocumentHistoryItem[];
  onSelectDocument: (docId: string) => void;
  onDeleteDocument: (docId: string, e: React.MouseEvent) => void;
}

export const DocumentHistory: React.FC<DocumentHistoryProps> = ({ 
  documents, 
  onSelectDocument, 
  onDeleteDocument 
}) => {

  const formatSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const formatDate = (isoString: string) => {
    return new Date(isoString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric'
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

  return (
    <div className="fade-in">
      <h2 className="history-title">Document Analysis History</h2>
      
      {documents.length === 0 ? (
        <div className="empty-state glass-card">
          <History size={48} />
          <h3>No Document History Found</h3>
          <p>Analyze a document from the Upload tab to populate this space.</p>
        </div>
      ) : (
        <div className="history-grid">
          {documents.map((doc) => (
            <div 
              key={doc.id}
              className="glass-card history-card"
              onClick={() => onSelectDocument(doc.id)}
              id={`history-card-${doc.id}`}
            >
              <div className="history-card-header">
                <span className={`badge ${getBadgeClass(doc.category)}`}>
                  {doc.category}
                </span>
                <span style={{ fontSize: '11px', color: 'var(--text-muted)', fontWeight: 600 }}>
                  .{doc.file_type}
                </span>
              </div>
              
              <div className="history-card-title" title={doc.filename}>
                {doc.filename}
              </div>
              
              <div className="history-card-body">
                Click to open the analysis dashboard and resume your grounding chat conversation.
              </div>
              
              <div className="history-card-footer">
                <div style={{ display: 'flex', gap: '12px' }}>
                  <span className="history-card-date" style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                    <Calendar size={12} />
                    {formatDate(doc.created_at)}
                  </span>
                  <span className="history-card-date" style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                    <HardDrive size={12} />
                    {formatSize(doc.file_size)}
                  </span>
                </div>
                
                <button 
                  className="delete-btn"
                  onClick={(e) => onDeleteDocument(doc.id, e)}
                  title="Delete analysis"
                  id={`btn-delete-${doc.id}`}
                >
                  <Trash2 size={15} />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
export default DocumentHistory;
