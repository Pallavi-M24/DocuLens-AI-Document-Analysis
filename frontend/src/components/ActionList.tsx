import React, { useState } from 'react';
import { Check, ClipboardList } from 'lucide-react';

interface ActionItem {
  id: number;
  document_id: string;
  action_text: string;
  deadline: string | null;
  status: string;
}

interface ActionListProps {
  items: ActionItem[];
  onToggleStatus: (itemId: number, newStatus: string) => void;
}

export const ActionList: React.FC<ActionListProps> = ({ items, onToggleStatus }) => {
  const [updatingId, setUpdatingId] = useState<number | null>(null);

  const handleToggle = async (item: ActionItem) => {
    if (updatingId !== null) return;
    
    const newStatus = item.status === 'Completed' ? 'Pending' : 'Completed';
    setUpdatingId(item.id);
    
    try {
      await onToggleStatus(item.id, newStatus);
    } catch (err) {
      console.error("Failed to update status", err);
    } finally {
      setUpdatingId(null);
    }
  };

  return (
    <div className="glass-card fade-in">
      <h3 className="dashboard-card-title">
        <ClipboardList size={18} />
        Action Items Checklist
      </h3>
      
      {items.length === 0 ? (
        <p className="text-secondary" style={{ fontSize: '13px', textAlign: 'center', padding: '20px 0' }}>
          No action items found in this document.
        </p>
      ) : (
        <div className="checklist">
          {items.map((item) => (
            <div 
              key={item.id}
              className={`checklist-item ${item.status === 'Completed' ? 'completed' : ''} ${updatingId === item.id ? 'pulse' : ''}`}
              onClick={() => handleToggle(item)}
              style={{ opacity: updatingId === item.id ? 0.6 : 1 }}
              id={`action-item-${item.id}`}
            >
              <div className="checklist-checkbox">
                {item.status === 'Completed' && <Check size={12} />}
              </div>
              <div className="checklist-text-group">
                <span className="checklist-text">{item.action_text}</span>
                {item.deadline && (
                  <span className="checklist-deadline">
                    Deadline: {item.deadline}
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
export default ActionList;
