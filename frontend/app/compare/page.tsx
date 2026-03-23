"use client";

import { useEffect, useState } from "react";

import { CompareScoreChart } from "@/components/charts/compare-score-chart";
import { AppShell } from "@/components/layout/app-shell";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { compareProducts, listProducts } from "@/lib/api";
import { useLanguage } from "@/lib/i18n";
import { CompareResult, ProductSummary } from "@/types/api";

export default function ComparePage() {
  const { m } = useLanguage();
  const [products, setProducts] = useState<ProductSummary[]>([]);
  const [selected, setSelected] = useState<string[]>([]);
  const [comparison, setComparison] = useState<CompareResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const result = await listProducts();
        setProducts(result);
        setSelected(result.slice(0, 2).map((item) => item.id));
      } catch (err) {
        setError(err instanceof Error ? err.message : m.compare.failedToLoad);
      }
    }
    void load();
  }, [m.compare.failedToLoad]);

  function toggleProduct(productId: string) {
    setSelected((current) =>
      current.includes(productId) ? current.filter((item) => item !== productId) : [...current, productId]
    );
  }

  async function handleCompare() {
    if (selected.length < 2) {
      setError(m.compare.selectAtLeastTwo);
      return;
    }
    try {
      setLoading(true);
      setError(null);
      const result = await compareProducts(selected, true);
      setComparison(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : m.compare.compareFailed);
    } finally {
      setLoading(false);
    }
  }

  return (
    <AppShell currentPath="/compare">
      <section className="rounded-[2rem] border border-white/80 bg-white/90 p-8 shadow-soft">
        <p className="text-sm uppercase tracking-[0.18em] text-slate-500">{m.compare.eyebrow}</p>
        <h2 className="mt-2 text-3xl font-semibold">{m.compare.title}</h2>
        <p className="mt-4 max-w-3xl text-base leading-7 text-slate-600">{m.compare.description}</p>
      </section>

      {error ? <Card className="border-rose-200 bg-rose-50 text-rose-700">{error}</Card> : null}

      <Card>
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <p className="text-xs uppercase tracking-[0.18em] text-slate-500">{m.compare.selectionEyebrow}</p>
            <h3 className="mt-1 text-2xl font-semibold">{m.compare.selectionTitle}</h3>
          </div>
          <Button onClick={handleCompare} disabled={loading}>
            {loading ? m.compare.comparing : m.compare.runComparison}
          </Button>
        </div>
        <div className="mt-6 grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {products.map((product) => {
            const active = selected.includes(product.id);
            return (
              <button
                key={product.id}
                onClick={() => toggleProduct(product.id)}
                className={`rounded-3xl border p-5 text-left transition ${active ? "border-ink bg-ink text-white" : "border-line bg-slate-50 hover:bg-white"}`}
              >
                <p className="text-xs uppercase tracking-[0.15em] opacity-70">{product.external_product_id}</p>
                <h4 className="mt-2 text-lg font-semibold">{product.name}</h4>
                <p className="mt-3 text-sm opacity-80">{product.review_count} {m.compare.reviewsUnit}</p>
              </button>
            );
          })}
        </div>
      </Card>

      {comparison ? (
        <>
          <Card>
            <p className="text-xs uppercase tracking-[0.18em] text-slate-500">{m.compare.recommendationScore}</p>
            <h3 className="mt-1 text-2xl font-semibold">{m.compare.scoreBoard}</h3>
            <CompareScoreChart comparison={comparison} products={products} />
          </Card>

          <div className="grid gap-6 xl:grid-cols-[0.9fr_1.1fr]">
            <Card>
              <p className="text-xs uppercase tracking-[0.18em] text-slate-500">{m.compare.highlights}</p>
              <h3 className="mt-1 text-2xl font-semibold">{m.compare.takeaways}</h3>
              <p className="mt-4 text-sm leading-6 text-slate-600">{comparison.summary}</p>
              <div className="mt-5 space-y-3">
                {comparison.highlights.map((item) => (
                  <div key={item.title} className="rounded-3xl border border-line bg-slate-50 p-4">
                    <p className="font-semibold">{item.title}</p>
                    <p className="mt-1 text-sm text-slate-600">{item.detail}</p>
                    {item.winner_product_id ? (
                      <p className="mt-2 text-sm text-accent">
                        {products.find((product) => product.id === item.winner_product_id)?.name ?? item.winner_product_id}
                      </p>
                    ) : null}
                  </div>
                ))}
              </div>
            </Card>

            <Card>
              <p className="text-xs uppercase tracking-[0.18em] text-slate-500">{m.compare.matrix}</p>
              <h3 className="mt-1 text-2xl font-semibold">{m.compare.matrixTitle}</h3>
              <div className="mt-5 space-y-5">
                {comparison.product_ids.map((productId) => {
                  const product = products.find((item) => item.id === productId);
                  return (
                    <div key={productId} className="rounded-3xl border border-line bg-slate-50 p-5">
                      <div className="flex items-center justify-between gap-3">
                        <div>
                          <p className="text-lg font-semibold">{product?.name ?? productId}</p>
                          <p className="mt-1 text-sm text-slate-500">{comparison.recommendation_matrix[productId].summary}</p>
                        </div>
                        <Badge>{comparison.recommendation_matrix[productId].overall_score}</Badge>
                      </div>
                      <div className="mt-4 grid gap-4 md:grid-cols-3">
                        <div>
                          <p className="text-sm font-semibold">{m.compare.strengths}</p>
                          <ul className="mt-2 space-y-2 text-sm text-slate-600">
                            {comparison.strength_diff[productId]?.map((item) => (
                              <li key={item}>{item}</li>
                            ))}
                          </ul>
                        </div>
                        <div>
                          <p className="text-sm font-semibold">{m.compare.weaknesses}</p>
                          <ul className="mt-2 space-y-2 text-sm text-slate-600">
                            {comparison.weakness_diff[productId]?.map((item) => (
                              <li key={item}>{item}</li>
                            ))}
                          </ul>
                        </div>
                        <div>
                          <p className="text-sm font-semibold">{m.compare.audience}</p>
                          <ul className="mt-2 space-y-2 text-sm text-slate-600">
                            {comparison.audience_diff[productId]?.map((item) => (
                              <li key={item}>{item}</li>
                            ))}
                          </ul>
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            </Card>
          </div>
        </>
      ) : null}
    </AppShell>
  );
}
