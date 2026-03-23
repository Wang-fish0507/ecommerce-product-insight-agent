class RecommendationService:
    def build(self, insight: dict, clusters: list[dict], average_rating: float | None = None) -> dict:
        positive_score = sum(max(0.0, cluster["sentiment_score"]) * cluster["share"] for cluster in clusters) * 40
        negative_penalty = sum((cluster["risk_score"] + max(0.0, -cluster["sentiment_score"])) * cluster["share"] for cluster in clusters) * 35
        rating_bonus = ((average_rating or 3.5) - 3.0) * 12
        volume_bonus = min(12.0, insight["review_count"] * 0.35)
        overall_score = max(0.0, min(100.0, 55 + positive_score - negative_penalty + rating_bonus + volume_bonus))

        if overall_score >= 75:
            recommendation = "recommend"
        elif overall_score >= 55:
            recommendation = "cautious"
        else:
            recommendation = "not_recommended"

        risks = [item["topic"] for item in insight["high_risk_issues"]] or insight["purchase_concerns"][:2]
        reasons = insight["top_strengths"][:3]
        suggested_actions = insight["improvement_opportunities"][:3]
        summary = (
            f"Overall score {overall_score:.0f}. Recommendation is {recommendation.replace('_', ' ')} "
            f"based on upside themes versus complaint intensity."
        )
        return {
            "recommendation": recommendation,
            "overall_score": round(overall_score, 1),
            "summary": summary,
            "reasons": reasons,
            "risks": risks,
            "suggested_actions": suggested_actions,
        }
