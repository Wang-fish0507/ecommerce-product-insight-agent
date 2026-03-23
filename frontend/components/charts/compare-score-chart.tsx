"use client";

import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { useLanguage } from "@/lib/i18n";
import { CompareResult, ProductSummary } from "@/types/api";

export function CompareScoreChart({
  comparison,
  products
}: {
  comparison: CompareResult;
  products: ProductSummary[];
}) {
  const { m } = useLanguage();
  const data = comparison.product_ids.map((productId) => ({
    name: products.find((item) => item.id === productId)?.name ?? productId,
    score: comparison.recommendation_matrix[productId]?.overall_score ?? 0
  }));

  return (
    <div className="h-80 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" vertical={false} />
          <XAxis dataKey="name" tickLine={false} axisLine={false} />
          <YAxis tickLine={false} axisLine={false} />
          <Tooltip formatter={(value: number) => [value, m.compare.recommendationScore]} />
          <Bar dataKey="score" fill="#1d4ed8" radius={[10, 10, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
