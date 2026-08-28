import React, { useEffect, useState } from 'react';
import { api } from '../services/api';

export const HealthStatus: React.FC = () => {
  const [status, setStatus] = useState<string>('checking...');
  const [isOnline, setIsOnline] = useState<boolean>(false);

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const data = await api.getHealth();
        setStatus(data.status);
        setIsOnline(data.status === 'healthy' || data.status === 'ok');
      } catch {
        setStatus('offline');
        setIsOnline(false);
      }
    };

    fetchStatus();
    const interval = setInterval(fetchStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex items-center gap-2 text-xs font-semibold px-3 py-1.5 rounded-full bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700">
      <span className={`w-2 h-2 rounded-full ${isOnline ? 'bg-emerald-500 animate-pulse' : 'bg-rose-500'}`} />
      <span className="capitalize">{status}</span>
    </div>
  );
};
