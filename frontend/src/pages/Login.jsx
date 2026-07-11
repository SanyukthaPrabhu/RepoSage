import React, { useState, useEffect } from 'react';
import { Mail, Lock, ShieldAlert, Sparkles, Loader, Eye, EyeOff } from 'lucide-react';

export default function Login({ onAuthSuccess }) {
  const [mode, setMode] = useState('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [status, setStatus] = useState('idle');
  const [errorMsg, setErrorMsg] = useState('');
  const [successMsg, setSuccessMsg] = useState('');
  const [particles, setParticles] = useState([]);

  // Generate floating particles for background
  useEffect(() => {
    const pts = Array.from({ length: 18 }, (_, i) => ({
      id: i,
      x: Math.random() * 100,
      y: Math.random() * 100,
      size: Math.random() * 3 + 1,
      duration: Math.random() * 8 + 5,
      delay: Math.random() * 4,
      opacity: Math.random() * 0.5 + 0.1,
    }));
    setParticles(pts);
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!email.trim() || !password.trim()) return;
    setStatus('loading');
    setErrorMsg('');
    setSuccessMsg('');

    const url = mode === 'login' ? '/api/auth/login' : '/api/auth/register';
    try {
      const response = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password })
      });

      if (response.ok) {
        const data = await response.json();
        if (mode === 'login') {
          setStatus('success');
          if (onAuthSuccess) onAuthSuccess(data.user);
        } else {
          setStatus('idle');
          setSuccessMsg('Account created! Please sign in.');
          setMode('login');
          setPassword('');
        }
      } else {
        const err = await response.json();
        setErrorMsg(err.detail || 'Authentication failed.');
        setStatus('error');
      }
    } catch {
      setErrorMsg('Could not connect to server.');
      setStatus('error');
    }
  };

  const handleGitHubRedirect  = () => { window.location.href = 'http://localhost:8000/api/auth/github/login'; };
  const handleGoogleRedirect  = () => { window.location.href = 'http://localhost:8000/api/auth/google/login'; };

  return (
    <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', position: 'relative', overflow: 'hidden' }}>

      {/* Animated background particles */}
      {particles.map(p => (
        <div key={p.id} style={{
          position: 'fixed',
          left: `${p.x}%`, top: `${p.y}%`,
          width: `${p.size}px`, height: `${p.size}px`,
          borderRadius: '50%',
          background: `radial-gradient(circle, rgba(129,140,248,${p.opacity}), rgba(192,132,252,${p.opacity * 0.5}))`,
          animation: `float ${p.duration}s ease-in-out ${p.delay}s infinite`,
          pointerEvents: 'none',
          boxShadow: `0 0 ${p.size * 4}px rgba(99,102,241,${p.opacity * 0.6})`,
        }} />
      ))}

      {/* Glow orbs */}
      <div style={{ position: 'fixed', top: '15%', left: '10%', width: 400, height: 400, borderRadius: '50%', background: 'radial-gradient(circle, rgba(99,102,241,0.1) 0%, transparent 70%)', pointerEvents: 'none' }} />
      <div style={{ position: 'fixed', bottom: '10%', right: '8%', width: 350, height: 350, borderRadius: '50%', background: 'radial-gradient(circle, rgba(139,92,246,0.09) 0%, transparent 70%)', pointerEvents: 'none' }} />
      <div style={{ position: 'fixed', top: '50%', right: '15%', width: 250, height: 250, borderRadius: '50%', background: 'radial-gradient(circle, rgba(34,211,238,0.06) 0%, transparent 70%)', pointerEvents: 'none' }} />

      {/* Card */}
      <div style={{
        width: '100%', maxWidth: 460, position: 'relative', zIndex: 10,
        animation: 'fadeInUp 0.6s cubic-bezier(0.16,1,0.3,1) forwards'
      }}>
        {/* Glowing border wrapper */}
        <div style={{
          borderRadius: 24, padding: '1.5px',
          background: 'linear-gradient(135deg, rgba(99,102,241,0.4), rgba(139,92,246,0.2), rgba(34,211,238,0.15), rgba(99,102,241,0.4))',
          backgroundSize: '300% 300%',
          animation: 'gradientShift 5s ease infinite',
          boxShadow: '0 0 60px rgba(99,102,241,0.15)'
        }}>
          <div style={{
            background: 'var(--bg-surface)', borderRadius: 23,
            padding: '40px 36px',
            backdropFilter: 'blur(20px)',
          }}>

            {/* Header */}
            <div style={{ textAlign: 'center', marginBottom: 32 }}>
              <div style={{
                display: 'inline-flex', padding: 14,
                background: 'linear-gradient(135deg, rgba(99,102,241,0.15), rgba(139,92,246,0.1))',
                borderRadius: '50%', marginBottom: 16,
                border: '1px solid rgba(99,102,241,0.25)',
                animation: 'float 3s ease-in-out infinite'
              }}>
                <img src="/logo.png" alt="RepoSage" style={{ width: 40, height: 40, borderRadius: 10, display: 'block' }} />
              </div>

              <h1 style={{ fontSize: '1.9rem', fontWeight: 900, fontFamily: 'Outfit, sans-serif', letterSpacing: '-0.03em', marginBottom: 8 }}>
                <span className="glow-text">RepoSage</span>
              </h1>

              <p style={{ color: 'var(--text-secondary)', fontSize: '0.88rem', lineHeight: 1.5 }}>
                {mode === 'login'
                  ? 'Sign in to your AI repository workspace'
                  : 'Create your RepoSage account'}
              </p>

              {/* Mode toggle pills */}
              <div style={{ display: 'flex', background: 'var(--bg-card)', borderRadius: 10, padding: 3, marginTop: 20, border: '1px solid var(--border-subtle)' }}>
                {['login', 'register'].map(m => (
                  <button
                    key={m}
                    onClick={() => { setMode(m); setErrorMsg(''); setSuccessMsg(''); }}
                    style={{
                      flex: 1, padding: '8px 16px', borderRadius: 8, border: 'none',
                      background: mode === m ? 'linear-gradient(135deg, #6366f1, #8b5cf6)' : 'transparent',
                      color: mode === m ? 'white' : 'var(--text-secondary)',
                      fontWeight: mode === m ? 700 : 500,
                      fontFamily: 'Outfit, sans-serif', fontSize: '0.88rem',
                      transition: 'all 0.25s ease',
                      boxShadow: mode === m ? '0 2px 12px rgba(99,102,241,0.35)' : 'none',
                    }}
                  >
                    {m === 'login' ? 'Sign In' : 'Sign Up'}
                  </button>
                ))}
              </div>
            </div>

            {/* Success message */}
            {successMsg && (
              <div style={{ background: 'rgba(16,185,129,0.08)', border: '1px solid rgba(16,185,129,0.25)', color: '#34d399', padding: '12px 14px', borderRadius: 10, marginBottom: 18, fontSize: '0.86rem', display: 'flex', alignItems: 'center', gap: 8, animation: 'fadeInUp 0.3s ease' }}>
                <Sparkles size={15} />
                {successMsg}
              </div>
            )}

            {/* Error message */}
            {errorMsg && (
              <div style={{ background: 'rgba(239,68,68,0.07)', border: '1px solid rgba(239,68,68,0.25)', color: '#f87171', padding: '12px 14px', borderRadius: 10, marginBottom: 18, fontSize: '0.86rem', display: 'flex', alignItems: 'center', gap: 8, animation: 'fadeInUp 0.3s ease' }}>
                <ShieldAlert size={15} />
                {errorMsg}
              </div>
            )}

            {/* Form */}
            <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
              {/* Email */}
              <div style={{ position: 'relative' }}>
                <Mail size={15} style={{ position: 'absolute', left: 14, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)', pointerEvents: 'none' }} />
                <input
                  type="email"
                  className="text-input"
                  style={{ paddingLeft: 42 }}
                  placeholder="developer@example.com"
                  value={email}
                  onChange={e => setEmail(e.target.value)}
                  required
                  disabled={status === 'loading'}
                />
              </div>

              {/* Password */}
              <div style={{ position: 'relative' }}>
                <Lock size={15} style={{ position: 'absolute', left: 14, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)', pointerEvents: 'none' }} />
                <input
                  type={showPassword ? 'text' : 'password'}
                  className="text-input"
                  style={{ paddingLeft: 42, paddingRight: 44 }}
                  placeholder="••••••••"
                  value={password}
                  onChange={e => setPassword(e.target.value)}
                  required
                  disabled={status === 'loading'}
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(v => !v)}
                  style={{ position: 'absolute', right: 12, top: '50%', transform: 'translateY(-50%)', background: 'none', border: 'none', color: 'var(--text-muted)', padding: 4, display: 'flex', alignItems: 'center' }}
                >
                  {showPassword ? <EyeOff size={15} /> : <Eye size={15} />}
                </button>
              </div>

              <button
                id="email-login-btn"
                type="submit"
                className="btn-primary"
                style={{ width: '100%', padding: '13px', marginTop: 4 }}
                disabled={status === 'loading'}
              >
                {status === 'loading'
                  ? <><Loader size={16} className="spin" /> Processing...</>
                  : mode === 'login' ? 'Sign In to RepoSage' : 'Create Account'
                }
              </button>
            </form>

            {/* Divider */}
            <div style={{ display: 'flex', alignItems: 'center', margin: '24px 0', gap: 12 }}>
              <div style={{ flex: 1, height: 1, background: 'var(--border-subtle)' }} />
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '1.5px', fontWeight: 600 }}>
                or continue with
              </span>
              <div style={{ flex: 1, height: 1, background: 'var(--border-subtle)' }} />
            </div>

            {/* OAuth Buttons */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
              {/* GitHub */}
              <button
                id="github-login-btn"
                onClick={handleGitHubRedirect}
                disabled={status === 'loading'}
                style={{
                  width: '100%', padding: '12px 18px',
                  background: 'var(--bg-card)',
                  border: '1px solid var(--border-subtle)',
                  borderRadius: 12, color: 'var(--text-primary)',
                  fontFamily: 'Outfit, sans-serif', fontWeight: 600, fontSize: '0.9rem',
                  display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 10,
                  transition: 'all 0.25s ease'
                }}
                onMouseOver={e => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.25)'; e.currentTarget.style.background = 'var(--bg-card-hover)'; e.currentTarget.style.transform = 'translateY(-1px)'; }}
                onMouseOut={e => { e.currentTarget.style.borderColor = 'var(--border-subtle)'; e.currentTarget.style.background = 'var(--bg-card)'; e.currentTarget.style.transform = 'translateY(0)'; }}
              >
                <svg style={{ fill: 'currentColor', width: 18, height: 18, flexShrink: 0 }} viewBox="0 0 24 24">
                  <path d="M12 0C5.37 0 0 5.37 0 12c0 5.3 3.438 9.8 8.205 11.385.6.11.82-.26.82-.577v-2.234c-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22v3.293c0 .319.22.694.825.576C20.565 21.795 24 17.3 24 12c0-6.63-5.37-12-12-12z" />
                </svg>
                Continue with GitHub
              </button>

              {/* Google */}
              <button
                id="google-login-btn"
                onClick={handleGoogleRedirect}
                disabled={status === 'loading'}
                style={{
                  width: '100%', padding: '12px 18px',
                  background: 'var(--bg-card)',
                  border: '1px solid var(--border-subtle)',
                  borderRadius: 12, color: 'var(--text-primary)',
                  fontFamily: 'Outfit, sans-serif', fontWeight: 600, fontSize: '0.9rem',
                  display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 10,
                  transition: 'all 0.25s ease'
                }}
                onMouseOver={e => { e.currentTarget.style.borderColor = 'rgba(234,67,53,0.35)'; e.currentTarget.style.background = 'var(--bg-card-hover)'; e.currentTarget.style.transform = 'translateY(-1px)'; }}
                onMouseOut={e => { e.currentTarget.style.borderColor = 'var(--border-subtle)'; e.currentTarget.style.background = 'var(--bg-card)'; e.currentTarget.style.transform = 'translateY(0)'; }}
              >
                <svg width="18" height="18" viewBox="0 0 48 48" style={{ flexShrink: 0 }}>
                  <path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/>
                  <path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/>
                  <path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/>
                  <path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/>
                </svg>
                Continue with Google
              </button>
            </div>

            {/* Footer */}
            <p style={{ textAlign: 'center', marginTop: 22, fontSize: '0.78rem', color: 'var(--text-muted)', lineHeight: 1.6 }}>
              AI-powered codebase intelligence &middot; Secure OAuth &middot; No passwords stored for OAuth
            </p>
          </div>
        </div>
      </div>

      <style>{`
        @keyframes fadeInUp { from{opacity:0;transform:translateY(20px)} to{opacity:1;transform:translateY(0)} }
        @keyframes float { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-8px)} }
        @keyframes gradientShift { 0%{background-position:0% 50%} 50%{background-position:100% 50%} 100%{background-position:0% 50%} }
        @keyframes spin { to{transform:rotate(360deg)} }
        .spin { animation: spin 1s linear infinite; }
        .glow-text {
          background: linear-gradient(135deg, #818cf8, #c084fc, #22d3ee);
          background-size: 200% 200%;
          animation: gradientShift 5s ease infinite;
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
          background-clip: text;
        }
      `}</style>
    </div>
  );
}
