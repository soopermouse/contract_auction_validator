from typing import Dict, List
import numpy as np
from sklearn.preprocessing import MinMaxScaler


class OfferScoringService:
    def __init__(self, contract_guidelines: Dict):
        self.guidelines = contract_guidelines
        self.scaler = MinMaxScaler(feature_range=(0, 10))

    def calculate_scores(self, offer_data: Dict, all_offers: List[Dict]) -> Dict:
        """Calculate all scores for an offer"""
        scores = {}

        # Format score (binary)
        scores["format_score"] = 10.0 if offer_data.get("format_compliant") else 0.0

        # Company reputation score
        gov_check = offer_data.get("government_check_details", {})
        scores["company_reputation_score"] = gov_check.get("reputation_score", 5.0)

        # Feature score
        scores["feature_score"] = self._calculate_feature_score(offer_data)

        # Timeline score
        scores["timeline_score"] = self._calculate_timeline_score(offer_data)

        # Guarantee score
        scores["guarantee_score"] = self._calculate_guarantee_score(offer_data)

        # Cost score (relative to other offers)
        scores["cost_score"] = self._calculate_cost_score(offer_data, all_offers)

        # Overall weighted score
        scores["overall_score"] = self._calculate_overall_score(scores)

        return scores

    def _calculate_feature_score(self, offer: Dict) -> float:
        """Score based on features offered vs required"""
        required_features = self.guidelines.get("required_features", [])
        offered_features = offer.get("features_offered", [])

        if not required_features:
            return 7.0  # Default if no requirements specified

        offered_set = set(offered_features)
        required_set = set(required_features)

        coverage = len(offered_set.intersection(required_set)) / len(required_set)

        extra_features = len(offered_set - required_set)
        extra_score = min(extra_features * 0.5, 2)

        return min(10, coverage * 8 + extra_score)

    def _calculate_timeline_score(self, offer: Dict) -> float:
        """Score based on proposed timeline"""
        desired_timeline = self.guidelines.get("desired_timeline_days")
        proposed_timeline = offer.get("proposed_timeline_days")

        if not desired_timeline or not proposed_timeline:
            return 5.0

        if proposed_timeline <= desired_timeline:
            return 10.0
        elif proposed_timeline <= desired_timeline * 1.2:
            return 7.0
        elif proposed_timeline <= desired_timeline * 1.5:
            return 4.0
        else:
            return 1.0

    def _calculate_guarantee_score(self, offer: Dict) -> float:
        """Score based on guarantee period"""
        min_guarantee = self.guidelines.get("min_guarantee_period_months")
        offered_guarantee = offer.get("guarantee_period_months")

        if not min_guarantee or not offered_guarantee:
            return 5.0

        if offered_guarantee >= min_guarantee * 2:
            return 10.0
        elif offered_guarantee >= min_guarantee * 1.5:
            return 8.0
        elif offered_guarantee >= min_guarantee:
            return 6.0
        elif offered_guarantee >= min_guarantee * 0.5:
            return 3.0
        else:
            return 1.0

    def _calculate_cost_score(self, offer: Dict, all_offers: List[Dict]) -> float:
        """Score based on cost (lower is better)"""
        costs = [o.get("total_cost") for o in all_offers if o.get("total_cost")]

        if not costs or not offer.get("total_cost"):
            return 5.0

        costs_array = np.array(costs).reshape(-1, 1)
        normalized = self.scaler.fit_transform(costs_array)

        offer_idx = next((i for i, o in enumerate(all_offers) if o.get("id") == offer.get("id")), 0)
        normalized_cost = normalized[offer_idx][0]

        return 10 - normalized_cost

    def _calculate_overall_score(self, scores: Dict) -> float:
        """Calculate weighted overall score"""
        weights = {
            "format_score": 0.15,
            "company_reputation_score": 0.20,
            "feature_score": 0.25,
            "timeline_score": 0.15,
            "guarantee_score": 0.15,
            "cost_score": 0.10
        }

        overall = 0
        for key, weight in weights.items():
            overall += scores.get(key, 5.0) * weight

        return round(overall, 2)