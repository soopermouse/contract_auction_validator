from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, JSON, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Offer(Base):
    __tablename__ = "offers"

    id = Column(Integer, primary_key=True, index=True)
    contract_id = Column(Integer, ForeignKey("contracts.id"), nullable=False)
    company_id = Column(String(100), nullable=False)
    company_name = Column(String(255), nullable=False)
    submitted_data = Column(JSON, nullable=False)
    validated_data = Column(JSON)
    proposed_timeline_days = Column(Integer)
    total_cost = Column(Float)
    guarantee_period_months = Column(Integer)
    features_offered = Column(JSON)
    format_compliant = Column(Boolean, default=False)
    validation_errors = Column(JSON)
    government_check_status = Column(String(20))
    government_check_details = Column(JSON)
    format_score = Column(Float)
    company_reputation_score = Column(Float)
    feature_score = Column(Float)
    timeline_score = Column(Float)
    guarantee_score = Column(Float)
    cost_score = Column(Float)
    overall_score = Column(Float)
    rank = Column(Integer)
    status = Column(String(20), default="submitted")
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())
    reviewed_at = Column(DateTime(timezone=True))

    contract = relationship("Contract", back_populates="offers")