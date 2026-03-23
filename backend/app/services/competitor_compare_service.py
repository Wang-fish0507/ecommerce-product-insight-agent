from statistics import mean


class CompetitorCompareService:
    def compare(self, product_insights: list[dict], recommendation_map: dict[str, dict]) -> dict:
        name_map = {item["product_id"]: item["product_name"] for item in product_insights}
        strength_diff = {item["product_id"]: item["top_strengths"][:3] for item in product_insights}
        weakness_diff = {item["product_id"]: item["top_weaknesses"][:3] for item in product_insights}
        audience_diff = {item["product_id"]: item["suitable_for"][:3] for item in product_insights}
        negative_intensity = {
            item["product_id"]: round(
                mean([cluster["risk_score"] + max(0.0, -cluster["sentiment_score"]) for cluster in item["clusters"]]) if item["clusters"] else 0.0,
                3,
            )
            for item in product_insights
        }
        best_product_id = max(recommendation_map, key=lambda product_id: recommendation_map[product_id]["overall_score"])
        highlights = [
            {
                "title": "Best Overall Candidate",
                "winner_product_id": best_product_id,
                "detail": f"{name_map[best_product_id]} combines stronger upside with lower downside intensity.",
            },
            {
                "title": "Risk Exposure",
                "winner_product_id": min(negative_intensity, key=negative_intensity.get),
                "detail": "Lower negative intensity indicates fewer severe complaints across themes.",
            },
        ]
        lowest_risk_product_id = min(negative_intensity, key=negative_intensity.get)
        summary = (
            f"{name_map[best_product_id]} leads on overall recommendation score, while "
            f"{name_map[lowest_risk_product_id]} shows the lowest negative issue intensity."
        )
        return {
            "product_ids": [item["product_id"] for item in product_insights],
            "highlights": highlights,
            "strength_diff": strength_diff,
            "weakness_diff": weakness_diff,
            "audience_diff": audience_diff,
            "negative_intensity": negative_intensity,
            "recommendation_matrix": recommendation_map,
            "summary": summary,
        }
