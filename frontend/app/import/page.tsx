"use client";

import { AppShell } from "@/components/layout/app-shell";
import { ImportUploader } from "@/components/import-uploader";
import { Card } from "@/components/ui/card";
import { useLanguage } from "@/lib/i18n";

export default function ImportPage() {
  const { m } = useLanguage();

  return (
    <AppShell currentPath="/import">
      <section className="rounded-[2rem] border border-white/80 bg-white/90 p-8 shadow-soft">
        <p className="text-sm uppercase tracking-[0.18em] text-slate-500">{m.importPage.eyebrow}</p>
        <h2 className="mt-2 text-3xl font-semibold">{m.importPage.title}</h2>
        <p className="mt-4 max-w-3xl text-base leading-7 text-slate-600">{m.importPage.description}</p>
      </section>

      <div className="grid gap-6 lg:grid-cols-[1.1fr_0.9fr]">
        <ImportUploader />
        <Card>
          <p className="text-xs uppercase tracking-[0.18em] text-slate-500">{m.importPage.expectedSchema}</p>
          <h3 className="mt-1 text-2xl font-semibold">{m.importPage.fieldTitle}</h3>
          <div className="mt-5 grid gap-3 text-sm text-slate-700">
            {["product_id", "product_name", "comment_id", "content", "rating", "created_at", "sku"].map((field) => (
              <div key={field} className="rounded-2xl border border-line bg-slate-50 px-4 py-3">
                {field}
              </div>
            ))}
          </div>
          <p className="mt-5 text-sm leading-6 text-slate-600">{m.importPage.optionalFields}</p>
        </Card>
      </div>
    </AppShell>
  );
}
