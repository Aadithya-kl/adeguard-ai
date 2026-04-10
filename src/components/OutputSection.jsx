import React from 'react';

export default function OutputSection({ result }) {

    // 🛑 Prevent crash if no data
    if (!result) return null;

    // 🧠 Safe extraction (prevents undefined errors)
    const symptoms = result?.symptoms || [];
    const drug = result?.drug || "Not detected";
    const clusters = result?.clusters || {};

    // 🎯 Severity color mapping (clean medical theme)
    const getSeverityStyle = (severity) => {
        switch (severity) {
            case "severe":
                return "bg-red-100 text-red-700";
            case "moderate":
                return "bg-yellow-100 text-yellow-700";
            case "mild":
                return "bg-blue-100 text-blue-700";
            default:
                return "bg-gray-100 text-gray-600";
        }
    };

    return (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-8 max-w-6xl mx-auto">

            {/* ---------------- ADVERSE EVENTS ---------------- */}
            <div className="bg-surface p-5 rounded-xl border border-border shadow-sm">
                <h3 className="text-sm font-semibold text-text-secondary mb-4 uppercase tracking-wide">
                    Adverse Events
                </h3>

                {symptoms.length === 0 ? (
                    <p className="text-sm text-text-secondary">No symptoms detected</p>
                ) : (
                    <div className="space-y-3">
                        {symptoms.map((s, i) => (
                            <div key={i} className="flex justify-between items-center border rounded-lg px-3 py-2">
                                <span className="text-sm text-text-primary">
                                    {s.name}
                                </span>

                                <span className={`text-xs px-2 py-1 rounded ${getSeverityStyle(s.severity)}`}>
                                    {s.severity}
                                </span>
                            </div>
                        ))}
                    </div>
                )}
            </div>

            {/* ---------------- DRUG ---------------- */}
            <div className="bg-surface p-5 rounded-xl border border-border shadow-sm">
                <h3 className="text-sm font-semibold text-text-secondary mb-4 uppercase tracking-wide">
                    Detected Drug
                </h3>

                <div className="border rounded-lg px-3 py-2 text-sm text-text-primary">
                    {drug}
                </div>
            </div>

            {/* ---------------- CLUSTERS ---------------- */}
            <div className="bg-surface p-5 rounded-xl border border-border shadow-sm">
                <h3 className="text-sm font-semibold text-text-secondary mb-4 uppercase tracking-wide">
                    Symptom Clusters
                </h3>

                {Object.keys(clusters).length === 0 ? (
                    <p className="text-sm text-text-secondary">No clusters found</p>
                ) : (
                    <div className="space-y-4">
                        {Object.entries(clusters).map(([cluster, items], i) => (
                            <div key={i}>
                                <p className="text-sm font-medium text-text-primary mb-2">
                                    {cluster}
                                </p>

                                <div className="flex flex-wrap gap-2">
                                    {items.map((item, j) => (
                                        <span
                                            key={j}
                                            className="text-xs px-2 py-1 border rounded bg-background text-text-primary"
                                        >
                                            {item}
                                        </span>
                                    ))}
                                </div>
                            </div>
                        ))}
                    </div>
                )}
            </div>

        </div>
    );
}