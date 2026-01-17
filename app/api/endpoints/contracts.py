from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import crud, schemas
from app.services.validation import ContractValidator

router = APIRouter()


@router.post("/", response_model=schemas.Contract)
def create_contract(
        contract: schemas.ContractCreate,
        db: Session = Depends(get_db)
):
    return crud.create_contract(db=db, contract=contract)


@router.post("/{contract_id}/submit-offer")
async def submit_offer(
        contract_id: int,
        company_id: str,
        submission: dict,
        db: Session = Depends(get_db)
):
    contract = crud.get_contract(db, contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    validator = ContractValidator(contract)
    is_compliant, errors = validator.validate_format(submission)

    if not is_compliant:
        return {
            "status": "rejected",
            "errors": errors,
            "message": "Format validation failed"
        }

    validated_data = validator.validate_content(submission)
    proposal_details = validator.extract_proposal_details(validated_data)

    offer_data = {
        "contract_id": contract_id,
        "company_id": company_id,
        "company_name": submission.get("company_name", ""),
        "submitted_data": submission,
        "validated_data": validated_data,
        "format_compliant": is_compliant,
        "validation_errors": errors,
        **proposal_details
    }

    offer = crud.create_offer(db=db, offer=offer_data)

    return {
        "status": "submitted",
        "offer_id": offer.id,
        "message": "Offer submitted successfully"
    }


@router.get("/{contract_id}/top-offers")
def get_top_offers(
        contract_id: int,
        limit: int = 3,
        db: Session = Depends(get_db)
):
    offers = crud.get_offers_by_contract(db, contract_id)

    from app.services.analysis import OfferAnalyzer
    analyzer = OfferAnalyzer()
    analyzed_offers = analyzer.analyze_offers(offers)

    top_offers = sorted(
        analyzed_offers,
        key=lambda x: x.get("overall_score", 0),
        reverse=True
    )[:limit]

    return {
        "contract_id": contract_id,
        "total_offers": len(offers),
        "top_offers": top_offers
    }