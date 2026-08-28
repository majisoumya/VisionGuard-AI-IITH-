import React, { useState } from 'react';
import { ThemeProvider } from './context/ThemeContext';
import { Navbar } from './components/Navbar';
import { AnalyzePage } from './pages/AnalyzePage';
import { BatchPage } from './pages/BatchPage';
import { HistoryPage } from './pages/HistoryPage';
import { ReportDetailPage } from './pages/ReportDetailPage';
import { ShieldCheck, Cpu, Database, Lock } from 'lucide-react';

export const AppContent: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'analyze' | 'batch' | 'history'>('analyze');
  const [selectedReportId, setSelectedReportId] = useState<string | null>(null);

  const handleSelectTab = (tab: 'analyze' | 'batch' | 'history') => {
    setSelectedReportId(null);
    setActiveTab(tab);
  };

  return (
    <div className="relative min-h-screen bg-slate-100 dark:bg-[#070b14] text-slate-900 dark:text-slate-100 flex flex-col font-sans transition-colors duration-300 overflow-x-hidden bg-cyber-grid">
      {/* Ambient Animated Neon Glow Orbs in Background */}
      <div className="fixed inset-0 pointer-events-none overflow-hidden z-0">
        <div className="absolute -top-32 -left-32 w-96 h-96 rounded-full bg-teal-500/15 dark:bg-teal-500/10 blur-3xl floating-orb-1" />
        <div className="absolute top-1/3 -right-32 w-96 h-96 rounded-full bg-indigo-500/15 dark:bg-indigo-500/10 blur-3xl floating-orb-2" />
        <div className="absolute -bottom-32 left-1/3 w-96 h-96 rounded-full bg-rose-500/10 dark:bg-rose-500/08 blur-3xl floating-orb-1" />
      </div>

      {/* Top Navigation Bar */}
      <div className="relative z-20">
        <Navbar activeTab={activeTab} onSelectTab={handleSelectTab} />
      </div>

      {/* Main Content Area */}
      <main className="relative z-10 flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 animate-slide-up">
        {selectedReportId ? (
          <ReportDetailPage
            analysisId={selectedReportId}
            onBack={() => setSelectedReportId(null)}
          />
        ) : (
          <>
            {activeTab === 'analyze' && <AnalyzePage />}
            {activeTab === 'batch' && <BatchPage />}
            {activeTab === 'history' && (
              <HistoryPage onSelectReport={id => setSelectedReportId(id)} />
            )}
          </>
        )}
      </main>

      {/* Modern Pro Animated Footer */}
      <footer className="relative z-10 glass-panel border-t border-slate-200 dark:border-slate-800/80 mt-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-500 dark:text-slate-400">
          <div className="flex items-center gap-2">
            <div className="w-7 h-7 rounded-xl bg-teal-500/20 text-teal-600 dark:text-teal-400 flex items-center justify-center pulse-ring">
              <ShieldCheck className="w-4 h-4" />
            </div>
            <div>
              <span className="font-bold text-slate-800 dark:text-slate-200">VisionGuard AI Enterprise</span>
              <span className="hidden sm:inline"> • Full-Stack Computer Vision & Quality Suite</span>
            </div>
          </div>

          <div className="flex flex-wrap items-center justify-center gap-4">
            <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-200/50 dark:bg-slate-800/60 border border-slate-300/40 dark:border-slate-700/50">
              <Lock className="w-3.5 h-3.5 text-teal-500" />
              100% Local Inference
            </span>
            <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-200/50 dark:bg-slate-800/60 border border-slate-300/40 dark:border-slate-700/50">
              <Cpu className="w-3.5 h-3.5 text-emerald-500" />
              OpenCV & Scikit-Learn
            </span>
            <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-200/50 dark:bg-slate-800/60 border border-slate-300/40 dark:border-slate-700/50">
              <Database className="w-3.5 h-3.5 text-indigo-500" />
              Supabase PostgreSQL
            </span>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default function App() {
  return (
    <ThemeProvider>
      <AppContent />
    </ThemeProvider>
  );
}
