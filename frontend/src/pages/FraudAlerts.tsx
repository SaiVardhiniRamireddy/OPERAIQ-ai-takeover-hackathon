import React, { useEffect, useState } from 'react';
import api from '../services/api';
import { AlertTriangle, CheckCircle, XCircle } from 'lucide-react';

const FraudAlerts: React.FC = () => {
  const [logs, setLogs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchLogs = async () => {
    try {
      setLoading(true);
      const res = await api.get('/fraud?status=all');
      setLogs(res.data);
    } catch (err) {
      console.error('Failed to load fraud logs', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLogs();
  }, []);

  const handleResolve = async (id: string, status: 'resolved' | 'false_positive') => {
    try {
      await api.patch(`/fraud/${id}/resolve`, { status });
      fetchLogs();
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to resolve fraud log');
    }
  };

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Fraud Alerts</h1>
      </div>

      {loading ? (
        <div className="p-8"><div className="skeleton-loader" style={{height: 200}}></div></div>
      ) : (
        <div className="glass-panel" style={{ marginTop: '2rem' }}>
          <h3 style={{ marginBottom: '1rem' }}>Detected Anomalies</h3>
          <table style={{ width: '100%', textAlign: 'left', borderCollapse: 'collapse' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--border-color)' }}>
                <th style={{ padding: '1rem', color: 'var(--text-muted)' }}>Date</th>
                <th style={{ padding: '1rem', color: 'var(--text-muted)' }}>Description</th>
                <th style={{ padding: '1rem', color: 'var(--text-muted)' }}>Severity</th>
                <th style={{ padding: '1rem', color: 'var(--text-muted)' }}>Status</th>
                <th style={{ padding: '1rem', color: 'var(--text-muted)' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((log) => (
                <tr key={log.id} style={{ borderBottom: '1px solid var(--border-color)' }}>
                  <td style={{ padding: '1rem' }}>{new Date(log.created_at).toLocaleDateString()}</td>
                  <td style={{ padding: '1rem' }}>
                    <div style={{ fontWeight: 600 }}>{log.event_type}</div>
                    <div style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>{log.description}</div>
                  </td>
                  <td style={{ padding: '1rem' }}>
                    <span style={{ 
                      padding: '0.2rem 0.5rem', 
                      borderRadius: '1rem', 
                      background: log.severity === 'high' ? 'var(--danger)' : log.severity === 'medium' ? 'var(--warning)' : 'var(--primary)',
                      color: '#fff',
                      fontSize: '0.75rem',
                      textTransform: 'uppercase'
                    }}>
                      {log.severity}
                    </span>
                  </td>
                  <td style={{ padding: '1rem', textTransform: 'capitalize' }}>
                    <span style={{ 
                      color: log.status === 'open' ? 'var(--warning)' : 'var(--accent)'
                    }}>
                      {log.status.replace('_', ' ')}
                    </span>
                  </td>
                  <td style={{ padding: '1rem' }}>
                    {log.status === 'open' ? (
                      <div style={{ display: 'flex', gap: '0.5rem' }}>
                        <button 
                          onClick={() => handleResolve(log.id, 'resolved')}
                          style={{ padding: '0.2rem 0.5rem', background: 'var(--accent-light)', color: 'var(--accent)', borderRadius: 'var(--radius-sm)' }}
                          title="Resolve"
                        >
                          <CheckCircle size={16} />
                        </button>
                        <button 
                          onClick={() => handleResolve(log.id, 'false_positive')}
                          style={{ padding: '0.2rem 0.5rem', background: 'var(--text-muted)', color: '#fff', borderRadius: 'var(--radius-sm)' }}
                          title="Mark False Positive"
                        >
                          <XCircle size={16} />
                        </button>
                      </div>
                    ) : (
                      <span style={{ color: 'var(--text-muted)' }}>-</span>
                    )}
                  </td>
                </tr>
              ))}
              {logs.length === 0 && (
                <tr>
                  <td colSpan={5} style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>
                    <AlertTriangle size={32} style={{ margin: '0 auto 1rem', opacity: 0.5 }} />
                    No fraud alerts found. Your business is safe.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default FraudAlerts;
