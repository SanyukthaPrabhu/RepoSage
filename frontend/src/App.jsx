import React, { useState, useEffect } from 'react';
import { Home as HomeIcon, LayoutDashboard, MessageSquare, LogOut, User as UserIcon, Sun, Moon } from 'lucide-react';
import Home from './pages/Home';
import Dashboard from './pages/Dashboard';
import Chat from './pages/Chat';
import Login from './pages/Login';

export default function App() {
  const [activePage, setActivePage] = useState('login');
  const [user, setUser] = useState(null);
  const [repos, setRepos] = useState([]);
  const [selectedRepoId, setSelectedRepoId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [theme, setTheme] = useState(() => localStorage.getItem('reposage-theme') || 'dark');

  // Apply theme to <html> element
  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('reposage-theme', theme);
  }, [theme]);

  const toggleTheme = () => setTheme(t => t === 'dark' ? 'light' : 'dark');

  const fetchRepos = async () => {
    try {
      const response = await fetch('/api/repositories');
      if (response.ok) {
        const data = await response.json();
        setRepos(data);
        if (data.length > 0) setSelectedRepoId(data[0].id);
      }
    } catch (e) {
      console.error('Error fetching repositories:', e);
    }
  };

  const checkAuth = async () => {
    try {
      const response = await fetch('/api/auth/me');
      if (response.ok) {
        const data = await response.json();
        if (data.authenticated) {
          setUser(data.user);
          await fetchRepos();
          setActivePage('home');
        } else {
          setUser(null);
          setActivePage('login');
        }
      } else {
        setUser(null);
        setActivePage('login');
      }
    } catch (e) {
      setUser(null);
      setActivePage('login');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { checkAuth(); }, []);

  const handleAuthSuccess = async (loggedUser) => {
    setUser(loggedUser);
    await fetchRepos();
    setActivePage('home');
  };

  const handleLogout = async () => {
    try { await fetch('/api/auth/logout', { method: 'POST' }); } catch (e) {}
    setUser(null);
    setRepos([]);
    setSelectedRepoId(null);
    setActivePage('login');
  };

  const handleIngestSuccess = async (newRepo) => {
    await fetchRepos();
    setSelectedRepoId(newRepo.id);
    setActivePage('dashboard');
  };

  const handleRepoSelect = (repoId) => setSelectedRepoId(repoId);

  // ─── Loading Screen ───────────────────────────────────────
  if (loading) {
    return (
      <div style={{
        display: 'flex', height: '100vh', justifyContent: 'center', alignItems: 'center',
        background: 'var(--bg-dark)', flexDirection: 'column', gap: '20px'
      }}>
        <img src="/logo.png" alt="RepoSage" style={{ width: 60, height: 60, borderRadius: 16, filter: 'drop-shadow(0 0 16px rgba(99,102,241,0.6))', animation: 'float 3s ease-in-out infinite' }} />
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '12px' }}>
          <div style={{ width: '36px', height: '36px', border: '3px solid rgba(99,102,241,0.15)', borderTopColor: '#818cf8', borderRadius: '50%', animation: 'spin 0.9s linear infinite' }} />
          <p style={{ color: 'var(--text-secondary)', fontFamily: 'Outfit, sans-serif', fontSize: '0.95rem', letterSpacing: '0.05em' }}>
            Initializing RepoSage...
          </p>
        </div>
        <style>{`@keyframes spin { to { transform: rotate(360deg); } } @keyframes float { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-8px)} }`}</style>
      </div>
    );
  }

  // ─── Login Page ──────────────────────────────────────────
  if (!user || activePage === 'login') {
    return (
      <div style={{ minHeight: '100vh', background: 'var(--bg-dark)', padding: '20px', position: 'relative' }}>
        {/* Theme toggle on login too */}
        <button
          onClick={toggleTheme}
          style={{
            position: 'fixed', top: 20, right: 20, zIndex: 200,
            background: 'var(--bg-card)', border: '1px solid var(--border-subtle)',
            borderRadius: '50%', width: 42, height: 42,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            color: 'var(--text-secondary)', transition: 'var(--transition)',
            backdropFilter: 'blur(12px)'
          }}
          onMouseOver={e => { e.currentTarget.style.borderColor = 'var(--border-hover)'; e.currentTarget.style.color = 'var(--text-primary)'; }}
          onMouseOut={e => { e.currentTarget.style.borderColor = 'var(--border-subtle)'; e.currentTarget.style.color = 'var(--text-secondary)'; }}
          data-tooltip={theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
        >
          {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
        </button>
        <Login onAuthSuccess={handleAuthSuccess} />
      </div>
    );
  }

  // ─── Main App ────────────────────────────────────────────
  return (
    <div className="app-container">
      {/* Sidebar */}
      <div className="sidebar">
        {/* Brand */}
        <div className="brand-section">
          <img src="/logo.png" alt="RepoSage Logo" className="brand-logo" />
          <span className="brand-name">RepoSage</span>
        </div>

        {/* Nav */}
        <div className="nav-links">
          <span className="nav-section-label">Workspace</span>

          <button
            className={`nav-item${activePage === 'home' ? ' active' : ''}`}
            onClick={() => setActivePage('home')}
            style={{ background: 'none', border: activePage === 'home' ? undefined : 'none', width: '100%', textAlign: 'left' }}
          >
            <HomeIcon size={17} />
            <span>Ingest &amp; Select</span>
          </button>

          <button
            className={`nav-item${activePage === 'dashboard' ? ' active' : ''}`}
            onClick={() => repos.length > 0 && setActivePage('dashboard')}
            disabled={repos.length === 0}
            data-tooltip={repos.length === 0 ? 'Ingest a repository first' : undefined}
            style={{ background: 'none', border: activePage === 'dashboard' ? undefined : 'none', width: '100%', textAlign: 'left', opacity: repos.length === 0 ? 0.38 : 1 }}
          >
            <LayoutDashboard size={17} />
            <span>Dashboard</span>
          </button>

          <button
            className={`nav-item${activePage === 'chat' ? ' active' : ''}`}
            onClick={() => repos.length > 0 && setActivePage('chat')}
            disabled={repos.length === 0}
            data-tooltip={repos.length === 0 ? 'Ingest a repository first' : undefined}
            style={{ background: 'none', border: activePage === 'chat' ? undefined : 'none', width: '100%', textAlign: 'left', opacity: repos.length === 0 ? 0.38 : 1 }}
          >
            <MessageSquare size={17} />
            <span>Codebase Chat</span>
          </button>
        </div>

        {/* Bottom: theme + user */}
        <div style={{ marginTop: 'auto', display: 'flex', flexDirection: 'column', gap: '10px' }}>

          {/* Theme toggle */}
          <button className="theme-toggle-btn" onClick={toggleTheme}>
            <span className="theme-icon">{theme === 'dark' ? '☀️' : '🌙'}</span>
            <span>{theme === 'dark' ? 'Light Mode' : 'Dark Mode'}</span>
          </button>

          {/* Divider */}
          <div style={{ height: '1px', background: 'var(--border-subtle)', margin: '4px 0' }} />

          {/* User profile */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', padding: '8px 6px' }}>
            <div style={{
              width: 34, height: 34, borderRadius: '50%',
              background: 'linear-gradient(135deg, rgba(99,102,241,0.3), rgba(139,92,246,0.2))',
              border: '1.5px solid rgba(99,102,241,0.3)',
              display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0
            }}>
              {user.avatar
                ? <img src={user.avatar} alt="avatar" style={{ width: 32, height: 32, borderRadius: '50%', objectFit: 'cover' }} />
                : <UserIcon size={15} style={{ color: '#818cf8' }} />
              }
            </div>
            <div style={{ overflow: 'hidden', flex: 1 }}>
              <div style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-primary)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {user.name || user.email}
              </div>
              <div style={{ fontSize: '0.68rem', color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: 4, marginTop: 1 }}>
                <span className="status-online" style={{ fontSize: '0.68rem' }}>
                  {user.provider === 'github' ? 'GitHub' : user.provider === 'google' ? 'Google' : 'Local'}
                </span>
              </div>
            </div>
          </div>

          {/* Logout */}
          <button
            onClick={handleLogout}
            style={{
              display: 'flex', alignItems: 'center', gap: '8px',
              padding: '9px 14px', background: 'rgba(239,68,68,0.04)',
              border: '1px solid rgba(239,68,68,0.12)', borderRadius: '10px',
              color: '#fca5a5', fontSize: '0.82rem', fontWeight: 500,
              fontFamily: 'Inter, sans-serif', width: '100%', transition: 'all 0.2s ease'
            }}
            onMouseOver={e => { e.currentTarget.style.background = 'rgba(239,68,68,0.14)'; e.currentTarget.style.borderColor = 'rgba(239,68,68,0.3)'; }}
            onMouseOut={e => { e.currentTarget.style.background = 'rgba(239,68,68,0.04)'; e.currentTarget.style.borderColor = 'rgba(239,68,68,0.12)'; }}
          >
            <LogOut size={14} />
            <span>Sign Out</span>
          </button>
        </div>
      </div>

      {/* Main Content */}
      <div className="main-content">
        <div className="header-bar" />

        {activePage === 'home' && (
          <Home onIngestSuccess={handleIngestSuccess} user={user} />
        )}
        {activePage === 'dashboard' && (
          <Dashboard selectedRepoId={selectedRepoId} repos={repos} onRepoSelect={handleRepoSelect} />
        )}
        {activePage === 'chat' && (
          <Chat selectedRepoId={selectedRepoId} repos={repos} onRepoSelect={handleRepoSelect} />
        )}
      </div>
    </div>
  );
}
