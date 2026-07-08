import React, { useEffect, useState } from 'react';
import KPICard from '../components/KPICard';
import api from '../services/api';
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell
} from 'recharts';
import { TrendingUp, ShoppingCart, DollarSign, Package, AlertTriangle } from 'lucide-react';

const Dashboard: React.FC = () => {
  const [analytics, setAnalytics] = useState<any>({ order_count: 0, total_revenue: 0, avg_order_value: 0 });
  const [salesData, setSalesData] = useState<any[]>([]);
  const [inventoryStats, setInventoryStats] = useState<any>({ total: 0, low: 0, value: 0 });
  const [loading, setLoading] = useState(true);
  const [errors, setErrors] = useState<string[]>([]);

  useEffect(() => {
    const fetchDashboardData = async () => {
      const errs: string[] = [];

      // Fetch sales summary
      try {
        const summaryRes = await api.get('/sales/analytics/summary');
        setAnalytics(summaryRes.data);
      } catch (err) {
        console.error('Sales summary failed', err);
        errs.push('Sales summary');
      }

      // Fetch recent sales for chart
      try {
        const salesRes = await api.get('/sales');
        setSalesData(salesRes.data.slice(0, 10).reverse());
      } catch (err) {
        console.error('Sales list failed', err);
      }

      // Fetch inventory
      try {
        const invRes = await api.get('/inventory');
        const inv = invRes.data;
        setInventoryStats({
          total: inv.length,
          low: inv.filter((i: any) => i.is_low).length,
          value: inv.reduce((sum: number, i: any) => sum + ((i.quantity_on_hand || 0) * (i.cost_price || 0)), 0),
        });
      } catch (err) {
        console.error('Inventory fetch failed', err);
        errs.push('Inventory data');
      }

      setErrors(errs);
      setLoading(false);
    };

    fetchDashboardData();
  }, []);

  if (loading) {
    return (
      <div>
        <div className="page-header">
          <h1 className="page-title">Executive Dashboard</h1>
        </div>
        <div className="kpi-grid">
          {[1, 2, 3, 4].map(i => (
            <div key={i} className="glass-panel kpi-card">
              <div className="skeleton-loader" style={{ height: 20, width: '60%', marginBottom: '1rem' }} />
              <div className="skeleton-loader" style={{ height: 40, width: '80%' }} />
            </div>
          ))}
        </div>
        <div className="skeleton-loader" style={{ height: 300, marginTop: '1.5rem', borderRadius: '0.75rem' }} />
      </div>
    );
  }

  const pieData = [
    { name: 'Healthy', value: Math.max(0, inventoryStats.total - inventoryStats.low) },
    { name: 'Low Stock', value: inventoryStats.low },
  ];

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Executive Dashboard</h1>
      </div>

      {errors.length > 0 && (
        <div style={{
          display: 'flex', alignItems: 'center', gap: '0.5rem',
          background: 'var(--warning-light)', border: '1px solid var(--warning)',
          color: 'var(--warning)', padding: '0.75rem 1rem',
          borderRadius: 'var(--radius-md)', marginBottom: '1.5rem', fontSize: '0.875rem'
        }}>
          <AlertTriangle size={16} />
          Some data could not be loaded: {errors.join(', ')}. Check the backend is running.
        </div>
      )}

      <div className="kpi-grid">
        <KPICard
          title="Total Revenue"
          value={`₹${analytics.total_revenue.toLocaleString('en-IN', { minimumFractionDigits: 2 })}`}
          delta={12.5}
        />
        <KPICard
          title="Total Orders"
          value={analytics.order_count}
          delta={-2.4}
        />
        <KPICard
          title="Avg Order Value"
          value={`₹${analytics.avg_order_value.toLocaleString('en-IN', { minimumFractionDigits: 2 })}`}
          delta={5.1}
        />
        <KPICard
          title="Low Stock Items"
          value={inventoryStats.low}
          delta={inventoryStats.low > 5 ? -100 : 0}
          deltaType="absolute"
        />
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '1.5rem', marginBottom: '2rem' }}>
        <div className="glass-panel animate-fade-in stagger-1">
          <h3 style={{ marginBottom: '1.5rem', color: 'var(--text-secondary)' }}>Recent Revenue Trend</h3>
          {salesData.length === 0 ? (
            <div style={{ height: 300, display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)', flexDirection: 'column', gap: '0.5rem' }}>
              <TrendingUp size={40} opacity={0.3} />
              <span>No sales data yet</span>
            </div>
          ) : (
            <div style={{ height: '300px' }}>
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={salesData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" vertical={false} />
                  <XAxis
                    dataKey="created_at"
                    stroke="var(--text-muted)"
                    tickFormatter={(val) => new Date(val).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })}
                  />
                  <YAxis stroke="var(--text-muted)" tickFormatter={(val) => `₹${val}`} />
                  <Tooltip
                    contentStyle={{ backgroundColor: 'var(--bg-surface-elevated)', borderColor: 'var(--border-color)' }}
                    itemStyle={{ color: 'var(--text-primary)' }}
                    formatter={(val: any) => [`₹${Number(val).toLocaleString('en-IN')}`, 'Revenue']}
                  />
                  <Line type="monotone" dataKey="total_amount" stroke="var(--primary)" strokeWidth={3} dot={{ r: 4, fill: 'var(--bg-surface)' }} activeDot={{ r: 6 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <div className="glass-panel animate-fade-in stagger-2" style={{ display: 'flex', flexDirection: 'column' }}>
          <h3 style={{ marginBottom: '1.5rem', color: 'var(--text-secondary)' }}>Inventory Health</h3>
          {inventoryStats.total === 0 ? (
            <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)', flexDirection: 'column', gap: '0.5rem' }}>
              <Package size={40} opacity={0.3} />
              <span>No inventory data</span>
            </div>
          ) : (
            <>
              <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <ResponsiveContainer width="100%" height={220}>
                  <PieChart>
                    <Pie
                      data={pieData}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={80}
                      paddingAngle={5}
                      dataKey="value"
                    >
                      <Cell fill="var(--accent)" />
                      <Cell fill="var(--warning)" />
                    </Pie>
                    <Tooltip
                      contentStyle={{ backgroundColor: 'var(--bg-surface-elevated)', borderColor: 'var(--border-color)', borderRadius: 'var(--radius-md)' }}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <div style={{ textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.875rem', marginTop: '0.5rem' }}>
                <div style={{ display: 'flex', justifyContent: 'center', gap: '1rem', marginBottom: '0.5rem' }}>
                  <span style={{ display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                    <span style={{ width: 10, height: 10, borderRadius: '50%', background: 'var(--accent)', display: 'inline-block' }} />
                    Healthy ({inventoryStats.total - inventoryStats.low})
                  </span>
                  <span style={{ display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                    <span style={{ width: 10, height: 10, borderRadius: '50%', background: 'var(--warning)', display: 'inline-block' }} />
                    Low Stock ({inventoryStats.low})
                  </span>
                </div>
                Total Value: <strong style={{ color: 'var(--text-primary)' }}>₹{inventoryStats.value.toLocaleString('en-IN')}</strong>
              </div>
            </>
          )}
        </div>
      </div>

      {/* Recent Sales Table */}
      {salesData.length > 0 && (
        <div className="glass-panel animate-fade-in stagger-3">
          <h3 style={{ marginBottom: '1rem', color: 'var(--text-secondary)' }}>Recent Sales</h3>
          <table style={{ width: '100%', textAlign: 'left', borderCollapse: 'collapse' }}>
            <thead>
              <tr>
                <th>Date</th>
                <th>Invoice #</th>
                <th>Amount</th>
                <th>Payment</th>
              </tr>
            </thead>
            <tbody>
              {salesData.slice(-5).reverse().map((sale) => (
                <tr key={sale.id}>
                  <td>{new Date(sale.created_at).toLocaleDateString()}</td>
                  <td>{sale.invoice_number || '—'}</td>
                  <td style={{ color: 'var(--accent)', fontWeight: 600 }}>₹{sale.total_amount.toLocaleString('en-IN')}</td>
                  <td style={{ textTransform: 'capitalize' }}>{sale.payment_method || '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default Dashboard;
