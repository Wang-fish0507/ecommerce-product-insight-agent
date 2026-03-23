import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


class RepresentativeCommentService:
    def select(
        self,
        texts: list[str],
        embeddings: np.ndarray,
        sentiment_labels: list[str] | None = None,
        sentiment_scores: list[float] | None = None,
        limit: int = 3,
    ) -> list[dict]:
        if not texts:
            return []
        centroid = embeddings.mean(axis=0, keepdims=True)
        scores = cosine_similarity(embeddings, centroid).reshape(-1)
        ranked_indices = np.argsort(scores)[::-1]
        picked: list[dict] = []
        seen_snippets: set[str] = set()
        for idx in ranked_indices:
            snippet = texts[idx][:50]
            if snippet in seen_snippets:
                continue
            seen_snippets.add(snippet)
            picked.append(
                {
                    "text": texts[idx],
                    "score": float(scores[idx]),
                    "sentiment_label": (sentiment_labels[idx] if sentiment_labels else "neutral"),
                    "sentiment_score": float(sentiment_scores[idx]) if sentiment_scores else 0.0,
                }
            )
            if len(picked) >= limit:
                break
        return picked
