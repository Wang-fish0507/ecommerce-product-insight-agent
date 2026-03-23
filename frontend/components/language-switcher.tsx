"use client";

import { Languages } from "lucide-react";

import { useLanguage } from "@/lib/i18n";
import { cn } from "@/lib/utils";

export function LanguageSwitcher() {
  const { language, setLanguage, m } = useLanguage();

  return (
    <div className="mt-6 rounded-3xl border border-line bg-slate-50 p-4">
      <div className="mb-3 flex items-center gap-2 text-sm font-medium text-slate-700">
        <Languages className="h-4 w-4" />
        {m.common.language}
      </div>
      <div className="grid grid-cols-2 gap-2">
        <button
          className={cn(
            "rounded-2xl px-3 py-2 text-sm font-medium transition",
            language === "en" ? "bg-ink text-white" : "bg-white text-slate-600 ring-1 ring-line hover:bg-slate-100"
          )}
          onClick={() => setLanguage("en")}
        >
          {m.common.english}
        </button>
        <button
          className={cn(
            "rounded-2xl px-3 py-2 text-sm font-medium transition",
            language === "zh" ? "bg-ink text-white" : "bg-white text-slate-600 ring-1 ring-line hover:bg-slate-100"
          )}
          onClick={() => setLanguage("zh")}
        >
          {m.common.chinese}
        </button>
      </div>
    </div>
  );
}
