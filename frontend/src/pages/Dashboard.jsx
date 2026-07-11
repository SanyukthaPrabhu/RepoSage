import React, { useState, useEffect } from 'react';
import { 
  Folder, FileCode, Play, Terminal, ChevronDown, ChevronRight, 
  Flame, HelpCircle, Activity, Sparkles, CheckCircle2, AlertTriangle, AlertCircle
} from 'lucide-react';

export default function Dashboard({ selectedRepoId, repos, onRepoSelect }) {
  const [selectedRepo, setSelectedRepo] = useState(null);
  const [activeTab, setActiveTab] = useState('overview'); // overview | explorer | analytics | predictor
  const [files, setFiles] = useState([]);
  const [selectedFile, setSelectedFile] = useState('');
  const [codeContent, setCodeContent] = useState('');
  const [explanation, setExplanation] = useState('');
  const [loadingExpl, setLoadingExpl] = useState(false);
  const [analytics, setAnalytics] = useState(null);
  const [loadingAnalytics, setLoadingAnalytics] = useState(false);
  
  // Predictor state
  const [pTitle, setPTitle] = useState('');
  const [pBody, setPBody] = useState('');
  const [prediction, setPrediction] = useState(null);
  const [loadingPred, setLoadingPred] = useState(false);

  // Clusters toggle state
  const [openClusters, setOpenClusters] = useState({});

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
      fetchFiles();
      fetchAnalytics();
      setExplanation('');
      setCodeContent('');
      setSelectedFile('');
      setPrediction(null);
    }
  }, [selectedRepo]);

  const fetchFiles = async () => {
    try {
      const response = await fetch(`/api/files/${selectedRepo.id}`);
      if (response.ok) {
        const data = await response.json();
        setFiles(data.files || []);
        if (data.files && data.files.length > 0) {
          handleFileSelect(data.files[0]);
        }
      }
    } catch (e) {
      console.error(e);
    }
  };

  const fetchAnalytics = async () => {
    setLoadingAnalytics(true);
    try {
      const response = await fetch(`/api/repositories/${selectedRepo.id}/analytics`);
      if (response.ok) {
        const data = await response.json();
        setAnalytics(data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoadingAnalytics(false);
    }
  };

  const handleFileSelect = async (file) => {
    setSelectedFile(file);
    setCodeContent('');
    setExplanation('');
    try {
      // Search codebase endpoint provides file contents, or we can fetch a static path if accessible
      // Since backend has get_file_contents in RAG agent, let's call explain endpoint or fetch contents directly.
      // Wait, we can get file contents by sending a fetch or search, but backend has explain endpoint.
      // To get file contents, let's read it relative to repo clone. We can read from our FastAPI backend!
      // Wait, does FastAPI have a file viewer endpoint? 
      // Yes! In routes.py: we can read file by sending an API or looking at it. But wait, in streamlit, 
      // it was read from disk directly (since streamlit and uvicorn run on same machine).
      // For the React app, since it runs on local browser, it must get file content from backend.
      // Let's check: does routes.py have an endpoint to get file contents?
      // No, routes.py has no endpoint to fetch raw file contents, but wait!
      // We can easily create one! In routes.py:
      // @router.get("/files/{repo_id}/content")
      // Let's add that API endpoint to routes.py so the react explorer can load file contents dynamically!
      // This is a brilliant and necessary fix to connect the React UI file viewer with the backend!
      // Let's write a fetch command. We will query "/api/files/{repo_id}/content?file_path={file_path}"
      const response = await fetch(`/api/files/${selectedRepo.id}/content?file_path=${encodeURIComponent(file)}`);
      if (response.ok) {
        const data = await response.json();
        setCodeContent(data.content);
      } else {
        setCodeContent("Error: Could not load file contents.");
      }
    } catch (e) {
      setCodeContent("Connection error.");
    }
  };

  const handleExplain = async () => {
    setLoadingExpl(true);
    setExplanation('');
    try {
      const response = await fetch('/api/explain', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ repo_id: selectedRepo.id, file_path: selectedFile })
      });
      if (response.ok) {
        const data = await response.json();
        setExplanation(data.explanation);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoadingExpl(false);
    }
  };

  const handlePredict = async (e) => {
    e.preventDefault();
    if (!pTitle.trim()) return;

    setLoadingPred(true);
    setPrediction(null);
    try {
      const response = await fetch(`/api/repositories/${selectedRepo.id}/predict`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: pTitle, body: pBody })
      });
      if (response.ok) {
        const data = await response.json();
        setPrediction(data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoadingPred(false);
    }
  };

  const toggleCluster = (theme) => {
    setOpenClusters(prev => ({ ...prev, [theme]: !prev[theme] }));
  };

  if (!selectedRepo) {
    return <div style={{ color: 'var(--text-secondary)' }}>Loading repository...</div>;
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px', animation: 'fadeInUp 0.4s ease' }}>
      {/* Top Selector bar */}
      <div className="glass-card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '14px 22px', margin: 0, borderRadius: 16 }}>
        <div>
          <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Selected Codebase</span>
          <h2 style={{ fontSize: '1.4rem' }}>{selectedRepo.owner}/{selectedRepo.name}</h2>
        </div>
        <div>
          <select 
            className="select-input" 
            style={{ width: '220px' }}
            value={selectedRepo.id}
            onChange={(e) => onRepoSelect(e.target.value)}
          >
            {repos.map(r => (
              <option key={r.id} value={r.id}>{r.owner}/{r.name}</option>
            ))}
          </select>
        </div>
      </div>

      {/* Tab bar */}
      <div className="tab-bar">
        {[
          { id: 'overview', label: '📝 Overview' },
          { id: 'explorer', label: '💻 Code Explorer' },
          { id: 'analytics', label: '📊 Analytics' },
          { id: 'predictor', label: '🔮 AI Predictor' }
        ].map(t => (
          <button
            key={t.id}
            className={`tab-btn${activeTab === t.id ? ' active' : ''}`}
            onClick={() => setActiveTab(t.id)}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* Tab Content Display */}
      {activeTab === 'overview' && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '24px', animation: 'fadeInUp 0.4s ease' }}>
          <div>
            <div className="glass-card" style={{ marginBottom: '20px' }}>
              <h3 style={{ fontSize: '1.2rem', marginBottom: '16px', borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: '8px' }}>Repository Specs</h3>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', fontSize: '0.95rem' }}>
                <div><span style={{ color: 'var(--text-secondary)' }}>Owner:</span> {selectedRepo.owner}</div>
                <div><span style={{ color: 'var(--text-secondary)' }}>Name:</span> {selectedRepo.name}</div>
                <div><span style={{ color: 'var(--text-secondary)' }}>Language:</span> {selectedRepo.language || 'Python'}</div>
                <div><span style={{ color: 'var(--text-secondary)' }}>URL:</span> <code style={{ fontSize: '0.8rem' }}>{selectedRepo.clone_url}</code></div>
              </div>
            </div>
            
            <div className="metrics-grid stagger-in" style={{ gridTemplateColumns: '1fr' }}>
              <div className="metric-card animate-in">
                <div className="metric-label">⭐ Stars</div>
                <div className="metric-value">{selectedRepo.stars || 0}</div>
              </div>
              <div className="metric-card animate-in">
                <div className="metric-label">🍴 Forks</div>
                <div className="metric-value">{selectedRepo.forks || 0}</div>
              </div>
              <div className="metric-card animate-in">
                <div className="metric-label">🐛 Open Issues</div>
                <div className="metric-value">{selectedRepo.open_issues || 0}</div>
              </div>
            </div>
          </div>

          <div>
            <div className="glass-card">
              <h3 style={{ fontSize: '1.2rem', marginBottom: '16px', borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: '8px' }}>AI Repository Summary</h3>
              {selectedRepo.summary ? (
                <div style={{ lineHeight: '1.6', fontSize: '0.98rem', color: '#e2e8f0', whiteSpace: 'pre-wrap' }}>
                  {selectedRepo.summary}
                </div>
              ) : (
                <div style={{ color: 'var(--text-secondary)' }}>No summary generated yet.</div>
              )}
            </div>
          </div>
        </div>
      )}

      {activeTab === 'explorer' && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 2.2fr', gap: '24px', animation: 'fadeInUp 0.4s ease' }}>
          <div>
            <div className="glass-card" style={{ height: 'fit-content' }}>
              <h3 style={{ fontSize: '1.1rem', marginBottom: '16px' }}>Codebase Files</h3>
              <div style={{ maxHeight: '400px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '4px' }}>
                {files.map(f => (
                  <button
                    key={f}
                    onClick={() => handleFileSelect(f)}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '10px 12px',
                      background: selectedFile === f ? 'rgba(99, 102, 241, 0.15)' : 'none',
                      border: 'none',
                      borderRadius: '8px',
                      color: selectedFile === f ? '#a5b4fc' : '#cbd5e1',
                      textAlign: 'left',
                      cursor: 'pointer',
                      fontSize: '0.88rem',
                      width: '100%',
                      overflow: 'hidden',
                      textOverflow: 'ellipsis',
                      whiteSpace: 'nowrap',
                      transition: 'all 0.2s ease'
                    }}
                  >
                    <FileCode size={15} style={{ flexShrink: 0 }} />
                    {f}
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div>
            {selectedFile ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                <div className="glass-card" style={{ margin: 0 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
                    <h3 style={{ fontSize: '1.1rem' }}>Code Viewer: <span style={{ color: '#818cf8' }}>{selectedFile}</span></h3>
                    <button onClick={handleExplain} className="btn-primary" style={{ padding: '8px 16px', fontSize: '0.85rem' }} disabled={loadingExpl}>
                      {loadingExpl ? 'Analyzing File...' : '💡 Generate AI Explanation'}
                    </button>
                  </div>

                  <div className="code-block-wrapper">
                    <div className="code-header">
                      <span>Source Code</span>
                    </div>
                    <pre style={{ maxHeight: '350px' }}>
                      <code>{codeContent || 'Loading content...'}</code>
                    </pre>
                  </div>
                </div>

                {explanation && (
                  <div className="glass-card" style={{ borderLeft: '4px solid #818cf8', margin: 0, animation: 'fadeInUp 0.3s ease' }}>
                    <h4 style={{ color: '#818cf8', marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <Sparkles size={16} /> AI Explanation Summary
                    </h4>
                    <p style={{ lineHeight: '1.6', color: '#cbd5e1', fontSize: '0.95rem', whiteSpace: 'pre-wrap' }}>
                      {explanation}
                    </p>
                  </div>
                )}
              </div>
            ) : (
              <div className="glass-card" style={{ textAlign: 'center', padding: '40px', color: 'var(--text-secondary)' }}>
                Select a file from the sidebar list to inspect contents and generate AI explanations.
              </div>
            )}
          </div>
        </div>
      )}

      {activeTab === 'analytics' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '24px', animation: 'fadeInUp 0.4s ease' }}>
          {loadingAnalytics ? (
            <div className="glass-card" style={{ textAlign: 'center', padding: '40px', color: 'var(--text-secondary)' }}>
              Calculating issue categories and processing commit Blame diffs...
            </div>
          ) : analytics ? (
            <>
              {/* Stat badges */}
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
                <div className="metric-card">
                  <div className="metric-label">📂 Total Issues Tracked</div>
                  <div className="metric-value">{analytics.issues_count}</div>
                </div>
                <div className="metric-card">
                  <div className="metric-label">💻 Total Commits Analyzed</div>
                  <div className="metric-value">{analytics.commits_count}</div>
                </div>
              </div>

              {/* Hot Files & Clusters */}
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px' }}>
                {/* Hot Files list */}
                <div className="glass-card">
                  <h3 style={{ fontSize: '1.2rem', marginBottom: '20px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <Flame style={{ color: '#ef4444' }} size={20} /> Hot Files (Touched in Bug-Fixes)
                  </h3>
                  
                  {analytics.hot_files && analytics.hot_files.length > 0 ? (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
                      {analytics.hot_files.map((file, idx) => (
                        <div key={idx} style={{ padding: '12px 16px', background: 'rgba(239, 68, 68, 0.05)', border: '1px solid rgba(239, 68, 68, 0.15)', borderRadius: '10px' }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '6px' }}>
                            <span style={{ fontWeight: '500', fontSize: '0.92rem', color: '#fca5a5' }}>{file.file_path}</span>
                            <span style={{ fontSize: '0.85rem', fontWeight: 'bold', color: '#fca5a5' }}>🔥 {file.bug_fixes} fixes</span>
                          </div>
                          {/* Visual progress bar */}
                          <div style={{ height: '5px', background: 'rgba(255,255,255,0.05)', borderRadius: '2px', overflow: 'hidden' }}>
                            <div style={{ height: '100%', background: '#ef4444', width: `${Math.min(100, (file.bug_fixes / (analytics.hot_files[0].bug_fixes || 1)) * 100)}%` }}></div>
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div style={{ color: 'var(--text-secondary)' }}>No bug-fixing commits identified in git history.</div>
                  )}
                </div>

                {/* KMeans Clusters list */}
                <div className="glass-card">
                  <h3 style={{ fontSize: '1.2rem', marginBottom: '20px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <Activity style={{ color: '#a5b4fc' }} size={20} /> Issue Themes (Unsupervised Clusters)
                  </h3>

                  {analytics.clusters && analytics.clusters.length > 0 ? (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                      {analytics.clusters.map((cluster, cidx) => {
                        const isOpen = openClusters[cluster.theme];
                        return (
                          <div key={cidx} style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.05)', borderRadius: '12px', overflow: 'hidden' }}>
                            <button
                              onClick={() => toggleCluster(cluster.theme)}
                              style={{
                                display: 'flex',
                                justifyContent: 'space-between',
                                alignItems: 'center',
                                width: '100%',
                                padding: '14px 18px',
                                background: 'none',
                                border: 'none',
                                color: '#e2e8f0',
                                cursor: 'pointer',
                                textAlign: 'left',
                                fontWeight: '500',
                                fontSize: '0.92rem'
                              }}
                            >
                              <span>📁 {cluster.theme} ({cluster.issues.length} issues)</span>
                              {isOpen ? <ChevronDown size={16} /> : <ChevronRight size={16} />}
                            </button>

                            {isOpen && (
                              <div style={{ padding: '4px 18px 18px 18px', borderTop: '1px solid rgba(255,255,255,0.03)', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                                {cluster.issues.map((issue, idx) => (
                                  <div key={idx} style={{ fontSize: '0.85rem', display: 'flex', gap: '8px', color: 'var(--text-secondary)' }}>
                                    <span>{issue.state === 'open' ? '🟢' : '🔴'}</span>
                                    <span style={{ fontFamily: 'monospace', color: '#a5b4fc' }}>#{issue.id}</span>
                                    <span style={{ color: '#cbd5e1' }}>{issue.title}</span>
                                  </div>
                                ))}
                              </div>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  ) : (
                    <div style={{ color: 'var(--text-secondary)' }}>No issues categorized yet. Ingest a larger repository with issues.</div>
                  )}
                </div>
              </div>
            </>
          ) : (
            <div className="glass-card" style={{ color: 'var(--text-secondary)' }}>No analytics data loaded.</div>
          )}
        </div>
      )}

      {activeTab === 'predictor' && (
        <div style={{ maxWidth: '800px', margin: '0 auto', width: '100%', animation: 'fadeInUp 0.4s ease' }}>
          <div className="glass-card">
            <h3 style={{ fontSize: '1.2rem', marginBottom: '10px' }}>🔮 AI Incoming Issue Triage Predictor</h3>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '24px' }}>
              Paste an issue's details below to automatically categorize its type and estimate resolution time against cached models.
            </p>

            <form onSubmit={handlePredict}>
              <div className="form-group">
                <label className="form-label">Issue Title</label>
                <input
                  type="text"
                  className="text-input"
                  placeholder="e.g. sqlalchemy database connection pool timeout under load"
                  value={pTitle}
                  onChange={(e) => setPTitle(e.target.value)}
                  disabled={loadingPred}
                />
              </div>

              <div className="form-group">
                <label className="form-label">Issue Description / Stacktrace</label>
                <textarea
                  className="text-area"
                  rows={4}
                  placeholder="e.g. OperationalError: (sqlite3.OperationalError) database is locked. Occurs during dashboard load."
                  value={pBody}
                  onChange={(e) => setPBody(e.target.value)}
                  disabled={loadingPred}
                />
              </div>

              <button type="submit" className="btn-primary" style={{ width: '100%', padding: '12px' }} disabled={loadingPred || !pTitle}>
                {loadingPred ? 'Running classification models...' : 'Predict Issue Triage Metrics'}
              </button>
            </form>

            {prediction && (
              <div style={{ marginTop: '30px', padding: '20px', background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.05)', borderRadius: '12px', animation: 'fadeInUp 0.3s ease' }}>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
                  
                  {/* Category result */}
                  <div>
                    <h4 style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', marginBottom: '8px', textTransform: 'uppercase' }}>Predicted Category Label</h4>
                    {(() => {
                      const lbl = prediction.label.toUpperCase();
                      const color = lbl === 'BUG' ? '#ef4444' : (lbl === 'FEATURE' ? '#10b981' : '#3b82f6');
                      return (
                        <div className="pulse-badge" style={{ backgroundColor: color }}>
                          {lbl}
                        </div>
                      );
                    })()}
                  </div>

                  {/* Resolution target hours */}
                  <div>
                    <h4 style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', marginBottom: '8px', textTransform: 'uppercase' }}>Estimated Resolution Time</h4>
                    <div style={{ fontSize: '1.8rem', fontWeight: '800', fontFamily: 'Outfit, sans-serif' }}>
                      ⏱️ {prediction.estimated_hours} hrs
                    </div>
                    <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                      (~{roundValue(prediction.estimated_hours / 24, 1)} days)
                    </span>
                  </div>

                </div>

                {prediction.is_fallback && (
                  <div style={{ marginTop: '20px', display: 'flex', alignItems: 'center', gap: '8px', color: '#fbbf24', fontSize: '0.82rem' }}>
                    <AlertTriangle size={15} />
                    <span>Note: Running in rule-based fallback model because the dataset is too small.</span>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

function roundValue(val, precision) {
  const factor = Math.pow(10, precision);
  return Math.round(val * factor) / factor;
}
