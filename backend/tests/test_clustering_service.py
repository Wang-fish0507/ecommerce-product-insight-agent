import numpy as np

from app.services.clustering_service import ClusteringService


def test_clustering_groups_embeddings():
    service = ClusteringService()
    embeddings = np.array(
        [
            [1.0, 0.9],
            [0.9, 1.0],
            [-1.0, -0.8],
            [-0.8, -1.0],
        ]
    )
    labels = service.cluster(embeddings)
    assert len(labels) == 4
    assert len(set(labels.tolist())) == 2


def test_clustering_splits_mixed_sentiment_clusters():
    service = ClusteringService()
    embeddings = np.array(
        [
            [1.0, 1.0],
            [1.0, 1.0],
            [1.0, 1.0],
            [1.0, 1.0],
        ]
    )
    labels = service.cluster(
        embeddings,
        sentiment_scores=[0.8, 0.7, -0.7, -0.8],
        sentiment_labels=["positive", "positive", "negative", "negative"],
    )
    assert len(set(labels.tolist())) == 2
    assert labels[0] == labels[1]
    assert labels[2] == labels[3]
    assert labels[0] != labels[2]
