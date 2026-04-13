import React, { useState } from 'react';
import { Activity, Upload } from 'lucide-react';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';

export default function InputSection({ onAnalyze, isAnalyzing, result }) {
  const MotionSection = motion.section;
  const [text, setText] = useState('');
  const [uploadProgress, setUploadProgress] = useState(0);

  const handleUpload = async (file) => {
    if (!file) return;
    const form = new FormData();
    form.append('file', file);

    const xhr = new XMLHttpRequest();
    xhr.open('POST', 'http://127.0.0.1:8000/upload');

    xhr.upload.onprogress = (e) => {
      if (e.lengthComputable) {
        setUploadProgress(Math.round((e.loaded / e.total) * 100));
      }
    };

    xhr.onload = () => {
      try {
        const payload = JSON.parse(xhr.responseText);
        if (xhr.status >= 400) {
          throw new Error(payload.detail || 'Upload failed');
        }
        setText(payload.text || '');
        toast.success('PDF extracted successfully');
      } catch (err) {
        toast.error(err.message || 'Invalid PDF');
      } finally {
        setTimeout(() => setUploadProgress(0), 500);
      }
    };

    xhr.onerror = () => {
      toast.error('Network issue while uploading PDF');
      setUploadProgress(0);
    };

    xhr.send(form);
  };

  return (
    <MotionSection
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="mx-auto max-w-5xl rounded-2xl border border-border bg-surface p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900"
    >
      <div className="mb-4 flex items-center justify-between gap-4">
        <h2 className="text-base font-semibold">Patient Report Input</h2>
        <label className="inline-flex cursor-pointer items-center gap-2 rounded-lg border border-border px-3 py-1.5 text-sm dark:border-slate-700">
          <Upload className="h-4 w-4" />
          Upload PDF
          <input type="file" className="hidden" accept="application/pdf" onChange={(e) => handleUpload(e.target.files?.[0])} />
        </label>
      </div>

      {uploadProgress > 0 && (
        <div className="mb-3 h-2 rounded-full bg-slate-200 dark:bg-slate-700">
          <div className="h-2 rounded-full bg-primary transition-all" style={{ width: `${uploadProgress}%` }} />
        </div>
      )}

      <textarea
        rows={7}
        className="w-full resize-none rounded-xl border border-border p-4 text-sm focus:border-primary focus:outline-none dark:border-slate-700 dark:bg-slate-950"
        placeholder="Enter patient notes, symptoms, and suspect drug details..."
        value={text}
        onChange={(e) => setText(e.target.value)}
      />

      <div className="mt-4 flex items-center justify-end gap-3">
        <button
          onClick={() => onAnalyze(text)}
          disabled={!text.trim() || isAnalyzing}
          className="inline-flex items-center gap-2 rounded-xl bg-primary px-5 py-2.5 text-sm font-medium text-white transition hover:bg-primary/90 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {isAnalyzing ? (
            <>
              <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/40 border-t-white" />
              AI is thinking...
            </>
          ) : (
            <>
              <Activity className="h-4 w-4" /> Analyze
            </>
          )}
        </button>
      </div>

      {!result && isAnalyzing && <div className="mt-3 h-3 w-40 animate-pulse rounded bg-slate-200 dark:bg-slate-700" />}
    </MotionSection>
  );
}
