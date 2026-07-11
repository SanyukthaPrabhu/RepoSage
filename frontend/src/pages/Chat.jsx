import React, { useState, useEffect, useRef } from 'react';
import { Send, FileText, Code, Sparkles, AlertCircle, Bot, User } from 'lucide-react';

export default function Chat({ selectedRepoId, repos, onRepoSelect }) {
  const [selectedRepo, setSelectedRepo] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputMsg, setInputMsg] = useState('');
  const [sources, setSources] = useState([]);
  const [loading, setLoading] = useState(false);
  const chatHistoryEndRef = useRef(null);

  useEffect(() => {
    if (selectedRepoId) {
      const repo = repos.find(r => r.id === parseInt(selectedRepoId));
      setSelectedRepo(repo);
    } else if (repos.length > 0) {
      setSelectedRepo(repos[0]);
    }
  }, [selectedRepoId, repos]);

  useEffect(() => {
    if (selectedRepo) {
      setMessages([]);
      setSources([]);
    }
  }, [selectedRepo]);

  useEffect(() => {
    // Scroll chat window to bottom whenever messages list is updated
    chatHistoryEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!inputMsg.trim() || loading) return;

    const userMessage = inputMsg;
    setInputMsg('');
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setLoading(true);

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ repo_id: selectedRepo.id, question: userMessage })
      });

      if (response.ok) {
        const data = await response.json();
        setMessages(prev => [...prev, { role: 'assistant', content: data.answer }]);
        setSources(data.sources || []);
      } else {
        const err = await response.json();
        setMessages(prev => [...prev, { 
          role: 'assistant', 
          content: `Sorry, I hit an error: ${err.detail || 'Could not fetch a response.'}` 
        }]);
      }
    } catch (err) {
      setMessages(prev => [...prev, { 
        role: 'assistant', 
        content: 'Error: Could not connect to API server. Make sure the backend is active.' 
      }]);
    } finally {
      setLoading(false);
    }
  };

  if (!selectedRepo) {
    return <div style={{ color: 'var(--text-secondary)' }}>Loading repository...</div>;
  }

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '24px', height: 'calc(100vh - 150px)' }}>
      {/* Chat Room */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
        <div className="glass-card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '12px 24px', marginBottom: 0 }}>
          <div>
            <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Chatting With</span>
            <h3 style={{ fontSize: '1.2rem' }}>{selectedRepo.owner}/{selectedRepo.name}</h3>
          </div>
          <div>
            <select 
              className="select-input" 
              style={{ width: '200px', padding: '8px 12px' }}
              value={selectedRepo.id}
              onChange={(e) => onRepoSelect(e.target.value)}
            >
              {repos.map(r => (
                <option key={r.id} value={r.id}>{r.owner}/{r.name}</option>
              ))}
            </select>
          </div>
        </div>

        <div className="chat-window" style={{ flex: 1 }}>
          <div className="chat-history">
            {messages.length === 0 && (
              <div style={{ margin: 'auto', textAlign: 'center', padding: '40px', maxWidth: '400px' }}>
                <div style={{ display: 'inline-flex', padding: '12px', background: 'rgba(99,102,241,0.1)', borderRadius: '50%', marginBottom: '16px' }}>
                  <Bot size={36} style={{ color: '#818cf8' }} />
                </div>
                <h4 style={{ fontSize: '1.1rem', marginBottom: '8px' }}>Ask RepoSage</h4>
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.88rem', lineHeight: '1.5' }}>
                  Ask questions about code structure, class hierarchies, predictive triage metrics, or past issue themes. I am armed with custom repository tools!
                </p>
              </div>
            )}

            {messages.map((msg, idx) => (
              <div key={idx} className={msg.role === 'user' ? 'user-bubble' : 'bot-bubble'}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.78rem', fontWeight: 'bold', color: msg.role === 'user' ? '#a5b4fc' : '#c084fc', marginBottom: '4px' }}>
                  {msg.role === 'user' ? <User size={13} /> : <Bot size={13} />}
                  <span>{msg.role === 'user' ? 'YOU' : 'REPOSAGE'}</span>
                </div>
                <div style={{ fontSize: '0.92rem', whiteSpace: 'pre-wrap' }}>{msg.content}</div>
              </div>
            ))}

            {loading && (
              <div className="bot-bubble" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <div className="dot-pulse-wrapper" style={{ display: 'flex', gap: '4px' }}>
                  <span className="dot-pulse" style={{ animationDelay: '0s' }}></span>
                  <span className="dot-pulse" style={{ animationDelay: '0.2s' }}></span>
                  <span className="dot-pulse" style={{ animationDelay: '0.4s' }}></span>
                </div>
                <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Agent is executing codebase search...</span>
              </div>
            )}
            <div ref={chatHistoryEndRef} />
          </div>

          <form onSubmit={handleSendMessage} className="chat-input-wrapper">
            <input
              type="text"
              className="text-input"
              style={{ flex: 1, padding: '14px 18px', background: '#0a0d18' }}
              placeholder="Ask about authentication flow, how models are structured, etc..."
              value={inputMsg}
              onChange={(e) => setInputMsg(e.target.value)}
              disabled={loading}
            />
            <button type="submit" className="btn-primary" style={{ padding: '0 20px' }} disabled={loading || !inputMsg.trim()}>
              <Send size={16} />
            </button>
          </form>
        </div>
      </div>

      {/* Code Context Sidebar */}
      <div className="glass-card" style={{ display: 'flex', flexDirection: 'column', height: '100%', padding: '20px', marginBottom: 0, overflowY: 'auto' }}>
        <h3 style={{ fontSize: '1.1rem', marginBottom: '14px', borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: '8px' }}>
          Retrieved Code Context
        </h3>
        
        {sources.length > 0 ? (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
              Using {sources.length} matching code segments for the last response:
            </span>
            {sources.map((src, sidx) => (
              <div key={sidx} style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.05)', borderRadius: '10px', overflow: 'hidden' }}>
                <div style={{ background: 'rgba(255,255,255,0.03)', padding: '8px 12px', fontSize: '0.78rem', color: '#cbd5e1', display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ fontWeight: '500' }}>📄 {src.name}</span>
                  <span style={{ color: 'var(--text-secondary)' }}>L{src.start_line}-{src.end_line}</span>
                </div>
                <div style={{ padding: '12px', fontSize: '0.8rem', fontFamily: 'monospace', color: '#818cf8', background: '#05070f', overflowX: 'auto', whiteSpace: 'pre' }}>
                  {src.content}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', textAlign: 'center', margin: 'auto' }}>
            Code snippets loaded during semantic searching will appear here in real-time.
          </div>
        )}
      </div>

      {/* Styled css helper for dot pulsing indicator */}
      <style>{`
        .dot-pulse-wrapper {
          display: flex;
          align-items: center;
        }
        .dot-pulse {
          width: 6px;
          height: 6px;
          border-radius: 50%;
          background-color: var(--neon-purple);
          display: inline-block;
          animation: dotPulse 1.2s infinite ease-in-out;
        }
        @keyframes dotPulse {
          0%, 80%, 100% { transform: scale(0); opacity: 0.3; }
          40% { transform: scale(1); opacity: 1; }
        }
      `}</style>
    </div>
  );
}
