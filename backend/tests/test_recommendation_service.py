from app.services.recommendation_service import RecommendationService


def test_recommendation_builds_recommend_result_for_strong_signal():
    service = RecommendationService()
    insight = {
        "review_count": 42,
        "high_risk_issues": [],
        "purchase_concerns": ["Noise"],
        "top_strengths": ["Users like battery life."],
        "improvement_opportunities": ["Improve fan noise"],
    }
    clusters = [
        {"sentiment_score": 0.8, "share": 0.5, "risk_score": 0.0},
        {"sentiment_score": 0.3, "share": 0.3, "risk_score": 0.1},
        {"sentiment_score": -0.1, "share": 0.2, "risk_score": 0.1},
    ]
    result = service.build(insight=insight, clusters=clusters, average_rating=4.6)
    assert result["recommendation"] == "recommend"
    assert result["overall_score"] >= 75
