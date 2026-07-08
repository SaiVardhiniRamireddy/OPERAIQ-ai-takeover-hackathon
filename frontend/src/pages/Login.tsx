import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { login } from '../services/auth';
import { Brain, Mail, Lock, Eye, EyeOff, ArrowRight, Zap } from 'lucide-react';
import ThemeToggle from '../components/ThemeToggle';

const DEMO_ACCOUNTS = [
  { label: 'Admin', email: 'admin@demo.com', password: 'demo1234', color: '#4F46E5' },
  { label: 'Manager', email: 'manager@demo.com', password: 'demo1234', color: '#10B981' },
  { label: 'Staff', email: 'staff@demo.com', password: 'demo1234', color: '#F59E0B' },
];

const Login: React.FC = () => {
  const [email, setEmail] = useState('admin@demo.com');
  const [password, setPassword] = useState('demo1234');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await login(email, password);
      navigate('/dashboard');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Invalid credentials. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const fillDemo = (acc: typeof DEMO_ACCOUNTS[0]) => {
    setEmail(acc.email);
    setPassword(acc.password);
    setError('');
  };

  return (
    <div className="login-root">
      {/* Left panel – branding */}
      <div className="login-left">
        <div className="login-left-glow glow-1" />
        <div className="login-left-glow glow-2" />

        <Link to="/" className="login-back-brand">
          <Brain size={32} color="#4F46E5" />
          <span>OPERAIQ AI</span>
        </Link>

        <div className="login-left-copy">
          <div className="login-badge">
            <Zap size={14} />
            AI COO Platform
          </div>
          <h1 className="login-left-title">
            <span className="landing-gradient-text">OPERAIQ AI</span>
            <br />
            Your AI COO for Smarter Business Decisions
          </h1>
          <p className="login-left-sub">
            Join 500+ SMBs who replaced spreadsheets and guesswork with
            OPERAIQ AI's unified AI intelligence platform.
          </p>

          <div className="login-features-list">
            {[
              'Real-time KPI dashboard',
              'AI-powered fraud detection',
              'WhatsApp order parsing',
              'Smart invoice scanning',
            ].map((f) => (
              <div className="login-feature-item" key={f}>
                <div className="login-feature-dot" />
                <span>{f}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Floating mini-dashboard card */}
        <div className="login-preview-card">
          <div className="lp-top">
            <Brain size={14} color="#4F46E5" />
            <span>AI COO Insight</span>
          </div>
          <p className="lp-msg">"Revenue up 12% this week. Recommend restocking Product SKU-042 before Thursday."</p>
          <div className="lp-bar-row">
            {[60, 80, 55, 95, 70, 100].map((h, i) => (
              <div key={i} className="lp-bar" style={{ height: `${h * 0.4}%`, animationDelay: `${i * 80}ms` }} />
            ))}
          </div>
        </div>
      </div>

      {/* Right panel – form */}
      <div className="login-right">
        <div className="login-form-wrapper">
          <div style={{ position: 'absolute', top: '1.5rem', right: '1.5rem' }}>
            <ThemeToggle />
          </div>
          <div className="login-form-header">
            <h2>Welcome back</h2>
            <p>Sign in to your OPERAIQ AI account</p>
          </div>

          {/* Demo quick-fill */}
          <div className="login-demo-pills">
            <span className="demo-pills-label">Quick demo login:</span>
            <div className="demo-pills-row">
              {DEMO_ACCOUNTS.map((acc) => (
                <button
                  key={acc.label}
                  className="demo-pill"
                  style={{ borderColor: acc.color, color: acc.color }}
                  onClick={() => fillDemo(acc)}
                  type="button"
                >
                  {acc.label}
                </button>
              ))}
            </div>
          </div>

          {error && (
            <div className="login-error">
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="login-form">
            {/* Email */}
            <div className="login-field">
              <label htmlFor="login-email">Email address</label>
              <div className="login-input-wrap">
                <Mail size={16} className="login-input-icon" />
                <input
                  id="login-email"
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@company.com"
                  required
                  autoComplete="email"
                />
              </div>
            </div>

            {/* Password */}
            <div className="login-field">
              <label htmlFor="login-password">Password</label>
              <div className="login-input-wrap">
                <Lock size={16} className="login-input-icon" />
                <input
                  id="login-password"
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  required
                  autoComplete="current-password"
                />
                <button
                  type="button"
                  className="login-eye-btn"
                  onClick={() => setShowPassword((s) => !s)}
                  aria-label="Toggle password visibility"
                >
                  {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
            </div>

            <button
              type="submit"
              id="login-submit-btn"
              className="login-submit-btn"
              disabled={loading}
            >
              {loading ? (
                <span className="login-spinner" />
              ) : (
                <>
                  Sign In <ArrowRight size={16} />
                </>
              )}
            </button>
          </form>

          <p className="login-back-link">
            ← <Link to="/">Back to home</Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export default Login;
