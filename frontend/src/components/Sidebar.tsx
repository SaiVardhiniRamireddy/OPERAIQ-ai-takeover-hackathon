import React from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { 
  LayoutDashboard, 
  Package, 
  ShoppingCart, 
  FileText, 
  MessageCircle, 
  BrainCircuit, 
  AlertTriangle,
  Settings,
  LogOut,
  Brain
} from 'lucide-react';
import { logout, getRole } from '../services/auth';
import ThemeToggle from './ThemeToggle';

const Sidebar: React.FC = () => {
  const role = getRole() || 'staff';
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="sidebar">
      <div className="sidebar-logo">
        <Brain className="icon" size={28} />
        <span>OPERAIQ AI</span>
      </div>

      <nav className="nav-menu">
        <NavLink to="/dashboard" className={({isActive}) => `nav-item ${isActive ? 'active' : ''}`}>
          <LayoutDashboard size={20} />
          <span>Dashboard</span>
        </NavLink>

        {(role === 'manager' || role === 'admin') && (
          <>
            <NavLink to="/products" className={({isActive}) => `nav-item ${isActive ? 'active' : ''}`}>
              <Package size={20} />
              <span>Inventory</span>
            </NavLink>
            <NavLink to="/sales" className={({isActive}) => `nav-item ${isActive ? 'active' : ''}`}>
              <ShoppingCart size={20} />
              <span>Sales & POs</span>
            </NavLink>
            <NavLink to="/invoices" className={({isActive}) => `nav-item ${isActive ? 'active' : ''}`}>
              <FileText size={20} />
              <span>Invoices</span>
            </NavLink>
            <NavLink to="/whatsapp" className={({isActive}) => `nav-item ${isActive ? 'active' : ''}`}>
              <MessageCircle size={20} />
              <span>WhatsApp</span>
            </NavLink>
          </>
        )}

        <NavLink to="/chat" className={({isActive}) => `nav-item ${isActive ? 'active' : ''}`}>
          <BrainCircuit size={20} />
          <span>AI COO Chat</span>
        </NavLink>

        {role === 'admin' && (
          <>
            <NavLink to="/fraud" className={({isActive}) => `nav-item ${isActive ? 'active' : ''}`}>
              <AlertTriangle size={20} />
              <span>Fraud Alerts</span>
            </NavLink>
            <NavLink to="/settings" className={({isActive}) => `nav-item ${isActive ? 'active' : ''}`}>
              <Settings size={20} />
              <span>Settings</span>
            </NavLink>
          </>
        )}
      </nav>

      <div className="user-profile-badge">
        <div className="info">
          <span className="name">User</span>
          <span className="role">{role}</span>
        </div>
        <ThemeToggle />
        <button onClick={handleLogout} className="btn-icon" style={{ marginLeft: 'auto', color: 'var(--text-muted)' }}>
          <LogOut size={18} />
        </button>
      </div>
    </div>
  );
};

export default Sidebar;
