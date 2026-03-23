export type ProductSummary = {
  id: string;
  external_product_id: string;
  name: string;
  category?: string | null;
  brand?: string | null;
  review_count: number;
  latest_recommendation?: string | null;
  latest_score?: number | null;
  last_analyzed_at?: string | null;
};

export type AnalysisRun = {
  id: string;
  run_type: string;
  status: string;
  product_ids: string[];
  summary?: string | null;
  recommendation?: string | null;
  overall_score?: number | null;
  started_at: string;
  completed_at?: string | null;
};

export type WorkflowStep = {
  step: string;
  status: string;
  detail?: string | null;
  started_at?: string | null;
  completed_at?: string | null;
};

export type ClusterInsight = {
  cluster_label: number;
  topic_name: string;
  review_count: number;
  share: number;
  sentiment_score: number;
  sentiment_label: string;
  keywords: string[];
  representative_reviews: {
    text: string;
    score: number;
    sentiment_label: string;
    sentiment_score: number;
  }[];
  risk_score: number;
};

export type Recommendation = {
  recommendation: "recommend" | "cautious" | "not_recommended";
  overall_score: number;
  summary: string;
  reasons: string[];
  risks: string[];
  suggested_actions: string[];
};

export type ProductInsight = {
  product_id: string;
  product_name: string;
  review_count: number;
  summary: string;
  top_strengths: string[];
  top_weaknesses: string[];
  high_risk_issues: { topic: string; risk_score: number; detail: string }[];
  user_focuses: string[];
  suitable_for: string[];
  unsuitable_for: string[];
  purchase_concerns: string[];
  improvement_opportunities: string[];
  clusters: ClusterInsight[];
  recommendation: Recommendation;
  workflow_trace: WorkflowStep[];
  generated_at: string;
};

export type CompareHighlight = {
  title: string;
  winner_product_id?: string | null;
  detail: string;
};

export type CompareResult = {
  product_ids: string[];
  highlights: CompareHighlight[];
  strength_diff: Record<string, string[]>;
  weakness_diff: Record<string, string[]>;
  audience_diff: Record<string, string[]>;
  negative_intensity: Record<string, number>;
  recommendation_matrix: Record<string, Recommendation>;
  summary: string;
  generated_at: string;
};
