from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, JSON
from sqlalchemy.sql import func
from app.database import Base


class Contract(Base):
    __tablename__ = "contracts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    reference_number = Column(String(100), unique=True, index=True)
    template_format = Column(String(50), nullable=False)
    required_fields = Column(JSON, nullable=False)
    guidelines = Column(JSON)
    desired_timeline_days = Column(Integer)
    max_budget = Column(Float)
    min_guarantee_period_months = Column(Integer)
    required_features = Column(JSON)
    optional_features = Column(JSON)
    status = Column(String(20), default="draft")
    published_at = Column(DateTime(timezone=True))
    deadline = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())