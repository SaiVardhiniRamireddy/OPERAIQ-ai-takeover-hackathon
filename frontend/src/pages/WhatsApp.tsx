import React, { useEffect, useState, useRef } from 'react';
import api from '../services/api';
import { Upload } from 'lucide-react';
import KPICard from '../components/KPICard';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts';

const WhatsApp: React.FC = () => {
  const [messages, setMessages] = useState<any[]>([]);
  const [analytics, setAnalytics] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [msgRes, statsRes] = await Promise.all([
        api.get('/whatsapp/messages'),
        api.get('/whatsapp/analytics')
      ]);
      setMessages(msgRes.data);
      setAnalytics(statsRes.data);
    } catch (err) {
      console.error('Failed to load WhatsApp data', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);
    setUploading(true);
    try {
      await api.post('/whatsapp/import', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      alert('Import successful!');
      fetchData();
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Import failed');
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const sentimentData = analytics ? Object.entries(analytics.sentiment).map(([k, v]) => ({ name: k, value: v })) : [];
  const intentData = analytics ? Object.entries(analytics.intent).map(([k, v]) => ({ name: k, value: v })) : [];

  const SENTIMENT_COLORS: any = { positive: 'var(--accent)', neutral: 'var(--primary)', negative: 'var(--danger)' };
  const INTENT_COLORS: any = { order: 'var(--accent)', inquiry: 'var(--primary)', complaint: 'var(--warning)' };

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">WhatsApp Intelligence</h1>
        <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
          <input 
            type="file" 
            accept=".txt" 
            style={{ display: 'none' }} 
            ref={fileInputRef} 
            onChange={handleFileUpload} 
          />
          <button 
            className="btn-landing-primary" 
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading}
            style={{ padding: '0.5rem 1rem', display: 'flex', alignItems: 'center', gap: '0.5rem', borderRadius: 'var(--radius-md)' }}
          >
            <Upload size={16} />
            {uploading ? 'Importing...' : 'Import Chat Export'}
          </button>
        </div>
      </div>

      {loading ? (
        <div className="p-8"><div className="skeleton-loader" style={{height: 200}}></div></div>
      ) : (
        <>
          <div className="kpi-grid">
            <KPICard 
              title="Total Messages" 
              value={messages.length} 
              delta={0} 
            />
            <KPICard 
              title="Detected Orders" 
              value={analytics?.intent?.order || 0} 
              delta={0} 
            />
            <KPICard 
              title="Complaints" 
              value={analytics?.intent?.complaint || 0} 
              delta={0} 
            />
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', marginTop: '2rem' }}>
            <div className="glass-panel">
              <h3 style={{ marginBottom: '1rem', color: 'var(--text-secondary)' }}>Sentiment Analysis</h3>
              <div style={{ height: '250px' }}>
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={sentimentData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80} label>
                      {sentimentData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={SENTIMENT_COLORS[entry.name] || 'var(--text-muted)'} />
                      ))}
                    </Pie>
                    <Tooltip contentStyle={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-color)' }} />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="glass-panel">
              <h3 style={{ marginBottom: '1rem', color: 'var(--text-secondary)' }}>Intent Breakdown</h3>
              <div style={{ height: '250px' }}>
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={intentData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80} label>
                      {intentData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={INTENT_COLORS[entry.name] || 'var(--text-muted)'} />
                      ))}
                    </Pie>
                    <Tooltip contentStyle={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-color)' }} />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="glass-panel" style={{ marginTop: '2rem' }}>
            <h3 style={{ marginBottom: '1rem', color: 'var(--text-secondary)' }}>Recent Parsed Messages</h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', maxHeight: '400px', overflowY: 'auto' }}>
              {messages.map((msg) => (
                <div key={msg.id} style={{ padding: '1rem', background: 'var(--bg-surface-elevated)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                    <span style={{ fontWeight: 600, color: 'var(--primary)' }}>{msg.sender}</span>
                    <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{new Date(msg.timestamp).toLocaleString()}</span>
                  </div>
                  <p style={{ margin: '0.5rem 0', color: 'var(--text-primary)' }}>{msg.content}</p>
                  <div style={{ display: 'flex', gap: '0.5rem', fontSize: '0.8rem', flexWrap: 'wrap' }}>
                    <span style={{ background: SENTIMENT_COLORS[msg.sentiment], color: '#fff', padding: '0.1rem 0.5rem', borderRadius: '1rem', display: 'flex', alignItems: 'center', gap: '0.2rem' }}>
                       {msg.sentiment} ({msg.sentiment_score.toFixed(2)})
                    </span>
                    <span style={{ background: 'var(--bg-surface)', border: `1px solid ${INTENT_COLORS[msg.extracted_intent] || 'var(--border-color)'}`, color: 'var(--text-primary)', padding: '0.1rem 0.5rem', borderRadius: '1rem' }}>
                      {msg.extracted_intent}
                    </span>
                    {msg.extracted_items && Object.keys(msg.extracted_items).length > 0 && (
                      <span style={{ color: 'var(--text-muted)', display: 'flex', alignItems: 'center', padding: '0.1rem 0.5rem' }}>
                        Items: {JSON.stringify(msg.extracted_items)}
                      </span>
                    )}
                  </div>
                </div>
              ))}
              {messages.length === 0 && (
                <div style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '2rem' }}>
                  No messages imported yet. Upload a WhatsApp chat export (.txt).
                </div>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
};

export default WhatsApp;
