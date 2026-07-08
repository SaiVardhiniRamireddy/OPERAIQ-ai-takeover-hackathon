import React, { useState } from 'react';
import { User, Lock, Bell, Settings as SettingsIcon } from 'lucide-react';
import { getRole } from '../services/auth';

const Settings: React.FC = () => {
  const role = getRole() || 'staff';
  const [activeTab, setActiveTab] = useState('profile');
  const [isSaving, setIsSaving] = useState(false);
  const [isSaved, setIsSaved] = useState(false);
  
  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    setTimeout(() => {
      setIsSaving(false);
      setIsSaved(true);
      setTimeout(() => setIsSaved(false), 2000);
    }, 500);
  };

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Settings</h1>
      </div>

      <div style={{ display: 'flex', gap: '2rem', flexWrap: 'wrap' }}>
        <div style={{ width: '250px', flexShrink: 0 }}>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
            <button onClick={() => setActiveTab('profile')} style={{ textAlign: 'left', padding: '1rem', borderRadius: 'var(--radius-md)', background: activeTab === 'profile' ? 'var(--primary-light)' : 'transparent', color: activeTab === 'profile' ? 'var(--primary)' : 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: '0.75rem', border: 'none', cursor: 'pointer', width: '100%' }}>
              <User size={18} /> Profile Details
            </button>
            <button onClick={() => setActiveTab('security')} style={{ textAlign: 'left', padding: '1rem', borderRadius: 'var(--radius-md)', background: activeTab === 'security' ? 'var(--primary-light)' : 'transparent', color: activeTab === 'security' ? 'var(--primary)' : 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: '0.75rem', border: 'none', cursor: 'pointer', width: '100%' }}>
              <Lock size={18} /> Security
            </button>
            <button onClick={() => setActiveTab('notifications')} style={{ textAlign: 'left', padding: '1rem', borderRadius: 'var(--radius-md)', background: activeTab === 'notifications' ? 'var(--primary-light)' : 'transparent', color: activeTab === 'notifications' ? 'var(--primary)' : 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: '0.75rem', border: 'none', cursor: 'pointer', width: '100%' }}>
              <Bell size={18} /> Notifications
            </button>
            {role === 'admin' && (
              <button onClick={() => setActiveTab('system')} style={{ textAlign: 'left', padding: '1rem', borderRadius: 'var(--radius-md)', background: activeTab === 'system' ? 'var(--primary-light)' : 'transparent', color: activeTab === 'system' ? 'var(--primary)' : 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: '0.75rem', border: 'none', cursor: 'pointer', width: '100%' }}>
                <SettingsIcon size={18} /> System Config
              </button>
            )}
          </div>
        </div>

        <div style={{ flex: 1, minWidth: '300px' }}>
          <div className="glass-panel">
            <h3 style={{ marginBottom: '1.5rem', color: 'var(--text-primary)' }}>
              {activeTab === 'profile' && 'Profile Information'}
              {activeTab === 'security' && 'Change Password'}
              {activeTab === 'notifications' && 'Notification Preferences'}
              {activeTab === 'system' && 'System Configuration'}
            </h3>
            
            <form onSubmit={handleSave} style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
              {activeTab === 'profile' && (
                <>
                  <div>
                    <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-muted)' }}>Full Name</label>
                    <input type="text" defaultValue="Admin User" style={{ width: '100%', padding: '0.75rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)', background: 'var(--bg-base)', color: 'var(--text-primary)' }} />
                  </div>
                  <div>
                    <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-muted)' }}>Email Address</label>
                    <input type="email" defaultValue="admin@demo.com" style={{ width: '100%', padding: '0.75rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)', background: 'var(--bg-base)', color: 'var(--text-primary)' }} />
                  </div>
                </>
              )}
              
              {activeTab === 'security' && (
                <>
                  <div>
                    <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-muted)' }}>Current Password</label>
                    <input type="password" style={{ width: '100%', padding: '0.75rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)', background: 'var(--bg-base)', color: 'var(--text-primary)' }} />
                  </div>
                  <div>
                    <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-muted)' }}>New Password</label>
                    <input type="password" style={{ width: '100%', padding: '0.75rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)', background: 'var(--bg-base)', color: 'var(--text-primary)' }} />
                  </div>
                </>
              )}

              {activeTab === 'notifications' && (
                <>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingBottom: '1rem', borderBottom: '1px solid var(--border-color)' }}>
                      <div>
                        <div style={{ fontWeight: 500, color: 'var(--text-primary)' }}>Email Notifications</div>
                        <div style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>Receive daily summaries and critical alerts via email.</div>
                      </div>
                      <input type="checkbox" defaultChecked style={{ width: '1.25rem', height: '1.25rem', accentColor: 'var(--primary)' }} />
                    </div>
                    
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingBottom: '1rem', borderBottom: '1px solid var(--border-color)' }}>
                      <div>
                        <div style={{ fontWeight: 500, color: 'var(--text-primary)' }}>WhatsApp Alerts</div>
                        <div style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>Get instant notifications for fraud alerts and low inventory.</div>
                      </div>
                      <input type="checkbox" defaultChecked style={{ width: '1.25rem', height: '1.25rem', accentColor: 'var(--primary)' }} />
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                      <div>
                        <div style={{ fontWeight: 500, color: 'var(--text-primary)' }}>Browser Push Notifications</div>
                        <div style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>Stay updated while the application is open.</div>
                      </div>
                      <input type="checkbox" style={{ width: '1.25rem', height: '1.25rem', accentColor: 'var(--primary)' }} />
                    </div>
                  </div>
                </>
              )}

              {activeTab === 'system' && (
                <>
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
                    <div>
                      <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-muted)' }}>AI Assistant Model</label>
                      <select style={{ width: '100%', padding: '0.75rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)', background: 'var(--bg-base)', color: 'var(--text-primary)' }}>
                        <option>Gemini 1.5 Pro</option>
                        <option>GPT-4o</option>
                        <option>Claude 3.5 Sonnet</option>
                      </select>
                    </div>
                    <div>
                      <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-muted)' }}>Fraud Detection Sensitivity</label>
                      <select defaultValue="High" style={{ width: '100%', padding: '0.75rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)', background: 'var(--bg-base)', color: 'var(--text-primary)' }}>
                        <option>Low (Fewer alerts)</option>
                        <option>Medium (Balanced)</option>
                        <option>High (Most secure)</option>
                      </select>
                    </div>
                    <div>
                      <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-muted)' }}>Default Auto-reorder Point (%)</label>
                      <input type="number" defaultValue="20" style={{ width: '100%', padding: '0.75rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)', background: 'var(--bg-base)', color: 'var(--text-primary)' }} />
                    </div>
                    <div>
                      <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-muted)' }}>System Timezone</label>
                      <select style={{ width: '100%', padding: '0.75rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)', background: 'var(--bg-base)', color: 'var(--text-primary)' }}>
                        <option>UTC (Universal Time Coordinated)</option>
                        <option>EST (Eastern Standard Time)</option>
                        <option>PST (Pacific Standard Time)</option>
                        <option>IST (Indian Standard Time)</option>
                      </select>
                    </div>
                  </div>
                </>
              )}

              <button type="submit" className="btn-landing-primary" style={{ alignSelf: 'flex-start', padding: '0.75rem 1.5rem', marginTop: '1rem', background: isSaved ? '#10b981' : undefined, borderColor: isSaved ? '#10b981' : undefined }} disabled={isSaving || isSaved}>
                {isSaving ? 'Saving...' : isSaved ? 'Saved ✓' : 'Save Changes'}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Settings;
