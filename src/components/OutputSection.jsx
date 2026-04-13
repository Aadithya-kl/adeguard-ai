import React from 'react';
import { motion } from 'framer-motion';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import toast from 'react-hot-toast';

export default function OutputSection({ result, isAnalyzing, riskScore }) {
  const MotionDiv = motion.div;
  if (!result && !isAnalyzing) return null;

  const symptoms = result?.symptoms || [];
  const chartData = symptoms.map((s, idx) => ({
    name: s.name.slice(0, 12),
    severityScore: s.severity === 'severe' ? 3 : s.severity === 'moderate' ? 2 : 1,
    id: idx,
  }));

  const downloadReport = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8000/download-report', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ analysis: result }),
      });

      const contentType = response.headers.get('content-type') || '';
      if (contentType.includes('application/json')) {
        const data = await response.json();
        if (data.url) {
          window.open(data.url, '_blank');
          return;
        }
      }

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'adeguard_report.pdf';
      a.click();
      window.URL.revokeObjectURL(url);
      toast.success('Report downloaded');
    } catch {
      toast.error('Could not download report');
    }
  };

  if (isAnalyzing && !result) {
    return (
      <div className="mt-6 grid gap-4 md:grid-cols-3">
        {[...Array(3)].map((_, i) => <div key={i} className="h-48 animate-pulse rounded-2xl bg-slate-200 dark:bg-slate-800" />)}
      </div>
    );
  }

  return (
    <div className="mt-8 space-y-6">
      <MotionDiv initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="rounded-2xl border border-border bg-surface p-5 dark:border-slate-800 dark:bg-slate-900">
        <div className="mb-4 flex items-center justify-between">
          <h3 className="font-semibold">Risk Overview</h3>
          <button onClick={downloadReport} className="rounded-lg border border-border px-3 py-1.5 text-sm dark:border-slate-700">Download Report</button>
        </div>
        <div className="h-2 rounded-full bg-slate-200 dark:bg-slate-700">
          <div className="h-2 rounded-full bg-primary transition-all" style={{ width: `${riskScore}%` }} />
        </div>
        <p className="mt-2 text-sm text-text-secondary dark:text-slate-400">Risk level: <span className="font-medium">{result?.risk_level}</span></p>
      </MotionDiv>

      <div className="grid gap-6 md:grid-cols-2">
        <MotionDiv initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="rounded-2xl border border-border bg-surface p-5 dark:border-slate-800 dark:bg-slate-900">
          <h4 className="mb-2 font-semibold">AI Clinical Insight</h4>
          <p className="text-sm text-text-secondary dark:text-slate-400">{result?.clinical_explanation}</p>
          <p className="mt-2 text-sm"><strong>Reasoning:</strong> {result?.risk_reasoning}</p>
          <p className="mt-2 text-sm"><strong>Suggested next steps:</strong> {result?.suggested_actions}</p>
        </MotionDiv>

        <MotionDiv initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="rounded-2xl border border-border bg-surface p-5 dark:border-slate-800 dark:bg-slate-900">
          <h4 className="mb-3 font-semibold">Severity Distribution</h4>
          <div className="h-52">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis domain={[0, 3]} />
                <Tooltip />
                <Bar dataKey="severityScore" fill="#0F766E" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </MotionDiv>
      </div>
    </div>
  );
}
