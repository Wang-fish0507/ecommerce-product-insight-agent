import { AnalysisRun, CompareResult, ProductInsight, ProductSummary } from "@/types/api";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      ...(init?.headers ?? {})
    },
    cache: "no-store"
  });

  if (!response.ok) {
    const errorPayload = await response.json().catch(() => ({}));
    throw new Error(errorPayload.detail ?? `Request failed: ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export async function listProducts(): Promise<ProductSummary[]> {
  const response = await request<{ items: ProductSummary[] }>("/api/products");
  return response.items;
}

export async function listRuns(): Promise<AnalysisRun[]> {
  return request<AnalysisRun[]>("/api/analyze/runs");
}

export async function getProductInsight(productId: string): Promise<ProductInsight> {
  return request<ProductInsight>(`/api/products/${productId}/insights`);
}

export async function analyzeProduct(productId: string, forceRefresh = true): Promise<ProductInsight> {
  return request<ProductInsight>("/api/analyze/product", {
    method: "POST",
    body: JSON.stringify({ product_id: productId, force_refresh: forceRefresh }),
    headers: {
      "Content-Type": "application/json"
    }
  });
}

export async function compareProducts(productIds: string[], forceRefresh = true): Promise<CompareResult> {
  return request<CompareResult>("/api/analyze/compare", {
    method: "POST",
    body: JSON.stringify({ product_ids: productIds, force_refresh: forceRefresh }),
    headers: {
      "Content-Type": "application/json"
    }
  });
}

export async function importReviews(file: File) {
  const body = new FormData();
  body.append("file", file);
  return request<{
    imported_products: number;
    imported_reviews: number;
    duplicate_reviews: number;
    product_ids: string[];
  }>("/api/reviews/import", {
    method: "POST",
    body
  });
}
