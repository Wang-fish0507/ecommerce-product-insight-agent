from __future__ import annotations

from collections import defaultdict

import numpy as np
from sklearn.cluster import KMeans

from app.ml.keywording import extract_keywords


class ClusteringService:
    def choose_cluster_count(self, item_count: int) -> int:
        if item_count <= 6:
            return 2
        if item_count <= 15:
            return 3
        return max(3, min(6, round(item_count**0.5)))

    def cluster(
        self,
        embeddings: np.ndarray,
        sentiment_scores: list[float] | np.ndarray | None = None,
        sentiment_labels: list[str] | None = None,
    ) -> np.ndarray:
        item_count = len(embeddings)
        if item_count == 0:
            return np.array([], dtype=int)
        if item_count == 1:
            return np.array([0], dtype=int)
        k = min(self.choose_cluster_count(item_count), item_count)
        features = self._build_feature_matrix(embeddings, sentiment_scores)
        model = KMeans(n_clusters=k, n_init=10, random_state=42)
        labels = model.fit_predict(features)
        if sentiment_labels and sentiment_scores is not None:
            labels = self._split_mixed_clusters(labels, sentiment_labels, sentiment_scores)
        return labels

    def group_indices(self, labels: np.ndarray) -> dict[int, list[int]]:
        grouped: dict[int, list[int]] = defaultdict(list)
        for idx, label in enumerate(labels.tolist()):
            grouped[int(label)].append(idx)
        return dict(grouped)

    def name_topic(self, texts: list[str], llm_provider) -> tuple[str, list[str]]:
        keywords = extract_keywords(texts)
        topic_name = llm_provider.summarize_topic(keywords, texts[:3])
        return topic_name.title(), keywords

    def _build_feature_matrix(
        self,
        embeddings: np.ndarray,
        sentiment_scores: list[float] | np.ndarray | None,
    ) -> np.ndarray:
        base = np.asarray(embeddings, dtype=float)
        if sentiment_scores is None or len(base) == 0:
            return base
        sentiment_array = np.asarray(sentiment_scores, dtype=float).reshape(-1, 1)
        mean_norm = float(np.linalg.norm(base, axis=1).mean()) if len(base) > 0 else 1.0
        sentiment_weight = max(mean_norm * 0.35, 0.35)
        return np.hstack([base, sentiment_array * sentiment_weight])

    def _split_mixed_clusters(
        self,
        labels: np.ndarray,
        sentiment_labels: list[str],
        sentiment_scores: list[float] | np.ndarray,
    ) -> np.ndarray:
        refined = labels.copy()
        grouped = self.group_indices(labels)
        next_label = int(labels.max()) + 1 if len(labels) else 0
        sentiment_scores = list(np.asarray(sentiment_scores, dtype=float).tolist())

        for label, indices in grouped.items():
            if len(indices) < 3:
                continue

            positive_group: list[int] = []
            negative_group: list[int] = []
            for index in indices:
                sentiment_label = sentiment_labels[index]
                sentiment_score = sentiment_scores[index]
                if sentiment_label == "positive" or (sentiment_label == "neutral" and sentiment_score >= 0):
                    positive_group.append(index)
                else:
                    negative_group.append(index)

            if not positive_group or not negative_group:
                continue

            minority_share = min(len(positive_group), len(negative_group)) / len(indices)
            if minority_share < 0.25:
                continue

            primary_group = positive_group if len(positive_group) >= len(negative_group) else negative_group
            secondary_group = negative_group if primary_group is positive_group else positive_group
            for index in primary_group:
                refined[index] = label
            for index in secondary_group:
                refined[index] = next_label
            next_label += 1

        return refined
