from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from app.models.offer import Offer
from app.schemas.offer import OfferCreate, OfferUpdate


def get_offer(db: Session, offer_id: int) -> Optional[Offer]:
    """Get offer by ID"""
    return db.query(Offer).filter(Offer.id == offer_id).first()


def get_offers_by_contract(db: Session, contract_id: int, skip: int = 0, limit: int = 100) -> List[Offer]:
    """Get offers for a contract"""
    return db.query(Offer).filter(Offer.contract_id == contract_id).offset(skip).limit(limit).all()


def get_offers_by_company(db: Session, company_id: str, skip: int = 0, limit: int = 100) -> List[Offer]:
    """Get offers from a company"""
    return db.query(Offer).filter(Offer.company_id == company_id).offset(skip).limit(limit).all()


def count_offers_by_company(db: Session, company_id: str) -> int:
    """Count offers from a company"""
    return db.query(Offer).filter(Offer.company_id == company_id).count()


def get_historical_offers(db: Session, limit: int = 100) -> List[Dict[str, Any]]:
    """Get historical offers for ML training"""
    offers = db.query(Offer).filter(Offer.overall_score != None).limit(limit).all()

    historical_data = []
    for offer in offers:
        historical_data.append({
            "id": offer.id,
            "format_score": offer.format_score or 5.0,
            "company_reputation_score": offer.company_reputation_score or 5.0,
            "feature_score": offer.feature_score or 5.0,
            "timeline_score": offer.timeline_score or 5.0,
            "guarantee_score": offer.guarantee_score or 5.0,
            "cost_score": offer.cost_score or 5.0,
            "overall_score": offer.overall_score or 5.0,
            "proposed_timeline_days": offer.proposed_timeline_days or 30,
            "total_cost": offer.total_cost or 100000,
            "guarantee_period_months": offer.guarantee_period_months or 12,
            "features_offered": offer.features_offered or [],
            "government_check_details": offer.government_check_details or {}
        })

    return historical_data


def create_offer(db: Session, offer: Dict[str, Any]) -> Offer:
    """Create a new offer"""
    db_offer = Offer(
        contract_id=offer.get("contract_id"),
        company_id=offer.get("company_id"),
        company_name=offer.get("company_name"),
        submitted_data=offer.get("submitted_data"),
        validated_data=offer.get("validated_data"),
        proposed_timeline_days=offer.get("proposed_timeline_days"),
        total_cost=offer.get("total_cost"),
        guarantee_period_months=offer.get("guarantee_period_months"),
        features_offered=offer.get("features_offered"),
        format_compliant=offer.get("format_compliant", False),
        validation_errors=offer.get("validation_errors"),
        government_check_status="pending",
        status="submitted"
    )
    db.add(db_offer)
    db.commit()
    db.refresh(db_offer)
    return db_offer


def update_offer(db: Session, offer_id: int, offer_update: Dict[str, Any]) -> Optional[Offer]:
    """Update an offer"""
    db_offer = get_offer(db, offer_id)
    if db_offer:
        for field, value in offer_update.items():
            setattr(db_offer, field, value)
        db.commit()
        db.refresh(db_offer)
    return db_offer


def delete_offer(db: Session, offer_id: int) -> bool:
    """Delete an offer"""
    db_offer = get_offer(db, offer_id)
    if db_offer:
        db.delete(db_offer)
        db.commit()
        return True
    return False


def accept_offer(db: Session, offer_id: int) -> Optional[Offer]:
    """Accept an offer"""
    db_offer = get_offer(db, offer_id)
    if db_offer:
        db_offer.status = "accepted"
        db.commit()
        db.refresh(db_offer)
    return db_offer


def reject_offer(db: Session, offer_id: int) -> Optional[Offer]:
    """Reject an offer"""
    db_offer = get_offer(db, offer_id)
    if db_offer:
        db_offer.status = "rejected"
        db.commit()
        db.refresh(db_offer)
    return db_offer