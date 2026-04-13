import React from 'react';
import { Moon, ShieldAlert, Sun } from 'lucide-react';

export default function Header({ isDark, onToggleTheme }) {
  return (
    <header className="border-b border-border bg-surface/85 px-6 py-4 backdrop-blur dark:border-slate-800 dark:bg-slate-900/80">
      <div className="mx-auto flex max-w-7xl items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="rounded-lg bg-primary/10 p-2">
            <ShieldAlert className="h-6 w-6 text-primary" />
          </div>
          <div>
            <h1 className="text-xl font-semibold tracking-tight">ADEGuard</h1>
            <p className="text-sm text-text-secondary dark:text-slate-400">Adverse Drug Event Detection System</p>
          </div>
        </div>

        <button
          onClick={onToggleTheme}
          className="rounded-lg border border-border p-2 transition hover:bg-black/5 dark:border-slate-700 dark:hover:bg-white/10"
          aria-label="Toggle dark mode"
        >
          {isDark ? <Sun className="h-5 w-5" /> : <Moon className="h-5 w-5" />}
        </button>
      </div>
    </header>
  );
}
