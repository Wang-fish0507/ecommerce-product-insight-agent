"use client";

import { Bar, BarChart, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { useLanguage } from "@/lib/i18n";
import { ClusterInsight } from "@/types/api";

const colors = ["#1d4ed8", "#0f766e", "#f59e0b", "#dc2626", "#7c3aed", "#0891b2"];

export function ClusterShareChart({ clusters }: { clusters: ClusterInsight[] }) {
  const { m } = useLanguage();
  const data = clusters.map((cluster) => ({
    name: cluster.topic_name,
    share: Number((cluster.share * 100).toFixed(1))
  }));

  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data}>
          <XAxis dataKey="name" tickLine={false} axisLine={false} interval={0} angle={-18} textAnchor="end" height={72} />
          <YAxis tickLine={false} axisLine={false} unit="%" />
          <Tooltip formatter={(value: number) => [`${value}%`, m.product.clusterShare]} />
          <Bar dataKey="share" radius={[10, 10, 0, 0]}>
            {data.map((entry, index) => (
              <Cell key={entry.name} fill={colors[index % colors.length]} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
