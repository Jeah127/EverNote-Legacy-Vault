import React from "react";

interface PlaceholderSectionProps {
  area: "Owner Area" | "Asker Area";
  title: string;
  description: string;
}

export const PlaceholderSection: React.FC<PlaceholderSectionProps> = ({ area, title, description }) => {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-6">
      <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">{area}</span>
      <h1 className="text-xl font-bold text-slate-900 mt-1">{title}</h1>
      <p className="text-sm text-slate-600 mt-2">{description}</p>
      <div className="mt-6 h-40 rounded-lg border-2 border-dashed border-slate-200 flex items-center justify-center text-sm text-slate-400">
        Component slot ready for feature implementation
      </div>
    </div>
  );
};
