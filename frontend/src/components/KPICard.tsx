import React from 'react';
import { TrendingUp, TrendingDown } from 'lucide-react';

interface KPICardProps {
  title: string;
  value: string | number;
  delta?: number;
  deltaType?: 'percentage' | 'absolute';
  prefix?: string;
  suffix?: string;
}

const KPICard: React.FC<KPICardProps> = ({ title, value, delta, deltaType = 'percentage', prefix = '', suffix = '' }) => {
  const isPositive = delta && delta > 0;
  const isNegative = delta && delta < 0;

  return (
    <div className="glass-panel kpi-card animate-fade-in">
      <div className="kpi-title">{title}</div>
      <div className="kpi-value">{prefix}{value}{suffix}</div>
      
      {delta !== undefined && (
        <div className={`kpi-delta ${isPositive ? 'delta-positive' : isNegative ? 'delta-negative' : ''}`}>
          {isPositive ? <TrendingUp size={16} /> : isNegative ? <TrendingDown size={16} /> : null}
          <span>{Math.abs(delta)}{deltaType === 'percentage' ? '%' : ''} vs last period</span>
        </div>
      )}
    </div>
  );
};

export default KPICard;
