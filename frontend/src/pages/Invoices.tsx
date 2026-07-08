import React, { useState, useEffect } from 'react';
import api from '../services/api';
import { Upload, FileText, AlertCircle, CheckCircle2, Clock } from 'lucide-react';

const Invoices: React.FC = () => {
  const [invoices, setInvoices] = useState<any[]>([]);
  const [uploading, setUploading] = useState(false);

  const fetchInvoices = () => {
    api.get('/invoices').then(res => setInvoices(res.data));
  };

  useEffect(() => {
    fetchInvoices();
    // Poll for OCR updates every 5 seconds
    const interval = setInterval(fetchInvoices, 5000);
    return () => clearInterval(interval);
  }, []);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    setUploading(true);
    try {
      await api.post('/invoices/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      fetchInvoices();
    } catch (err: any) {
      const detail = err?.response?.data?.detail || err.message || 'Upload failed';
      alert(`Upload failed: ${detail}`);
    } finally {
      setUploading(false);
      e.target.value = '';
    }
  };

  const getStatusBadge = (status: string, flagged: boolean) => {
    if (flagged) return <span className="badge badge-danger"><AlertCircle size={12} style={{marginRight:'4px'}}/> Flagged</span>;
    switch(status) {
      case 'completed': return <span className="badge badge-success"><CheckCircle2 size={12} style={{marginRight:'4px'}}/> Extracted</span>;
      case 'processing': return <span className="badge badge-warning"><Clock size={12} style={{marginRight:'4px'}}/> OCR Running</span>;
      case 'failed': return <span className="badge badge-danger">Failed</span>;
      default: return <span className="badge badge-info">Pending</span>;
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Invoice Processing</h1>
          <p style={{ color: 'var(--text-muted)', margin: '0.25rem 0 0 0' }}>Upload invoices for automated OCR extraction and fraud detection</p>
        </div>
        
        <div>
          <input 
            type="file" 
            id="invoice-upload" 
            style={{ display: 'none' }} 
            accept="application/pdf,image/jpeg,image/png"
            onChange={handleFileUpload}
          />
          <label htmlFor="invoice-upload" className="btn btn-primary" style={{ cursor: uploading ? 'wait' : 'pointer' }}>
            <Upload size={18} /> {uploading ? 'Uploading...' : 'Upload Invoice'}
          </label>
        </div>
      </div>

      <div className="glass-panel" style={{ padding: 0, overflow: 'hidden' }}>
        <table style={{ width: '100%' }}>
          <thead>
            <tr>
              <th>File</th>
              <th>Date Uploaded</th>
              <th>Extracted Vendor</th>
              <th style={{ textAlign: 'right' }}>Amount</th>
              <th style={{ textAlign: 'center' }}>Status</th>
            </tr>
          </thead>
          <tbody>
            {invoices.map((inv) => (
              <tr key={inv.id}>
                <td>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                    <div style={{ padding: '0.5rem', background: 'var(--bg-surface)', borderRadius: 'var(--radius-sm)', color: 'var(--primary)' }}>
                      <FileText size={20} />
                    </div>
                    <div>
                      <div style={{ fontWeight: 500, fontSize: '0.875rem' }}>{inv.file_name}</div>
                      <a href={`http://127.0.0.1:8000${inv.file_url}`} target="_blank" rel="noreferrer" style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                        View Original ↗
                      </a>
                    </div>
                  </div>
                </td>
                <td style={{ color: 'var(--text-secondary)' }}>
                  {new Date(inv.created_at).toLocaleDateString()}
                </td>
                <td style={{ fontWeight: 500 }}>
                  {inv.vendor_name || <span style={{ color: 'var(--text-muted)', fontStyle: 'italic' }}>Pending...</span>}
                </td>
                <td style={{ textAlign: 'right', fontWeight: 600 }}>
                  {inv.total_amount ? `$${inv.total_amount.toFixed(2)}` : '-'}
                </td>
                <td style={{ textAlign: 'center' }}>
                  {getStatusBadge(inv.ocr_status, inv.is_flagged)}
                </td>
              </tr>
            ))}
            {invoices.length === 0 && (
              <tr>
                <td colSpan={5} style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-muted)' }}>
                  No invoices uploaded yet.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default Invoices;
