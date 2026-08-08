import React, { useState, useEffect, useRef } from 'react';
import { Send, MessageSquare, Loader, FileCheck } from 'lucide-react';

interface ChatMessage {
  id: number;
  document_id: string;
  role: string;
  message: string;
  created_at: string;
}

interface ChatPanelProps {
  docId: string;
  initialMessages: ChatMessage[];
  backendUrl: string;
  filename: string;
}

export const ChatPanel: React.FC<ChatPanelProps> = ({ docId, initialMessages, backendUrl, filename }) => {
  const [messages, setMessages] = useState<any[]>(initialMessages);
  const [question, setQuestion] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Sync messages if document changes
  useEffect(() => {
    setMessages(initialMessages);
  }, [docId, initialMessages]);

  // Auto-scroll to bottom of chat
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim() || loading) return;

    const userMsgText = question;
    setQuestion('');
    setLoading(true);

    // Append user message locally for immediate visual feedback
    const tempUserMsg = {
      id: Date.now(),
      role: 'user',
      message: userMsgText,
      created_at: new Date().toISOString()
    };
    setMessages(prev => [...prev, tempUserMsg]);

    try {
      const response = await fetch(`${backendUrl}/api/documents/${docId}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question: userMsgText }),
      });

      if (!response.ok) {
        throw new Error('Failed to generate response.');
      }

      const result = await response.json();
      
      const tempAssistantMsg = {
        id: Date.now() + 1,
        role: 'assistant',
        message: result.answer,
        citations: result.citations,
        created_at: new Date().toISOString()
      };
      
      setMessages(prev => [...prev, tempAssistantMsg]);

    } catch (err) {
      console.error(err);
      const tempErrorMsg = {
        id: Date.now() + 1,
        role: 'assistant',
        message: 'Sorry, I encountered an error communicating with the chat server. Please check your network and API key settings.',
        created_at: new Date().toISOString()
      };
      setMessages(prev => [...prev, tempErrorMsg]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-container fade-in">
      <div className="chat-header">
        <MessageSquare size={16} className="text-secondary" />
        <h3>Chat with Document</h3>
      </div>
      
      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="empty-state" style={{ padding: '40px 10px' }}>
            <MessageSquare size={32} />
            <h4>Ask a question</h4>
            <p style={{ fontSize: '12px' }}>
              Queries will be answered using facts explicitly present in the document.
            </p>
          </div>
        )}
        
        {messages.map((msg) => (
          <div key={msg.id} className={`chat-bubble ${msg.role}`}>
            <div>{msg.message}</div>
            
            {msg.role === 'assistant' && (msg.citations?.length > 0 || msg.id > 0) && (
              <span className="chat-citation">
                <FileCheck size={10} style={{ display: 'inline', marginRight: '4px', verticalAlign: 'middle' }} />
                Source: {filename}
              </span>
            )}
          </div>
        ))}
        
        {loading && (
          <div className="chat-bubble assistant" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Loader size={16} className="spinner" style={{ margin: 0 }} />
            <span>Analyzing text...</span>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSubmit} className="chat-input-area" id="form-doc-chat">
        <input 
          type="text"
          className="chat-input"
          placeholder="Ask something about the document..."
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          disabled={loading}
          id="input-chat-query"
          autoComplete="off"
        />
        <button 
          type="submit"
          className="chat-send-btn"
          disabled={!question.trim() || loading}
          id="btn-chat-send"
        >
          <Send size={18} />
        </button>
      </form>
    </div>
  );
};
export default ChatPanel;
