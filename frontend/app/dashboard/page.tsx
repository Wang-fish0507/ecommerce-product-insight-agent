"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { AppShell } from "@/components/layout/app-shell";
import { Card } from "@/components/ui/card";
import { listProducts, listRuns } from "@/lib/api";
import { useLanguage } from "@/lib/i18n";
import { AnalysisRun, ProductSummary } from "@/types/api";

export default function DashboardPage() {
  const { m } = useLanguage();
  const [products, setProducts] = useState<ProductSummary[]>([]);
  const [runs, setRuns] = useState<AnalysisRun[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const [productData, runData] = await Promise.all([listProducts(), listRuns()]);
        setProducts(productData);
        setRuns(runData);
      } catch (err) {
        setError(err instanceof Error ? err.message : m.dashboard.failedToLoad);
      }
    }
    void load();
  }, [m.dashboard.failedToLoad]);

  const analyzedCount = products.filter((item) => item.latest_score !== null && item.latest_score !== undefined).length;
  const avgScore =
    analyzedCount > 0
      ? (
          products.reduce((sum, item) => sum + (item.latest_score ?? 0), 0) /
          Math.max(1, analyzedCount)
        ).toFixed(1)
      : "--";

  return (
    <AppShell currentPath="/dashboard">
      <section className="rounded-[2rem] border border-white/80 bg-white/90 p-8 shadow-soft">
        <p className="text-sm uppercase tracking-[0.18em] text-slate-500">{m.dashboard.eyebrow}</p>
        <div className="mt-3 grid gap-6 lg:grid-cols-[1.3fr_0.7fr]">
          <div>
            <h2 className="max-w-3xl text-4xl font-semibold leading-tight">{m.dashboard.title}</h2>
            <p className="mt-4 max-w-2xl text-base leading-7 text-slate-600">{m.dashboard.description}</p>
          </div>
          <Card className="grid gap-4 bg-slate-950 text-white">
            <div>
              <p className="text-sm text-slate-400">{m.dashboard.productsInWorkspace}</p>
              <p className="mt-2 text-4xl font-semibold">{products.length}</p>
            </div>
            <div>
              <p className="text-sm text-slate-400">{m.dashboard.analyzedProducts}</p>
              <p className="mt-2 text-4xl font-semibold">{analyzedCount}</p>
            </div>
            <div>
              <p className="text-sm text-slate-400">{m.dashboard.averageScore}</p>
              <p className="mt-2 text-4xl font-semibold">{avgScore}</p>
            </div>
          </Card>
        </div>
      </section>

      {error ? (
        <Card className="border-rose-200 bg-rose-50 text-rose-700">{error}</Card>
      ) : null}

      <section className="grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
        <Card>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs uppercase tracking-[0.18em] text-slate-500">{m.dashboard.products}</p>
              <h3 className="text-2xl font-semibold">{m.dashboard.importedCatalog}</h3>
            </div>
            <Link className="text-sm font-medium text-accent" href="/import">
              {m.dashboard.importMore}
            </Link>
          </div>
          <div className="mt-6 grid gap-4 md:grid-cols-2">
            {products.map((product) => (
              <Link
                key={product.id}
                href={`/products/${product.id}`}
                className="rounded-3xl border border-line bg-slate-50 p-5 transition hover:-translate-y-1 hover:bg-white"
              >
                <p className="text-xs uppercase tracking-[0.15em] text-slate-500">{product.external_product_id}</p>
                <h4 className="mt-2 text-lg font-semibold">{product.name}</h4>
                <p className="mt-2 text-sm text-slate-600">
                  {product.review_count} {m.dashboard.reviewsUnit} / {product.brand ?? m.dashboard.independentBrand}
                </p>
                <div className="mt-4 flex items-center justify-between text-sm">
                  <span className="text-slate-500">{product.category ?? m.dashboard.general}</span>
                  <span className="font-semibold text-ink">
                    {product.latest_score !== null && product.latest_score !== undefined ? `${product.latest_score}/100` : m.dashboard.pending}
                  </span>
                </div>
              </Link>
            ))}
            {products.length === 0 ? <p className="text-sm text-slate-500">{m.dashboard.noProducts}</p> : null}
          </div>
        </Card>

        <Card>
          <p className="text-xs uppercase tracking-[0.18em] text-slate-500">{m.dashboard.recentRuns}</p>
          <h3 className="mt-1 text-2xl font-semibold">{m.dashboard.analysisHistory}</h3>
          <div className="mt-5 space-y-4">
            {runs.map((run) => (
              <div key={run.id} className="rounded-2xl border border-line bg-slate-50 p-4">
                <div className="flex items-center justify-between gap-3">
                  <div>
                    <p className="text-sm font-medium capitalize">
                      {run.run_type === "compare" ? m.dashboard.compareAnalysis : m.dashboard.productAnalysis}
                    </p>
                    <p className="mt-1 text-xs text-slate-500">{new Date(run.started_at).toLocaleString()}</p>
                  </div>
                  <p className="text-sm font-semibold text-accent">
                    {run.overall_score !== null && run.overall_score !== undefined
                      ? `${run.overall_score}/100`
                      : m.labels[run.status as keyof typeof m.labels] ?? run.status}
                  </p>
                </div>
                <p className="mt-3 text-sm leading-6 text-slate-600">{run.summary ?? m.dashboard.awaitingSummary}</p>
              </div>
            ))}
            {runs.length === 0 ? <p className="text-sm text-slate-500">{m.dashboard.noRuns}</p> : null}
          </div>
        </Card>
      </section>
    </AppShell>
  );
}
