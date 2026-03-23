"use client";

import { useEffect, useState } from "react";

import { ClusterShareChart } from "@/components/charts/cluster-share-chart";
import { SentimentMixChart } from "@/components/charts/sentiment-mix-chart";
import { AppShell } from "@/components/layout/app-shell";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { WorkflowTimeline } from "@/components/workflow-timeline";
import { analyzeProduct, getProductInsight } from "@/lib/api";
import { useLanguage } from "@/lib/i18n";
import { ProductInsight } from "@/types/api";

function recommendationTone(label: string): "positive" | "warning" | "danger" {
  if (label === "recommend") return "positive";
  if (label === "cautious") return "warning";
  return "danger";
}

function sentimentTone(label: string): "positive" | "warning" | "danger" {
  if (label === "positive") return "positive";
  if (label === "neutral") return "warning";
  return "danger";
}

export default function ProductDetailPage({ params }: { params: { id: string } }) {
  const { m } = useLanguage();
  const [insight, setInsight] = useState<ProductInsight | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const result = await getProductInsight(params.id);
        setInsight(result);
      } catch (err) {
        setError(err instanceof Error ? err.message : m.product.failedToLoad);
      } finally {
        setLoading(false);
      }
    }
    void load();
  }, [m.product.failedToLoad, params.id]);

  async function rerunAnalysis() {
    try {
      setRefreshing(true);
      const result = await analyzeProduct(params.id, true);
      setInsight(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : m.product.rerunFailed);
    } finally {
      setRefreshing(false);
    }
  }

  return (
    <AppShell currentPath="/dashboard">
      {loading ? <Card>{m.product.loading}</Card> : null}
      {error ? <Card className="border-rose-200 bg-rose-50 text-rose-700">{error}</Card> : null}

      {insight ? (
        <>
          <section className="rounded-[2rem] border border-white/80 bg-white/90 p-8 shadow-soft">
            <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
              <div>
                <p className="text-sm uppercase tracking-[0.18em] text-slate-500">{m.product.eyebrow}</p>
                <h2 className="mt-2 text-3xl font-semibold">{insight.product_name}</h2>
                <p className="mt-4 max-w-3xl text-base leading-7 text-slate-600">{insight.summary}</p>
              </div>
              <div className="flex flex-wrap items-center gap-3">
                <Badge tone={recommendationTone(insight.recommendation.recommendation)}>
                  {m.labels[insight.recommendation.recommendation]}
                </Badge>
                <div className="rounded-2xl bg-slate-950 px-5 py-3 text-white">
                  <p className="text-xs uppercase tracking-[0.15em] text-slate-400">{m.product.overallScore}</p>
                  <p className="text-2xl font-semibold">{insight.recommendation.overall_score}</p>
                </div>
                <Button onClick={rerunAnalysis} disabled={refreshing}>
                  {refreshing ? m.product.running : m.product.rerun}
                </Button>
              </div>
            </div>
          </section>

          <section className="grid gap-6 xl:grid-cols-[1fr_1fr]">
            <Card>
              <p className="text-xs uppercase tracking-[0.18em] text-slate-500">{m.product.signals}</p>
              <h3 className="mt-1 text-2xl font-semibold">{m.product.snapshot}</h3>
              <div className="mt-6 grid gap-4 md:grid-cols-2">
                <div className="rounded-3xl bg-emerald-50 p-5">
                  <p className="text-sm font-semibold text-emerald-700">{m.product.topStrengths}</p>
                  <ul className="mt-3 space-y-3 text-sm leading-6 text-slate-700">
                    {insight.top_strengths.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                </div>
                <div className="rounded-3xl bg-rose-50 p-5">
                  <p className="text-sm font-semibold text-rose-700">{m.product.topWeaknesses}</p>
                  <ul className="mt-3 space-y-3 text-sm leading-6 text-slate-700">
                    {insight.top_weaknesses.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                </div>
              </div>
              <div className="mt-6 grid gap-4 md:grid-cols-2">
                <div>
                  <p className="text-sm font-semibold">{m.product.suitableFor}</p>
                  <div className="mt-3 flex flex-wrap gap-2">
                    {insight.suitable_for.map((item) => (
                      <Badge key={item}>{item}</Badge>
                    ))}
                  </div>
                </div>
                <div>
                  <p className="text-sm font-semibold">{m.product.purchaseConcerns}</p>
                  <div className="mt-3 flex flex-wrap gap-2">
                    {insight.purchase_concerns.map((item) => (
                      <Badge key={item} tone="warning">
                        {item}
                      </Badge>
                    ))}
                  </div>
                </div>
              </div>
            </Card>

            <Card>
              <p className="text-xs uppercase tracking-[0.18em] text-slate-500">{m.product.recommendation}</p>
              <h3 className="mt-1 text-2xl font-semibold">{m.product.rationale}</h3>
              <p className="mt-4 text-sm leading-6 text-slate-600">{insight.recommendation.summary}</p>
              <div className="mt-6 grid gap-5 md:grid-cols-3">
                <div>
                  <p className="text-sm font-semibold">{m.product.reasons}</p>
                  <ul className="mt-3 space-y-2 text-sm text-slate-600">
                    {insight.recommendation.reasons.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                </div>
                <div>
                  <p className="text-sm font-semibold">{m.product.risks}</p>
                  <ul className="mt-3 space-y-2 text-sm text-slate-600">
                    {insight.recommendation.risks.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                </div>
                <div>
                  <p className="text-sm font-semibold">{m.product.actions}</p>
                  <ul className="mt-3 space-y-2 text-sm text-slate-600">
                    {insight.recommendation.suggested_actions.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </Card>
          </section>

          <section className="grid gap-6 xl:grid-cols-[1fr_1fr]">
            <Card>
              <p className="text-xs uppercase tracking-[0.18em] text-slate-500">{m.product.themeDistribution}</p>
              <h3 className="mt-1 text-2xl font-semibold">{m.product.clusterShare}</h3>
              <ClusterShareChart clusters={insight.clusters} />
            </Card>
            <Card>
              <p className="text-xs uppercase tracking-[0.18em] text-slate-500">{m.product.sentimentStructure}</p>
              <h3 className="mt-1 text-2xl font-semibold">{m.product.positiveVsNegative}</h3>
              <SentimentMixChart clusters={insight.clusters} />
            </Card>
          </section>

          <section className="grid gap-6 xl:grid-cols-[1fr_1fr]">
            <Card>
              <p className="text-xs uppercase tracking-[0.18em] text-slate-500">{m.product.themeClusters}</p>
              <h3 className="mt-1 text-2xl font-semibold">{m.product.topicCards}</h3>
              <div className="mt-5 space-y-4">
                {insight.clusters.map((cluster) => (
                  <div key={cluster.cluster_label} className="rounded-3xl border border-line bg-slate-50 p-5">
                    <div className="flex items-start justify-between gap-3">
                      <div>
                        <p className="font-semibold">{cluster.topic_name}</p>
                        <p className="mt-1 text-sm text-slate-500">{m.product.shareChunks(Math.round(cluster.share * 100), cluster.review_count)}</p>
                      </div>
                      <Badge tone={sentimentTone(cluster.sentiment_label)}>{m.labels[cluster.sentiment_label]}</Badge>
                    </div>
                    <div className="mt-4 flex flex-wrap gap-2">
                      {cluster.keywords.map((keyword) => (
                        <Badge key={keyword}>{keyword}</Badge>
                      ))}
                    </div>
                    <div className="mt-4 space-y-3">
                      {cluster.representative_reviews.map((review, index) => (
                        <div
                          key={`${review.text}-${index}`}
                          className="rounded-2xl bg-white p-4 text-sm leading-6 text-slate-600"
                        >
                          <div className="mb-3 flex items-center justify-between gap-3">
                            <span className="text-xs uppercase tracking-[0.12em] text-slate-400">
                              {m.product.representativeComment}
                            </span>
                            <Badge tone={sentimentTone(review.sentiment_label)}>
                              {m.labels[review.sentiment_label]}
                            </Badge>
                          </div>
                          <p>{review.text}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </Card>

            <div className="space-y-6">
              <Card>
                <p className="text-xs uppercase tracking-[0.18em] text-slate-500">{m.product.highRiskIssues}</p>
                <h3 className="mt-1 text-2xl font-semibold">{m.product.escalationSignals}</h3>
                <div className="mt-5 space-y-3">
                  {insight.high_risk_issues.length > 0 ? (
                    insight.high_risk_issues.map((risk) => (
                      <div key={risk.topic} className="rounded-3xl border border-amber-200 bg-amber-50 p-4">
                        <p className="font-semibold text-amber-800">{risk.topic}</p>
                        <p className="mt-1 text-sm text-amber-700">{risk.detail}</p>
                      </div>
                    ))
                  ) : (
                    <p className="text-sm text-slate-500">{m.product.noSevereRisk}</p>
                  )}
                </div>
              </Card>

              <WorkflowTimeline steps={insight.workflow_trace} />
            </div>
          </section>
        </>
      ) : null}
    </AppShell>
  );
}
