from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel


class OfferBase(BaseModel):
    contract_id: int
    company_id: str
    company_name: str
    submitted_data: Dict[str, Any]
    proposed_timeline_days: Optional[int] = None
    total_cost: Optional[float] = None
    guarantee_period_months: Optional[int] = None
    features_offered: Optional[List[str]] = None


class OfferCreate(OfferBase):
    pass


class OfferUpdate(BaseModel):
    validated_data: Optional[Dict[str, Any]] = None
    format_compliant: Optional[bool] = None
    validation_errors: Optional[List[str]] = None
    government_check_status: Optional[str] = None
    government_check_details: Optional[Dict[str, Any]] = None
    format_score: Optional[float] = None
    company_reputation_score: Optional[float] = None
    feature_score: Optional[float] = None
    timeline_score: Optional[float] = None
    guarantee_score: Optional[float] = None
    cost_score: Optional[float] = None
    overall_score: Optional[float] = None
    rank: Optional[int] = None
    status: Optional[str] = None


class Offer(OfferBase):
    id: int
    validated_data: Optional[Dict[str, Any]] = None
    format_compliant: bool
    validation_errors: Optional[List[str]] = None
    government_check_status: Optional[str] = None
    government_check_details: Optional[Dict[str, Any]] = None
    format_score: Optional[float] = None
    company_reputation_score: Optional[float] = None
    feature_score: Optional[float] = None
    timeline_score: Optional[float] = None
    guarantee_score: Optional[float] = None
    cost_score: Optional[float] = None
    overall_score: Optional[float] = None
    rank: Optional[int] = None
    status: str
    submitted_at: datetime
    reviewed_at: Optional[datetime] = None

    class Config:
        from_attributes = True