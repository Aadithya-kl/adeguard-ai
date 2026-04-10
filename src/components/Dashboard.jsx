import React, { useState } from 'react';
import Header from './Header';
import InputSection from './InputSection';
import OutputSection from './OutputSection';

export default function Dashboard() {
    const [isAnalyzing, setIsAnalyzing] = useState(false);
    const [result, setResult] = useState(null);

    const handleAnalyze = async (text) => {
        try {
            setIsAnalyzing(true);
            setResult(null);

            const response = await fetch("http://127.0.0.1:8000/analyze", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ text })
            });

            const data = await response.json();

            // 🚫 handle invalid input
            if (data.error) {
                alert(data.error);
                setIsAnalyzing(false);
                return;
            }

            setResult(data);

        } catch (error) {
            console.error("Error:", error);
        } finally {
            setIsAnalyzing(false);
        }
    };

    return (
        <div className="min-h-screen flex flex-col bg-background font-sans">
            <Header />
            <main className="flex-1 px-4 sm:px-6 lg:px-8 py-8 w-full">
                <InputSection onAnalyze={handleAnalyze} isAnalyzing={isAnalyzing} />
                <OutputSection result={result} />
            </main>
        </div>
    );
}