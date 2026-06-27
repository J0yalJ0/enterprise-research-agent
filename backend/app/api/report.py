from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel
from typing import Any
from app.reports.pdf_generator import build_company_pdf
from app.reports.ppt_generator import build_company_ppt

router = APIRouter(prefix="/reports")

class CompanyDataRequest(BaseModel):
    companyData: Any

@router.post("/pdf")
async def generate_pdf(request: CompanyDataRequest):
    if not request.companyData or not request.companyData.get("name"):
        raise HTTPException(status_code=400, detail="companyData is required")

    pdf_bytes = build_company_pdf(request.companyData)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=company-report.pdf"}
    )

@router.post("/ppt")
async def generate_ppt(request: CompanyDataRequest):
    if not request.companyData or not request.companyData.get("name"):
        raise HTTPException(status_code=400, detail="companyData is required")

    ppt_bytes = build_company_ppt(request.companyData)
    return Response(
        content=ppt_bytes,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": "attachment; filename=company-report.pptx"}
    )
