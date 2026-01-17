from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel


class ContractBase(BaseModel):
    title: str
    description: Optional[str] = None
    reference_number: str
    template_format: str
    required_fields: List[str]
    guidelines: Optional[Dict[str, Any]] = None
    desired_timeline_days: int
    max_budget: float
    min_guarantee_period_months: int
    required_features: Optional[List[str]] = None
    optional_features: Optional[List[str]] = None


class ContractCreate(ContractBase):
    status: Optional[str] = "draft"


class ContractUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    template_format: Optional[str] = None
    required_fields: Optional[List[str]] = None
    guidelines: Optional[Dict[str, Any]] = None
    desired_timeline_days: Optional[int] = None
    max_budget: Optional[float] = None
    min_guarantee_period_months: Optional[int] = None
    required_features: Optional[List[str]] = None
    optional_features: Optional[List[str]] = None
    status: Optional[str] = None
    deadline: Optional[datetime] = None


class Contract(ContractBase):
    id: int
    status: str
    published_at: Optional[datetime] = None
    deadline: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True