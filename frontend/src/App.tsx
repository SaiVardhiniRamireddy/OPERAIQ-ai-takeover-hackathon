import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import ProtectedRoute from './components/ProtectedRoute';

import Landing from './pages/Landing';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import ProductsInventory from './pages/ProductsInventory';
import Invoices from './pages/Invoices';
import AIChat from './pages/AIChat';
import Sales from './pages/Sales';
import WhatsApp from './pages/WhatsApp';
import FraudAlerts from './pages/FraudAlerts';
import Settings from './pages/Settings';

// Import landing + login styles
import './styles/landing.css';

// Placeholder for un-implemented pages to avoid breaking
const Placeholder = ({ title }: { title: string }) => (
  <div className="p-8 text-center" style={{ marginTop: '4rem' }}>
    <h2 style={{ color: 'var(--text-muted)' }}>{title} Page</h2>
    <p style={{ color: 'var(--text-secondary)' }}>This module is currently under development.</p>
  </div>
);

const App: React.FC = () => {
  return (
    <BrowserRouter>
      <Routes>
        {/* ── Public routes ── */}
        <Route path="/" element={<Landing />} />
        <Route path="/login" element={<Login />} />

        {/* ── Authenticated routes ── */}
        <Route element={<ProtectedRoute />}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/chat" element={<AIChat />} />
          <Route path="/reports" element={<Placeholder title="Reports" />} />
        </Route>

        {/* ── Manager & Admin Routes ── */}
        <Route element={<ProtectedRoute allowedRoles={['manager', 'admin']} />}>
          <Route path="/products" element={<ProductsInventory />} />
          <Route path="/sales" element={<Sales />} />
          <Route path="/invoices" element={<Invoices />} />
          <Route path="/whatsapp" element={<WhatsApp />} />
        </Route>

        {/* ── Admin Routes ── */}
        <Route element={<ProtectedRoute allowedRoles={['admin']} />}>
          <Route path="/fraud" element={<FraudAlerts />} />
          <Route path="/settings" element={<Settings />} />
        </Route>

        {/* ── Fallback ── */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
};

export default App;
