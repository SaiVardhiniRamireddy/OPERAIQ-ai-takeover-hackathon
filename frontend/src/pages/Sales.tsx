import React, { useEffect, useState } from 'react';
import api from '../services/api';
import KPICard from '../components/KPICard';

const Sales: React.FC = () => {
  const [sales, setSales] = useState<any[]>([]);
  const [summary, setSummary] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchSales = async () => {
      try {
        const [salesRes, summaryRes] = await Promise.all([
          api.get('/sales'),
          api.get('/sales/analytics/summary')
        ]);
        setSales(salesRes.data);
        setSummary(summaryRes.data);
      } catch (error) {
        console.error('Failed to load sales data', error);
      } finally {
        setLoading(false);
      }
    };
    fetchSales();
  }, []);

  if (loading) return <div className="p-8"><div className="skeleton-loader" style={{height: 200}}></div></div>;

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Sales & POs</h1>
      </div>

      {summary && (
        <div className="kpi-grid">
          <KPICard title="Total Orders" value={summary.order_count} delta={5} />
          <KPICard title="Total Revenue" value={summary.total_revenue.toLocaleString('en-IN', {minimumFractionDigits: 2})} prefix="₹" delta={12} />
          <KPICard title="Avg Order Value" value={summary.avg_order_value.toLocaleString('en-IN', {minimumFractionDigits: 2})} prefix="₹" delta={-2} />
        </div>
      )}

      <div className="glass-panel" style={{ marginTop: '2rem' }}>
        <h3 style={{ marginBottom: '1rem' }}>Recent Sales</h3>
        <table style={{ width: '100%', textAlign: 'left', borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid var(--border-color)' }}>
              <th style={{ padding: '1rem', color: 'var(--text-muted)' }}>Date</th>
              <th style={{ padding: '1rem', color: 'var(--text-muted)' }}>Invoice #</th>
              <th style={{ padding: '1rem', color: 'var(--text-muted)' }}>Amount</th>
              <th style={{ padding: '1rem', color: 'var(--text-muted)' }}>Payment Method</th>
            </tr>
          </thead>
          <tbody>
            {sales.map((sale) => (
              <tr key={sale.id} style={{ borderBottom: '1px solid var(--border-color)' }}>
                <td style={{ padding: '1rem' }}>{new Date(sale.created_at).toLocaleDateString()} {new Date(sale.created_at).toLocaleTimeString()}</td>
                <td style={{ padding: '1rem' }}>{sale.invoice_number || 'N/A'}</td>
                <td style={{ padding: '1rem', color: 'var(--accent)' }}>₹{sale.total_amount.toLocaleString('en-IN')}</td>
                <td style={{ padding: '1rem', textTransform: 'capitalize' }}>{sale.payment_method || '-'}</td>
              </tr>
            ))}
            {sales.length === 0 && (
              <tr>
                <td colSpan={4} style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>No sales recorded yet.</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default Sales;
