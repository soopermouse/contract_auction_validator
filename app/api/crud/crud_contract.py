from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.contract import Contract
from app.schemas.contract import ContractCreate, ContractUpdate
from datetime import datetime

def get_contract(db: Session, contract_id: int) -> Optional[Contract]:
    """Get contract by ID"""
    return db.query(Contract).filter(Contract.id == contract_id).first()

def get_contract_by_reference(db: Session, reference_number: str) -> Optional[Contract]:
    """Get contract by reference number"""
    return db.query(Contract).filter(Contract.reference_number == reference_number).first()

def get_contracts(db: Session, skip: int = 0, limit: int = 100) -> List[Contract]:
    """Get multiple contracts"""
    return db.query(Contract).offset(skip).limit(limit).all()

def create_contract(db: Session, contract: ContractCreate) -> Contract:
    """Create a new contract"""
    db_contract = Contract(
        title=contract.title,
        description=contract.description,
        reference_number=contract.reference_number,
        template_format=contract.template_format,
        required_fields=contract.required_fields,
        guidelines=contract.guidelines,
        desired_timeline_days=contract.desired_timeline_days,
        max_budget=contract.max_budget,
        min_guarantee_period_months=contract.min_guarantee_period_months,
        required_features=contract.required_features,
        optional_features=contract.optional_features,
        status=contract.status if hasattr(contract, 'status') else "draft"
    )
    db.add(db_contract)
    db.commit()
    db.refresh(db_contract)
    return db_contract

def update_contract(db: Session, contract_id: int, contract_update: ContractUpdate) -> Optional[Contract]:
    """Update a contract"""
    db_contract = get_contract(db, contract_id)
    if db_contract:
        update_data = contract_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_contract, field, value)
        db.commit()
        db.refresh(db_contract)
    return db_contract

def delete_contract(db: Session, contract_id: int) -> bool:
    """Delete a contract"""
    db_contract = get_contract(db, contract_id)
    if db_contract:
        db.delete(db_contract)
        db.commit()
        return True
    return False

def publish_contract(db: Session, contract_id: int) -> Optional[Contract]:
    """Publish a contract"""
    db_contract = get_contract(db, contract_id)
    if db_contract:
        db_contract.status = "published"
        db_contract.published_at = datetime.now()
        db.commit()
        db.refresh(db_contract)
    return db_contract

def close_contract(db: Session, contract_id: int) -> Optional[Contract]:
    """Close a contract"""
    db_contract = get_contract(db, contract_id)
    if db_contract:
        db_contract.status = "closed"
        db.commit()
        db.refresh(db_contract)
    return db_contract