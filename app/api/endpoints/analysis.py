from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import json

from app.database import get_db
from app import crud, schemas
from app.services.analysis import OfferAnalyzer
from app.services.ml.predictor import PredictiveScoringService

router = APIRouter()


@router.post("/analyze/{offer_id}")
async def analyze_offer(
        offer_id: int,
        db: Session = Depends(get_db)
):
    """Analyze a single offer with AI scoring"""
    offer = crud.get_offer(db, offer_id=offer_id)
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")

    contract = crud.get_contract(db, offer.contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    # Analyze offer
    analyzer = OfferAnalyzer()
    analysis_result = analyzer.analyze_single_offer(offer, contract)

    # Update offer with scores
    update_data = {
        "format_score": analysis_result.get("format_score"),
        "company_reputation_score": analysis_result.get("company_reputation_score"),
        "feature_score": analysis_result.get("feature_score"),
        "timeline_score": analysis_result.get("timeline_score"),
        "guarantee_score": analysis_result.get("guarantee_score"),
        "cost_score": analysis_result.get("cost_score"),
        "overall_score": analysis_result.get("overall_score"),
        "status": "analyzed"
    }

    crud.update_offer(db, offer_id=offer_id, offer_update=update_data)

    return {
        "offer_id": offer_id,
        "analysis": analysis_result,
        "message": "Offer analyzed successfully"
    }


@router.post("/analyze-contract/{contract_id}")
async def analyze_contract_offers(
        contract_id: int,
        use_ml: bool = True,
        db: Session = Depends(get_db)
):
    """Analyze all offers for a contract"""
    contract = crud.get_contract(db, contract_id=contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    offers = crud.get_offers_by_contract(db, contract_id=contract_id)
    if not offers:
        raise HTTPException(status_code=404, detail="No offers found for this contract")

    analyzer = OfferAnalyzer()
    ml_predictor = PredictiveScoringService() if use_ml else None

    analyzed_offers = []
    for offer in offers:
        # Basic analysis
        analysis = analyzer.analyze_single_offer(offer, contract)

        # ML prediction if enabled
        if ml_predictor and offer.government_check_details:
            try:
                historical_data = crud.get_historical_offers(db, limit=100)
                ml_prediction = await ml_predictor.get_predictive_score(
                    {
                        "format_score": analysis.get("format_score", 5),
                        "company_reputation_score": analysis.get("company_reputation_score", 5),
                        "feature_score": analysis.get("feature_score", 5),
                        "timeline_score": analysis.get("timeline_score", 5),
                        "guarantee_score": analysis.get("guarantee_score", 5),
                        "cost_score": analysis.get("cost_score", 5),
                        "proposed_timeline_days": offer.proposed_timeline_days,
                        "total_cost": offer.total_cost,
                        "guarantee_period_months": offer.guarantee_period_months,
                        "features_offered": offer.features_offered,
                        "government_check_details": offer.government_check_details
                    },
                    historical_data
                )
                analysis["ml_prediction"] = ml_prediction
            except Exception as e:
                analysis["ml_error"] = str(e)

        analyzed_offers.append({
            "offer_id": offer.id,
            "company_name": offer.company_name,
            "analysis": analysis
        })

    # Rank offers
    ranked_offers = sorted(
        analyzed_offers,
        key=lambda x: x["analysis"].get("overall_score", 0),
        reverse=True
    )

    # Assign ranks
    for i, offer in enumerate(ranked_offers):
        offer["rank"] = i + 1
        crud.update_offer(db, offer_id=offer["offer_id"], offer_update={"rank": i + 1})

    return {
        "contract_id": contract_id,
        "total_offers": len(offers),
        "analyzed_offers": ranked_offers,
        "top_3": ranked_offers[:3]
    }


@router.get("/results/{contract_id}")
async def get_analysis_results(
        contract_id: int,
        db: Session = Depends(get_db)
):
    """Get analysis results for a contract"""
    contract = crud.get_contract(db, contract_id=contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    offers = crud.get_offers_by_contract(db, contract_id=contract_id)

    # Get top offers by score
    top_offers = sorted(
        offers,
        key=lambda x: x.overall_score or 0,
        reverse=True
    )[:3]

    # Prepare response
    results = []
    for i, offer in enumerate(top_offers):
        results.append({
            "rank": i + 1,
            "offer_id": offer.id,
            "company_name": offer.company_name,
            "company_id": offer.company_id,
            "overall_score": offer.overall_score,
            "format_score": offer.format_score,
            "company_reputation_score": offer.company_reputation_score,
            "feature_score": offer.feature_score,
            "timeline_score": offer.timeline_score,
            "guarantee_score": offer.guarantee_score,
            "cost_score": offer.cost_score,
            "total_cost": offer.total_cost,
            "proposed_timeline_days": offer.proposed_timeline_days,
            "guarantee_period_months": offer.guarantee_period_months,
            "status": offer.status
        })

    # Calculate statistics
    if offers:
        avg_score = sum(o.overall_score or 0 for o in offers) / len(offers)
        compliant_count = sum(1 for o in offers if o.format_compliant)
    else:
        avg_score = 0
        compliant_count = 0

    return {
        "contract_id": contract_id,
        "contract_title": contract.title,
        "total_offers": len(offers),
        "compliant_offers": compliant_count,
        "average_score": round(avg_score, 2),
        "top_offers": results
    }