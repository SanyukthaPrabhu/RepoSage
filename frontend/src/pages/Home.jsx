import React, { useState, useEffect } from 'react';
import { GitBranch, Database, ShieldAlert, CheckCircle, Loader, Search, ExternalLink, Calendar, Lock, Unlock } from 'lucide-react';

export default function Home({ onIngestSuccess, user }) {
  const [repoUrl, setRepoUrl] = useState('');
  const [status, setStatus] = useState('idle'); // idle | loading | success | error
  const [errorMsg, setErrorMsg] = useState('');
  const [ingestedRepo, setIngestedRepo] = useState(null);

  // GitHub Repos state
  const [gitRepos, setGitRepos] = useState([]);
  const [filteredRepos, setFilteredRepos] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [loadingRepos, setLoadingRepos] = useState(false);
  const [reposError, setReposError] = useState('');

  const isGitHubUser = user && user.provider === 'github';

  useEffect(() => {
    if (isGitHubUser) {
      fetchGitHubRepos();
    }
  }, [user]);

  const fetchGitHubRepos = async () => {
    setLoadingRepos(true);
    setReposError('');
    try {
      const response = await fetch('/api/auth/github/repos');
      if (response.ok) {
        const data = await response.json();
        setGitRepos(data);
        setFilteredRepos(data);
      } else {
        const err = await response.json();
        setReposError(err.detail || 'Failed to fetch repositories from GitHub.');
      }
    } catch (err) {
      setReposError('Could not connect to backend server to load GitHub repositories.');
    } finally {
      setLoadingRepos(false);
    }
  };

  useEffect(() => {
    const query = searchQuery.toLowerCase().trim();
    if (!query) {
      setFilteredRepos(gitRepos);
    } else {
      setFilteredRepos(
        gitRepos.filter(
          (r) =>
            r.name.toLowerCase().includes(query) ||
            (r.description && r.description.toLowerCase().includes(query)) ||
            r.full_name.toLowerCase().includes(query)
        )
      );
    }
  }, [searchQuery, gitRepos]);

  const handleIngest = async (urlOrName) => {
    if (!urlOrName.trim()) return;

    setStatus('loading');
    setErrorMsg('');
    setIngestedRepo(null);

    try {
      const response = await fetch('/api/repositories/ingest', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ repo_url_or_name: urlOrName })
      });

      if (response.ok) {
        const data = await response.json();
        setIngestedRepo(data);
        setStatus('success');
        if (onIngestSuccess) {
          onIngestSuccess(data);
        }
      } else {
        const err = await response.json();
        setErrorMsg(err.detail || 'Ingestion failed.');
        setStatus('error');
      }
    } catch (err) {
      setErrorMsg('Could not connect to backend server.');
      setStatus('error');
    }
  };

  const handleFormSubmit = (e) => {
    e.preventDefault();
    handleIngest(repoUrl);
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '30px', maxWidth: '1000px', margin: '20px auto 0 auto' }}>
      
      {/* Active status panel */}
      {status === 'success' && ingestedRepo && (
        <div className="glass-card" style={{ background: 'rgba(16, 185, 129, 0.1)', border: '1px solid rgba(16, 185, 129, 0.3)', marginBottom: 0, animation: 'fadeInUp 0.3s ease' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', color: '#10b981', fontWeight: 'bold', marginBottom: '10px' }}>
            <CheckCircle size={20} />
            Repository Ingested Successfully!
          </div>
          <div style={{ fontSize: '0.95rem', lineHeight: '1.6' }}>
            <div><strong>Name:</strong> {ingestedRepo.name}</div>
            <div><strong>Owner:</strong> {ingestedRepo.owner}</div>
            <div><strong>Language:</strong> {ingestedRepo.language || 'Python'}</div>
            <div style={{ color: 'var(--text-secondary)', marginTop: '8px', fontSize: '0.85rem' }}>
              We have loaded files, chunked codebase logic, set up issue clustering, and trained predictions regressions. Navigate to the <strong>Dashboard</strong> or <strong>Chat</strong> pages to begin!
            </div>
          </div>
        </div>
      )}

      {status === 'error' && (
        <div className="glass-card" style={{ background: 'rgba(239, 68, 68, 0.1)', border: '1px solid rgba(239, 68, 68, 0.3)', marginBottom: 0, animation: 'fadeInUp 0.3s ease' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', color: '#ef4444', fontWeight: 'bold', marginBottom: '10px' }}>
            <ShieldAlert size={20} />
            Ingestion Error
          </div>
          <p style={{ fontSize: '0.9rem', color: '#f87171' }}>{errorMsg}</p>
        </div>
      )}

      {status === 'loading' && (
        <div className="glass-card" style={{ textAlign: 'center', padding: '40px', marginBottom: 0 }}>
          <Loader className="spin" size={40} style={{ animation: 'spin 1.5s linear infinite', color: '#818cf8', marginBottom: '16px' }} />
          <h3 style={{ fontSize: '1.2rem', marginBottom: '8px' }}>Processing Codebase Intelligence</h3>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', maxWidth: '500px', margin: '0 auto' }}>
            Cloning repository files, running embeddings models, generating LLM outline summaries, and training regression triages. This can take 1-2 minutes.
          </p>
        </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: isGitHubUser ? '1fr 1.5fr' : '1fr', gap: '30px' }}>
        
        {/* Manual Ingestion Form Card */}
        <div className="glass-card" style={{ height: 'fit-content' }}>
          <h3 style={{ fontSize: '1.2rem', marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Database size={18} style={{ color: '#818cf8' }} /> Ingest Custom Codebase
          </h3>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginBottom: '20px', lineHeight: '1.5' }}>
            Pasting a custom public repository link or a local directory path to chunk files and train vector outline databases.
          </p>

          <form onSubmit={handleFormSubmit}>
            <div className="form-group">
              <label className="form-label">Clone URL or Name</label>
              <input
                type="text"
                className="text-input"
                placeholder="e.g. pallets/flask or https://github.com/..."
                value={repoUrl}
                onChange={(e) => setRepoUrl(e.target.value)}
                disabled={status === 'loading'}
                required
              />
            </div>

            <button type="submit" className="btn-primary" style={{ width: '100%', padding: '12px' }} disabled={status === 'loading'}>
              Ingest Custom Repository
            </button>
          </form>
        </div>

        {/* GitHub Repos Selector Card (Social users only) */}
        {isGitHubUser && (
          <div className="glass-card" style={{ display: 'flex', flexDirection: 'column' }}>
            <h3 style={{ fontSize: '1.2rem', marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <svg style={{ fill: '#818cf8', width: '20px', height: '20px' }} viewBox="0 0 24 24">
                <path d="M12 0C5.37 0 0 5.37 0 12c0 5.3 3.438 9.8 8.205 11.385.6.11.82-.26.82-.577v-2.234c-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22v3.293c0 .319.22.694.825.576C20.565 21.795 24 17.3 24 12c0-6.63-5.37-12-12-12z" />
              </svg>
              Select from your GitHub Repositories
            </h3>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginBottom: '20px', lineHeight: '1.5' }}>
              One-click ingestion mapping for your public projects. Sorted by most recently updated.
            </p>

            {/* Repos search bar */}
            <div style={{ position: 'relative', marginBottom: '16px' }}>
              <Search size={16} style={{ position: 'absolute', left: '12px', top: '14px', color: 'var(--text-secondary)' }} />
              <input
                type="text"
                className="text-input"
                style={{ paddingLeft: '40px' }}
                placeholder="Search repos by name or description..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                disabled={loadingRepos}
              />
            </div>

            {loadingRepos ? (
              <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-secondary)' }}>
                <Loader className="spin" size={24} style={{ animation: 'spin 1.5s linear infinite', color: '#818cf8', marginBottom: '8px' }} />
                <div>Reading repositories from GitHub...</div>
              </div>
            ) : reposError ? (
              <div style={{ color: '#f87171', padding: '16px', background: 'rgba(239,68,68,0.05)', border: '1px solid rgba(239,68,68,0.15)', borderRadius: '8px', fontSize: '0.88rem' }}>
                {reposError}
              </div>
            ) : filteredRepos.length > 0 ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', maxHeight: '420px', overflowY: 'auto', paddingRight: '4px' }}>
                {filteredRepos.map((r, idx) => (
                  <div
                    key={idx}
                    style={{
                      background: 'rgba(255,255,255,0.02)',
                      border: '1px solid rgba(255,255,255,0.05)',
                      borderRadius: '12px',
                      padding: '14px 18px',
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      transition: 'all 0.2s ease',
                    }}
                    onMouseOver={(e) => {
                      e.currentTarget.style.borderColor = 'rgba(99, 102, 241, 0.25)';
                      e.currentTarget.style.background = 'rgba(99, 102, 241, 0.03)';
                    }}
                    onMouseOut={(e) => {
                      e.currentTarget.style.borderColor = 'rgba(255,255,255,0.05)';
                      e.currentTarget.style.background = 'rgba(255,255,255,0.02)';
                    }}
                  >
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', maxWidth: '75%' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                        <span style={{ fontWeight: '600', color: '#cbd5e1', fontSize: '0.92rem' }}>{r.name}</span>
                        <span
                          style={{
                            padding: '2px 8px',
                            borderRadius: '12px',
                            fontSize: '0.7rem',
                            fontWeight: '600',
                            background: r.private ? 'rgba(239,68,68,0.15)' : 'rgba(16,185,129,0.15)',
                            color: r.private ? '#fca5a5' : '#a7f3d0',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '4px'
                          }}
                        >
                          {r.private ? <Lock size={9} /> : <Unlock size={9} />}
                          {r.private ? 'Private' : 'Public'}
                        </span>
                      </div>
                      
                      {r.description && (
                        <span style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', overflow: 'hidden', textOverflow: 'ellipsis', display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical' }}>
                          {r.description}
                        </span>
                      )}

                      <span style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '4px', marginTop: '4px' }}>
                        <Calendar size={10} />
                        Updated {new Date(r.updated_at).toLocaleDateString()}
                      </span>
                    </div>

                    <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                      <a
                        href={r.html_url}
                        target="_blank"
                        rel="noreferrer"
                        style={{
                          padding: '8px',
                          background: 'rgba(255,255,255,0.03)',
                          border: '1px solid rgba(255,255,255,0.08)',
                          borderRadius: '8px',
                          color: 'var(--text-secondary)',
                          display: 'inline-flex'
                        }}
                      >
                        <ExternalLink size={14} />
                      </a>
                      <button
                        onClick={() => handleIngest(r.full_name)}
                        className="btn-primary"
                        style={{ padding: '8px 14px', fontSize: '0.8rem' }}
                        disabled={status === 'loading'}
                      >
                        Analyze
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div style={{ color: 'var(--text-secondary)', textAlign: 'center', padding: '20px' }}>
                No repositories found matching your query.
              </div>
            )}
          </div>
        )}

      </div>

      <style>{`
        @keyframes spin { to { transform: rotate(360deg); } }
        .spin { animation: spin 1s linear infinite; }
      `}</style>

    </div>
  );
}
