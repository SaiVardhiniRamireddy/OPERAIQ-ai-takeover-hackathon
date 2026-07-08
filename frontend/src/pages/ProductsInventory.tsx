import React, { useEffect, useState } from 'react';
import api from '../services/api';
import { Package, Search, Plus } from 'lucide-react';

const ProductsInventory: React.FC = () => {
  const [inventory, setInventory] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');

  useEffect(() => {
    api.get('/inventory').then(res => {
      setInventory(res.data);
      setLoading(false);
    });
  }, []);

  const filtered = inventory.filter(item => 
    item.name.toLowerCase().includes(search.toLowerCase()) || 
    item.sku.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Inventory Management</h1>
          <p style={{ color: 'var(--text-muted)', marginTop: '0.25rem' }}>Track stock levels and reorder points</p>
        </div>
        <button className="btn btn-primary">
          <Plus size={18} /> New Product
        </button>
      </div>

      <div className="glass-panel" style={{ padding: '0', overflow: 'hidden' }}>
        <div style={{ padding: '1.5rem', borderBottom: '1px solid var(--border-color)', display: 'flex', gap: '1rem' }}>
          <div style={{ position: 'relative', width: '300px' }}>
            <Search size={18} style={{ position: 'absolute', left: '1rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input 
              type="text" 
              className="form-input" 
              placeholder="Search SKU or Name..." 
              style={{ paddingLeft: '2.5rem' }}
              value={search}
              onChange={e => setSearch(e.target.value)}
            />
          </div>
        </div>

        <div className="table-container">
          {loading ? (
            <div style={{ padding: '2rem', textAlign: 'center' }}>Loading...</div>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>SKU</th>
                  <th>Product Name</th>
                  <th>Category</th>
                  <th style={{ textAlign: 'right' }}>Cost</th>
                  <th style={{ textAlign: 'right' }}>Price</th>
                  <th style={{ textAlign: 'center' }}>On Hand</th>
                  <th style={{ textAlign: 'center' }}>Status</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((item, i) => (
                  <tr key={item.product_id} className={`animate-fade-in stagger-${(i % 4) + 1}`}>
                    <td style={{ fontFamily: 'monospace', color: 'var(--text-secondary)' }}>{item.sku}</td>
                    <td style={{ fontWeight: 500 }}>{item.name}</td>
                    <td><span className="badge" style={{ background: 'var(--bg-surface-elevated)' }}>{item.category}</span></td>
                    <td style={{ textAlign: 'right' }}>${item.cost_price.toFixed(2)}</td>
                    <td style={{ textAlign: 'right' }}>${item.selling_price.toFixed(2)}</td>
                    <td style={{ textAlign: 'center', fontWeight: 600 }}>{item.quantity_on_hand}</td>
                    <td style={{ textAlign: 'center' }}>
                      {item.is_low ? (
                        <span className="badge badge-warning">Low Stock</span>
                      ) : (
                        <span className="badge badge-success">Healthy</span>
                      )}
                    </td>
                  </tr>
                ))}
                {filtered.length === 0 && (
                  <tr>
                    <td colSpan={7} style={{ textAlign: 'center', padding: '3rem' }}>
                      <Package size={32} style={{ color: 'var(--text-muted)', margin: '0 auto 1rem' }} />
                      <p style={{ color: 'var(--text-secondary)' }}>No products found.</p>
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  );
};

export default ProductsInventory;
