from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional
import io

from app.database import get_db
from app import crud
from app.services.export_service import ExportService, ExportFormat
from app.core.security import security_service

router = APIRouter()


@router.get("/contract/{contract_id}")
async def export_contract_data(
        contract_id: int,
        format: str = "json",
        db: Session = Depends(get_db),
        current_user: schemas.User = Depends(security_service.get_current_user)
):
    """Export contract data in various formats"""
    contract = crud.get_contract(db, contract_id=contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    offers = crud.get_offers_by_contract(db, contract_id=contract_id)

    # Prepare data for export
    offers_data = []
    for offer in offers:
        offers_data.append({
            "id": offer.id,
            "company_name": offer.company_name,
            "company_id": offer.company_id,
            "overall_score": offer.overall_score,
            "total_cost": offer.total_cost,
            "proposed_timeline_days": offer.proposed_timeline_days,
            "guarantee_period_months": offer.guarantee_period_months,
            "format_score": offer.format_score,
            "company_reputation_score": offer.company_reputation_score,
            "feature_score": offer.feature_score,
            "timeline_score": offer.timeline_score,
            "guarantee_score": offer.guarantee_score,
            "cost_score": offer.cost_score,
            "status": offer.status,
            "submitted_at": offer.submitted_at.isoformat() if offer.submitted_at else None,
            "format_compliant": offer.format_compliant,
            "government_check_status": offer.government_check_status
        })

    contract_data = {
        "id": contract.id,
        "title": contract.title,
        "reference_number": contract.reference_number,
        "desired_timeline_days": contract.desired_timeline_days,
        "max_budget": contract.max_budget,
        "min_guarantee_period_months": contract.min_guarantee_period_months,
        "status": contract.status,
        "created_at": contract.created_at.isoformat() if contract.created_at else None
    }

    export_service = ExportService()

    try:
        # Convert format string to enum
        export_format = ExportFormat(format.lower())

        # Export data
        if export_format == ExportFormat.JSON:
            export_data = {
                "contract": contract_data,
                "offers": offers_data,
                "export_info": {
                    "total_offers": len(offers),
                    "export_format": "json"
                }
            }
            output = io.BytesIO()
            import json
            output.write(json.dumps(export_data, indent=2, default=str).encode('utf-8'))
            output.seek(0)

            return StreamingResponse(
                output,
                media_type="application/json",
                headers={
                    "Content-Disposition": f"attachment; filename=contract_{contract_id}.json"
                }
            )

        elif export_format == ExportFormat.CSV:
            import pandas as pd
            df = pd.DataFrame(offers_data)
            output = io.BytesIO()
            df.to_csv(output, index=False)
            output.seek(0)

            return StreamingResponse(
                output,
                media_type="text/csv",
                headers={
                    "Content-Disposition": f"attachment; filename=contract_{contract_id}_offers.csv"
                }
            )

        elif export_format == ExportFormat.EXCEL:
            output = export_service.export_offers(offers_data, ExportFormat.EXCEL)

            return StreamingResponse(
                output,
                media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                headers={
                    "Content-Disposition": f"attachment; filename=contract_{contract_id}.xlsx"
                }
            )

        elif export_format == ExportFormat.PDF:
            output = export_service.export_analysis_report(contract_data, {"offers": offers_data}, ExportFormat.PDF)

            return StreamingResponse(
                output,
                media_type="application/pdf",
                headers={
                    "Content-Disposition": f"attachment; filename=contract_{contract_id}_report.pdf"
                }
            )

        else:
            raise HTTPException(status_code=400, detail=f"Unsupported format: {format}")

    except ValueError:
        raise HTTPException(status_code=400, detail=f"Unsupported format: {format}")


@router.get("/analysis/{contract_id}")
async def export_analysis(
        contract_id: int,
        format: str = "pdf",
        db: Session = Depends(get_db),
        current_user: schemas.User = Depends(security_service.get_current_user)
):
    """Export analysis results"""
    from app.api.endpoints.analysis import get_analysis_results

    # Get analysis results
    analysis_results = await get_analysis_results(contract_id, db)

    contract = crud.get_contract(db, contract_id=contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    contract_data = {
        "id": contract.id,
        "title": contract.title,
        "reference_number": contract.reference_number
    }

    export_service = ExportService()

    try:
        export_format = ExportFormat(format.lower())

        if export_format == ExportFormat.PDF:
            output = export_service.export_analysis_report(
                contract_data,
                analysis_results,
                ExportFormat.PDF
            )

            return StreamingResponse(
                output,
                media_type="application/pdf",
                headers={
                    "Content-Disposition": f"attachment; filename=analysis_{contract_id}.pdf"
                }
            )

        else:
            # For other formats, export as offers data
            offers = crud.get_offers_by_contract(db, contract_id=contract_id)
            offers_data = []
            for offer in offers:
                offers_data.append({
                    "company_name": offer.company_name,
                    "overall_score": offer.overall_score,
                    "total_cost": offer.total_cost,
                    "rank": offer.rank
                })

            output = export_service.export_offers(offers_data, export_format)

            filename = f"analysis_{contract_id}"
            if export_format == ExportFormat.EXCEL:
                filename += ".xlsx"
                media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            elif export_format == ExportFormat.CSV:
                filename += ".csv"
                media_type = "text/csv"
            else:  # JSON
                filename += ".json"
                media_type = "application/json"

            return StreamingResponse(
                output,
                media_type=media_type,
                headers={
                    "Content-Disposition": f"attachment; filename={filename}"
                }
            )

    except ValueError:
        raise HTTPException(status_code=400, detail=f"Unsupported format: {format}")