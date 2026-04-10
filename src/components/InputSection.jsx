import React, { useState } from 'react';
import { Activity } from 'lucide-react';

export default function InputSection({ onAnalyze, isAnalyzing }) {
    const [text, setText] = useState('');

    return (
        <div className="bg-surface rounded-xl shadow-sm border border-border p-6 max-w-4xl mx-auto transition-all">
            <label htmlFor="patient-notes" className="block text-sm font-medium text-text-primary mb-3">
                Patient Description
            </label>
            <textarea
                id="patient-notes"
                rows={6}
                className="w-full rounded-lg border border-border p-4 text-sm text-text-primary placeholder:text-text-secondary focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary transition-shadow resize-none"
                placeholder="Enter patient notes, medical history, and reported symptoms here..."
                value={text}
                onChange={(e) => setText(e.target.value)}
            />
            <div className="mt-5 flex justify-end">
                <button
                    onClick={() => onAnalyze(text)}
                    disabled={!text.trim() || isAnalyzing}
                    className="flex items-center gap-2 bg-primary text-white px-6 py-2.5 rounded-lg text-sm font-medium hover:bg-primary/90 focus:outline-none focus:ring-4 focus:ring-primary/20 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
                >
                    {isAnalyzing ? (
                        <>
                            <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                            Analyzing...
                        </>
                    ) : (
                        <>
                            <Activity className="w-4 h-4" />
                            Analyze
                        </>
                    )}
                </button>
            </div>
        </div>
    );
}
