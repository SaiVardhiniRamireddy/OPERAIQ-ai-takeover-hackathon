import React, { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Brain,
  BrainCircuit,
  BarChart3,
  Shield,
  MessageCircle,
  Zap,
  TrendingUp,
  Package,
  FileText,
  ArrowRight,
  ChevronRight,
  Star,
  CheckCircle2,
  Globe,
} from 'lucide-react';
import ThemeToggle from '../components/ThemeToggle';

/* ─── Animated counter hook ──────────────────────────────── */
function useCounter(target: number, duration = 2000, start = false) {
  const [value, setValue] = useState(0);
  useEffect(() => {
    if (!start) return;
    let startTime: number | null = null;
    const step = (timestamp: number) => {
      if (!startTime) startTime = timestamp;
      const progress = Math.min((timestamp - startTime) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      setValue(Math.floor(eased * target));
      if (progress < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }, [start, target, duration]);
  return value;
}

/* ─── Feature Card ────────────────────────────────────────── */
const FeatureCard = ({
  icon: Icon,
  title,
  desc,
  color,
  delay,
}: {
  icon: React.ElementType;
  title: string;
  desc: string;
  color: string;
  delay: number;
}) => (
  <div
    className="landing-feature-card"
    style={{ animationDelay: `${delay}ms` }}
  >
    <div className="landing-feature-icon" style={{ background: color }}>
      <Icon size={22} color="#fff" />
    </div>
    <h3 className="landing-feature-title">{title}</h3>
    <p className="landing-feature-desc">{desc}</p>
    <div className="landing-feature-arrow">
      <ChevronRight size={16} />
    </div>
  </div>
);

/* ─── Stat Card ───────────────────────────────────────────── */
const StatCard = ({
  value,
  suffix,
  label,
  started,
}: {
  value: number;
  suffix: string;
  label: string;
  started: boolean;
}) => {
  const count = useCounter(value, 2000, started);
  return (
    <div className="landing-stat">
      <span className="landing-stat-value">
        {count}
        {suffix}
      </span>
      <span className="landing-stat-label">{label}</span>
    </div>
  );
};

const FEATURES = [
  {
    icon: BrainCircuit,
    title: 'AI COO Assistant',
    desc: 'Ask anything about your business in plain English. Get instant, data-driven decisions and insights.',
    color: 'linear-gradient(135deg,#4F46E5,#7C3AED)',
    delay: 0,
  },
  {
    icon: BarChart3,
    title: 'Real-Time Dashboard',
    desc: 'Live KPIs, revenue trends, inventory health — all in one beautiful, glanceable view.',
    color: 'linear-gradient(135deg,#10B981,#059669)',
    delay: 80,
  },
  {
    icon: Shield,
    title: 'Fraud Detection',
    desc: 'ML-powered anomaly detection flags suspicious transactions before they hurt your bottom line.',
    color: 'linear-gradient(135deg,#EF4444,#DC2626)',
    delay: 160,
  },
  {
    icon: MessageCircle,
    title: 'WhatsApp Intelligence',
    desc: 'Automatically parse orders and supplier messages from WhatsApp into structured data.',
    color: 'linear-gradient(135deg,#25D366,#128C7E)',
    delay: 240,
  },
  {
    icon: FileText,
    title: 'Smart Invoicing',
    desc: 'AI-powered invoice scanning, OCR extraction, and automated reconciliation.',
    color: 'linear-gradient(135deg,#F59E0B,#D97706)',
    delay: 320,
  },
  {
    icon: Package,
    title: 'Inventory AI',
    desc: 'Predictive restocking alerts and demand forecasting powered by your sales history.',
    color: 'linear-gradient(135deg,#06B6D4,#0891B2)',
    delay: 400,
  },
];

const TESTIMONIALS = [
  {
    name: 'Rahul Mehta',
    role: 'CEO, Mehta Traders',
    text: 'OPERAIQ AI replaced three tools and saved us 8 hours per week. The AI COO actually understands our business.',
    stars: 5,
  },
  {
    name: 'Priya Sharma',
    role: 'Founder, FreshMart',
    text: 'The fraud detection caught a ₹2L discrepancy we would have missed. ROI in the first week itself.',
    stars: 5,
  },
  {
    name: 'Arjun Patel',
    role: 'Operations Head, Patel Wholesale',
    text: 'WhatsApp order parsing alone is worth the subscription. Zero manual data entry now.',
    stars: 5,
  },
];

const Landing: React.FC = () => {
  const navigate = useNavigate();
  const statsRef = useRef<HTMLDivElement>(null);
  const [statsStarted, setStatsStarted] = useState(false);

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => { if (entry.isIntersecting) setStatsStarted(true); },
      { threshold: 0.3 }
    );
    if (statsRef.current) observer.observe(statsRef.current);
    return () => observer.disconnect();
  }, []);

  return (
    <div className="landing-root">

      {/* ── Navbar ── */}
      <nav className="landing-nav">
        <div className="landing-nav-inner">
          <div className="landing-brand">
            <Brain size={28} color="#4F46E5" />
            <span>OPERAIQ AI</span>
          </div>
          <div className="landing-nav-links">
            <a href="#features">Features</a>
            <a href="#stats">Stats</a>
            <a href="#testimonials">Reviews</a>
          </div>
          <div className="landing-nav-actions">
            <ThemeToggle />
            <button
              className="btn-landing-outline"
              onClick={() => navigate('/login')}
            >
              Sign In
            </button>
            <button
              className="btn-landing-primary"
              onClick={() => navigate('/login')}
            >
              Get Started <ArrowRight size={16} />
            </button>
          </div>
        </div>
      </nav>

      {/* ── Hero ── */}
      <section className="landing-hero">
        <div className="landing-hero-glow glow-1" />
        <div className="landing-hero-glow glow-2" />
        <div className="landing-hero-glow glow-3" />

        <div className="landing-hero-content">
          <div className="landing-hero-badge">
            <Zap size={14} />
            AI-Powered Operations Intelligence
          </div>
          <h1 className="landing-hero-title">
            <span className="landing-gradient-text">OPERAIQ AI</span>
            <br />
            Your AI COO for Smarter Business Decisions
          </h1>
          <p className="landing-hero-subtitle">
            OPERAIQ AI unifies your inventory, sales, invoices, and supplier
            data into a single intelligent platform — then gives you an AI COO
            that answers in plain English, 24/7.
          </p>
          <div className="landing-hero-actions">
            <button
              className="btn-landing-primary btn-xl"
              onClick={() => navigate('/login')}
            >
              Launch Dashboard <ArrowRight size={18} />
            </button>
            <button className="btn-landing-ghost btn-xl" onClick={() => navigate('/login')}>
              View Demo
            </button>
          </div>
          <div className="landing-hero-trust">
            <CheckCircle2 size={14} color="#10B981" />
            <span>No credit card required</span>
            <span className="trust-dot">·</span>
            <CheckCircle2 size={14} color="#10B981" />
            <span>SQLite demo ready</span>
            <span className="trust-dot">·</span>
            <Globe size={14} color="#10B981" />
            <span>Works offline</span>
          </div>
        </div>

        {/* Dashboard preview card */}
        <div className="landing-hero-preview">
          <div className="preview-card">
            <div className="preview-topbar">
              <div className="preview-dot red" />
              <div className="preview-dot yellow" />
              <div className="preview-dot green" />
              <span className="preview-url">business-brain · dashboard</span>
            </div>
            <div className="preview-body">
              <div className="preview-kpi-row">
                {[
                  { label: 'Revenue', val: '₹4.2L', delta: '+12%', up: true },
                  { label: 'Orders', val: '1,284', delta: '+8%', up: true },
                  { label: 'Alerts', val: '3', delta: '−2', up: false },
                ].map((k) => (
                  <div className="preview-kpi" key={k.label}>
                    <span className="preview-kpi-label">{k.label}</span>
                    <span className="preview-kpi-val">{k.val}</span>
                    <span className={`preview-kpi-delta ${k.up ? 'up' : 'down'}`}>{k.delta}</span>
                  </div>
                ))}
              </div>
              <div className="preview-chart">
                {[40, 65, 50, 80, 60, 90, 75, 95, 70, 100, 85, 110].map((h, i) => (
                  <div
                    key={i}
                    className="preview-bar"
                    style={{
                      height: `${h * 0.7}%`,
                      animationDelay: `${i * 60}ms`,
                    }}
                  />
                ))}
              </div>
              <div className="preview-ai-bubble">
                <BrainCircuit size={14} color="#4F46E5" />
                <span>"Your top product is running low. Restock by Thursday."</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ── Stats ── */}
      <section id="stats" className="landing-stats-section" ref={statsRef}>
        <div className="landing-stats-grid">
          <StatCard value={500} suffix="+" label="SMBs Onboarded" started={statsStarted} />
          <StatCard value={98} suffix="%" label="Uptime SLA" started={statsStarted} />
          <StatCard value={8} suffix="h" label="Saved Per Week" started={statsStarted} />
          <StatCard value={3} suffix="s" label="Avg AI Response" started={statsStarted} />
        </div>
      </section>

      {/* ── Features ── */}
      <section id="features" className="landing-features-section">
        <div className="landing-section-header">
          <span className="landing-section-tag">Everything You Need</span>
          <h2>One Platform. Every Insight.</h2>
          <p>Replace your spreadsheets, WhatsApp groups, and guesswork with AI-native operations.</p>
        </div>
        <div className="landing-features-grid">
          {FEATURES.map((f) => (
            <FeatureCard key={f.title} {...f} />
          ))}
        </div>
      </section>

      {/* ── Testimonials ── */}
      <section id="testimonials" className="landing-testimonials-section">
        <div className="landing-section-header">
          <span className="landing-section-tag">Trusted by Founders</span>
          <h2>Real Results, Real Businesses</h2>
        </div>
        <div className="landing-testimonials-grid">
          {TESTIMONIALS.map((t) => (
            <div className="landing-testimonial-card" key={t.name}>
              <div className="landing-testimonial-stars">
                {Array.from({ length: t.stars }).map((_, i) => (
                  <Star key={i} size={14} fill="#F59E0B" color="#F59E0B" />
                ))}
              </div>
              <p className="landing-testimonial-text">"{t.text}"</p>
              <div className="landing-testimonial-author">
                <div className="author-avatar">
                  {t.name[0]}
                </div>
                <div>
                  <div className="author-name">{t.name}</div>
                  <div className="author-role">{t.role}</div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* ── CTA Banner ── */}
      <section className="landing-cta-section">
        <div className="landing-cta-glow" />
        <h2>Ready to Hire Your AI COO?</h2>
        <p>Start for free. No setup required. Connects in minutes.</p>
        <button
          className="btn-landing-primary btn-xl"
          onClick={() => navigate('/login')}
        >
          Get Started Now <ArrowRight size={18} />
        </button>
      </section>

      {/* ── Footer ── */}
      <footer className="landing-footer">
        <div className="landing-brand" style={{ justifyContent: 'center' }}>
          <Brain size={20} color="#4F46E5" />
          <span>OPERAIQ AI</span>
        </div>
        <p>© 2026 OPERAIQ AI. Built for the Takeover Hackathon.</p>
      </footer>
    </div>
  );
};

export default Landing;
