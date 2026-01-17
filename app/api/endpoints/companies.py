from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app import crud, schemas
from app.services.government_api import GovernmentAPIService
from app.core.security import security_service

router = APIRouter()


@router.post("/verify/{company_id}")
async def verify_company(
        company_id: str,
        db: Session = Depends(get_db),
        current_user: schemas.User = Depends(security_service.get_current_user)
):
    """Verify company with government API"""
    gov_api = GovernmentAPIService()
    verification_result = await gov_api.verify_company(company_id)

    return {
        "company_id": company_id,
        "verification": verification_result,
        "timestamp": "2024-01-15T10:30:00Z"
    }


@router.get("/search")
async def search_companies(
        query: str,
        db: Session = Depends(get_db),
        current_user: schemas.User = Depends(security_service.get_current_user)
):
    """Search for companies"""
    # This would integrate with government API search
    # For now, return mock data
    companies = []

    if query:
        # Mock search results
        mock_companies = [
            {
                "id": "COMP001",
                "name": "Tech Solutions Inc.",
                "address": "123 Tech Street, Silicon Valley",
                "registration_date": "2015-03-15",
                "status": "active"
            },
            {
                "id": "COMP002",
                "name": "Digital Innovations Ltd.",
                "address": "456 Digital Ave, Tech City",
                "registration_date": "2018-07-22",
                "status": "active"
            },
            {
                "id": "COMP003",
                "name": "Cloud Systems Corp.",
                "address": "789 Cloud Road, Data Center",
                "registration_date": "2020-11-30",
                "status": "active"
            }
        ]

        # Filter by query
        companies = [
            company for company in mock_companies
            if query.lower() in company["name"].lower() or query in company["id"]
        ]

    return {
        "query": query,
        "results": companies,
        "total": len(companies)
    }


@router.get("/reputation/{company_id}")
async def get_company_reputation(
        company_id: str,
        db: Session = Depends(get_db),
        current_user: schemas.User = Depends(security_service.get_current_user)
):
    """Get company reputation score"""
    # Check if we have cached reputation
    offers = crud.get_offers_by_company(db, company_id=company_id)

    if offers:
        # Calculate average reputation from existing offers
        reputation_scores = [
            offer.company_reputation_score for offer in offers
            if offer.company_reputation_score is not None
        ]

        if reputation_scores:
            avg_reputation = sum(reputation_scores) / len(reputation_scores)
            return {
                "company_id": company_id,
                "reputation_score": round(avg_reputation, 2),
                "source": "historical_data",
                "total_offers": len(offers)
            }

    # If no historical data, verify with government API
    gov_api = GovernmentAPIService()
    verification = await gov_api.verify_company(company_id)

    return {
        "company_id": company_id,
        "reputation_score": verification.get("reputation_score", 5.0),
        "source": "government_api",
        "details": verification.get("details", {})
    }


@router.get("/{company_id}/offers")
async def get_company_offers(
        company_id: str,
        skip: int = 0,
        limit: int = 50,
        db: Session = Depends(get_db),
        current_user: schemas.User = Depends(security_service.get_current_user)
):
    """Get all offers from a company"""
    offers = crud.get_offers_by_company(
        db, company_id=company_id, skip=skip, limit=limit
    )

    # Calculate statistics
    total_offers = crud.count_offers_by_company(db, company_id=company_id)

    if offers:
        avg_score = sum(o.overall_score or 0 for o in offers) / len(offers)
        accepted_offers = sum(1 for o in offers if o.status == "accepted")
    else:
        avg_score = 0
        accepted_offers = 0

    return {
        "company_id": company_id,
        "total_offers": total_offers,
        "average_score": round(avg_score, 2),
        "accepted_offers": accepted_offers,
        "offers": offers
    }