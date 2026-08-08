import React, { useState, useEffect } from 'react';
import {
  FileText, Upload, History, Moon, Sun, Sparkles, BookOpen
} from 'lucide-react';
import { LandingPage } from './components/LandingPage';
import { UploadZone } from './components/UploadZone';
import { Dashboard } from './components/Dashboard';
import { DocumentHistory } from './components/DocumentHistory';
import './App.css';

// Config: Local backend URL
const BACKEND_URL = 'http://127.0.0.1:8001';

type Screen = 'landing' | 'upload' | 'dashboard' | 'history';

export const App: React.FC = () => {
  const [screen, setScreen] = useState<Screen>('landing');
  const [currentDoc, setCurrentDoc] = useState<any | null>(null);
  const [historyList, setHistoryList] = useState<any[]>([]);
  const [theme, setTheme] = useState<'dark' | 'light'>('dark');

  // Load theme and history on mount
  useEffect(() => {
    // 1. Theme Configuration
    const savedTheme = localStorage.getItem('doculens-theme') as 'dark' | 'light' | null;
    if (savedTheme) {
      setTheme(savedTheme);
      document.documentElement.setAttribute('data-theme', savedTheme);
    } else {
      document.documentElement.setAttribute('data-theme', 'dark');
    }

    // 2. Fetch History
    fetchHistory();
  }, []);

  const toggleTheme = () => {
    const nextTheme = theme === 'dark' ? 'light' : 'dark';
    setTheme(nextTheme);
    localStorage.setItem('doculens-theme', nextTheme);
    document.documentElement.setAttribute('data-theme', nextTheme);
  };

  const fetchHistory = async () => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/documents`);
      if (response.ok) {
        const list = await response.json();
        setHistoryList(list);
      }
    } catch (err) {
      console.error("Failed to load documents history", err);
    }
  };

  const loadDocumentDetails = async (docId: string) => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/documents/${docId}`);
      if (response.ok) {
        const details = await response.json();
        setCurrentDoc(details);
        setScreen('dashboard');
        // Refresh history list silently
        fetchHistory();
      }
    } catch (err) {
      console.error("Failed to load document details", err);
    }
  };

  const handleToggleActionItem = async (itemId: number, newStatus: string) => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/action-items/${itemId}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ status: newStatus }),
      });

      if (response.ok) {
        // Update local state for immediate feedback
        if (currentDoc) {
          const updatedItems = currentDoc.action_items.map((item: any) =>
            item.id === itemId ? { ...item, status: newStatus } : item
          );
          setCurrentDoc({ ...currentDoc, action_items: updatedItems });
        }
      }
    } catch (err) {
      console.error("Failed to toggle checklist status", err);
    }
  };

  const handleDeleteDocument = async (docId: string, e: React.MouseEvent) => {
    e.stopPropagation(); // Avoid triggering card selection

    if (!window.confirm("Are you sure you want to permanently delete this document and all associated analysis?")) {
      return;
    }

    try {
      const response = await fetch(`${BACKEND_URL}/api/documents/${docId}`, {
        method: 'DELETE',
      });

      if (response.ok) {
        // If active document is deleted, clear it
        if (currentDoc && currentDoc.id === docId) {
          setCurrentDoc(null);
          setScreen('landing');
        }
        fetchHistory();
      }
    } catch (err) {
      console.error("Failed to delete document", err);
    }
  };

  return (
    <div className="app-container">
      {/* Sidebar Navigation */}
      <aside className="sidebar">
        <div className="logo-section" onClick={() => setScreen('landing')} style={{ cursor: 'pointer' }}>
          <Sparkles size={24} className="text-secondary" style={{ color: 'var(--accent-primary)' }} />
          <h1>DocuLens</h1>
        </div>

        <nav className="nav-links">
          <button
            id="nav-btn-landing"
            className={`nav-button ${screen === 'landing' ? 'active' : ''}`}
            onClick={() => setScreen('landing')}
          >
            <BookOpen size={18} />
            Overview
          </button>
          <button
            id="nav-btn-upload"
            className={`nav-button ${screen === 'upload' ? 'active' : ''}`}
            onClick={() => setScreen('upload')}
          >
            <Upload size={18} />
            Analyze Document
          </button>
          <button
            id="nav-btn-history"
            className={`nav-button ${screen === 'history' ? 'active' : ''}`}
            onClick={() => {
              fetchHistory();
              setScreen('history');
            }}
          >
            <History size={18} />
            History
          </button>
          {currentDoc && (
            <button
              id="nav-btn-dashboard"
              className={`nav-button ${screen === 'dashboard' ? 'active' : ''}`}
              onClick={() => setScreen('dashboard')}
            >
              <FileText size={18} />
              Current Dashboard
            </button>
          )}
        </nav>

        <div className="sidebar-footer">
          <div className="theme-toggle">
            <span style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              {theme === 'dark' ? <Moon size={16} /> : <Sun size={16} />}
              Dark Mode
            </span>
            <label className="toggle-switch">
              <input
                type="checkbox"
                checked={theme === 'dark'}
                onChange={toggleTheme}
                id="checkbox-theme-toggle"
              />
              <span className="slider"></span>
            </label>
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="main-content">
        {screen === 'landing' && (
          <LandingPage
            onStartUpload={() => setScreen('upload')}
          />
        )}

        {screen === 'upload' && (
          <UploadZone
            onUploadSuccess={loadDocumentDetails}
            backendUrl={BACKEND_URL}
          />
        )}

        {screen === 'dashboard' && currentDoc && (
          <Dashboard
            document={currentDoc}
            onToggleActionItem={handleToggleActionItem}
            backendUrl={BACKEND_URL}
          />
        )}

        {screen === 'history' && (
          <DocumentHistory
            documents={historyList}
            onSelectDocument={loadDocumentDetails}
            onDeleteDocument={handleDeleteDocument}
          />
        )}
      </main>
    </div>
  );
};
export default App;
