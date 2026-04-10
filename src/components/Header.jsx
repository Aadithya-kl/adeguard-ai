import React from 'react';
import { ShieldAlert } from 'lucide-react';

export default function Header() {
    return (
        <header className="border-b border-border bg-surface px-8 py-5">
            <div className="max-w-7xl mx-auto flex items-center gap-3">
                <div className="bg-primary/10 p-2 rounded-lg">
                    <ShieldAlert className="w-6 h-6 text-primary" />
                </div>
                <div>
                    <h1 className="text-xl font-semibold text-text-primary tracking-tight">ADEGuard</h1>
                    <p className="text-sm text-text-secondary mt-0.5">Adverse Drug Event Detection System</p>
                </div>
            </div>
        </header>
    );
}
