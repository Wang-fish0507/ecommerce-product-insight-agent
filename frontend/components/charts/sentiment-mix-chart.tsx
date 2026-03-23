"use client";

import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";

import { useLanguage } from "@/lib/i18n";
import { ClusterInsight } from "@/types/api";

const toneColor: Record<string, string> = {
  positive: "#059669",
  neutral: "#94a3b8",
  negative: "#dc2626"
};

export function SentimentMixChart({ clusters }: { clusters: ClusterInsight[] }) {
  const { m } = useLanguage();
  const bucket = clusters.reduce(
    (acc, cluster) => {
      acc[cluster.sentiment_label] += cluster.review_count;
      return acc;
    },
    { positive: 0, neutral: 0, negative: 0 }
  );

  const data = Object.entries(bucket).map(([name, value]) => ({ name, value }));

  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie data={data} dataKey="value" innerRadius={62} outerRadius={92} paddingAngle={3}>
            {data.map((item) => (
              <Cell key={item.name} fill={toneColor[item.name]} />
            ))}
          </Pie>
          <Tooltip formatter={(value: number, name: string) => [value, m.labels[name as keyof typeof m.labels] ?? name]} />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
