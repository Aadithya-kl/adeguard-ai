import React, { useMemo, useState } from 'react';
import toast from 'react-hot-toast';
import { AnimatePresence, motion } from 'framer-motion';
import Header from './Header';
import InputSection from './InputSection';
import OutputSection from './OutputSection';

export default function Dashboard() {
  const MotionDiv = motion.div;
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState(null);
  const [isDark, setIsDark] = useState(() => localStorage.getItem('theme') === 'dark');

  React.useEffect(() => {
    document.documentElement.classList.toggle('dark', isDark);
    localStorage.setItem('theme', isDark ? 'dark' : 'light');
  }, [isDark]);

  const riskScore = useMemo(() => {
    if (!result) return 0;
    return { LOW: 30, MEDIUM: 65, HIGH: 95 }[result.risk_level] || 0;
  }, [result]);

  const handleAnalyze = async (text) => {
    try {
      setIsAnalyzing(true);
      const response = await fetch('http://127.0.0.1:8000/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
      });
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || data.error || 'Analysis failed');
      }

      setResult(data);
      toast.success('Analysis completed');
    } catch (error) {
      toast.error(error.message || 'Unable to analyze report');
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <div className="min-h-screen bg-background text-text-primary transition-colors duration-300 dark:bg-slate-950 dark:text-slate-100">
      <Header isDark={isDark} onToggleTheme={() => setIsDark((p) => !p)} />
      <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        <InputSection onAnalyze={handleAnalyze} isAnalyzing={isAnalyzing} result={result} />

        <AnimatePresence>
          <MotionDiv
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.35 }}
            className={isAnalyzing ? 'pointer-events-none opacity-70 blur-[1px] transition-all' : 'transition-all'}
          >
            <OutputSection result={result} isAnalyzing={isAnalyzing} riskScore={riskScore} />
          </MotionDiv>
        </AnimatePresence>
      </main>
    </div>
  );
}
