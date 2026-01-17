from typing import Dict, List, Any
from datetime import datetime
import logging

from app.models.offer import Offer
from app.models.contract import Contract
from app.services.scoring import OfferScoringService

logger = logging.getLogger(__name__)


class OfferAnalyzer:
    def __init__(self):
        self.scoring_service = None

    def analyze_single_offer(self, offer: Offer, contract: Contract) -> Dict[str, Any]:
        """Analyze a single offer and return scores"""
        # Prepare offer data for scoring
        offer_data = {
            "id": offer.id,
            "format_compliant": offer.format_compliant,
            "government_check_details": offer.government_check_details,
            "proposed_timeline_days": offer.proposed_timeline_days,
            "total_cost": offer.total_cost,
            "guarantee_period_months": offer.guarantee_period_months,
            "features_offered": offer.features_offered or [],
            "validation_errors": offer.validation_errors or []
        }

        # Get contract guidelines
        contract_guidelines = {
            "desired_timeline_days": contract.desired_timeline_days,
            "max_budget": contract.max_budget,
            "min_guarantee_period_months": contract.min_guarantee_period_months,
            "required_features": contract.required_features or [],
            "optional_features": contract.optional_features or []
        }

        # Initialize scoring service with contract guidelines
        self.scoring_service = OfferScoringService(contract_guidelines)

        # Get all offers for comparison (for cost scoring)
        from app import crud
        from app.database import SessionLocal
        db = SessionLocal()
        try:
            all_offers = crud.get_offers_by_contract(db, contract.id)
            all_offers_data = []
            for o in all_offers:
                all_offers_data.append({
                    "id": o.id,
                    "total_cost": o.total_cost,
                    "proposed_timeline_days": o.proposed_timeline_days
                })
        finally:
            db.close()

        # Calculate scores
        scores = self.scoring_service.calculate_scores(offer_data, all_offers_data)

        # Prepare analysis result
        analysis = {
            "format_score": scores.get("format_score", 0),
            "company_reputation_score": scores.get("company_reputation_score", 5),
            "feature_score": scores.get("feature_score", 5),
            "timeline_score": scores.get("timeline_score", 5),
            "guarantee_score": scores.get("guarantee_score", 5),
            "cost_score": scores.get("cost_score", 5),
            "overall_score": scores.get("overall_score", 5),
            "analysis_date": datetime.now().isoformat(),
            "recommendations": self._generate_recommendations(scores, offer_data)
        }

        return analysis

    def analyze_offers(self, offers: List[Offer]) -> List[Dict[str, Any]]:
        """Analyze multiple offers"""
        analyzed_offers = []

        for offer in offers:
            # Get contract for each offer
            from app import crud
            from app.database import SessionLocal
            db = SessionLocal()
            try:
                contract = crud.get_contract(db, offer.contract_id)
                if contract:
                    analysis = self.analyze_single_offer(offer, contract)
                    analyzed_offers.append({
                        "id": offer.id,
                        "company_name": offer.company_name,
                        "company_id": offer.company_id,
                        **analysis
                    })
            finally:
                db.close()

        return analyzed_offers

    def _generate_recommendations(self, scores: Dict[str, float], offer_data: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on scores"""
        recommendations = []

        if scores.get("format_score", 10) < 8:
            recommendations.append("Improve format compliance for higher score")

        if scores.get("company_reputation_score", 5) < 6:
            recommendations.append("Consider partnerships with more established companies")

        if scores.get("feature_score", 5) < 7:
            recommendations.append("Include more requested features in the offer")

        if scores.get("timeline_score", 5) < 6:
            recommendations.append("Reduce proposed timeline if possible")

        if scores.get("guarantee_score", 5) < 6:
            recommendations.append("Extend guarantee period to increase score")

        if scores.get("cost_score", 5) < 6:
            recommendations.append("Review cost structure for better competitiveness")

        return recommendations

    def compare_offers(self, offers: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Compare multiple offers"""
        if not offers:
            return {"error": "No offers to compare"}

        # Sort by overall score
        sorted_offers = sorted(
            offers,
            key=lambda x: x.get("overall_score", 0),
            reverse=True
        )

        # Calculate statistics
        total_offers = len(offers)
        avg_score = sum(o.get("overall_score", 0) for o in offers) / total_offers
        max_score = max(o.get("overall_score", 0) for o in offers)
        min_score = min(o.get("overall_score", 0) for o in offers)

        # Identify strengths and weaknesses
        strengths = []
        weaknesses = []

        for offer in sorted_offers[:3]:  # Top 3 offers
            company = offer.get("company_name", "Unknown")
            best_score = max(
                offer.get("format_score", 0),
                offer.get("company_reputation_score", 0),
                offer.get("feature_score", 0),
                offer.get("timeline_score", 0),
                offer.get("guarantee_score", 0),
                offer.get("cost_score", 0)
            )

            if best_score >= 8:
                strengths.append(f"{company}: Excellent performance in specific areas")

        return {
            "total_offers": total_offers,
            "average_score": round(avg_score, 2),
            "highest_score": round(max_score, 2),
            "lowest_score": round(min_score, 2),
            "top_offers": sorted_offers[:3],
            "strengths": strengths,
            "weaknesses": weaknesses,
            "comparison_date": datetime.now().isoformat()
        }