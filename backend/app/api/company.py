from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Any, Dict, List, Optional
import uuid

from app.integrations.fmp_client import fmp_client

router = APIRouter()

class KPIMetrics(BaseModel):
    overallScore: float
    growthScore: float
    riskScore: float
    innovationScore: float

class FinancialMetric(BaseModel):
    year: str
    revenue: float
    netIncome: float
    margin: float

class SentimentDistribution(BaseModel):
    date: str
    positive: float
    neutral: float
    negative: float

class MarketShareItem(BaseModel):
    name: str
    share: float
    color: str

class LeadershipMember(BaseModel):
    name: str
    role: str
    bio: str
    avatar: str

class ProductItem(BaseModel):
    name: str
    description: str
    segment: str

class CompetitorData(BaseModel):
    name: str
    ticker: str
    marketCap: str
    revenue: str
    share: float
    strengths: List[str]
    weaknesses: List[str]
    opportunities: List[str]
    threats: List[str]

class CompanyData(BaseModel):
    id: str
    name: str
    ticker: str
    overview: str
    industry: str
    founded: str
    employees: str
    headquarters: str
    businessModel: str
    revenueStreams: List[str]
    kpis: KPIMetrics
    financials: List[FinancialMetric]
    sentimentHistory: List[SentimentDistribution]
    marketShare: List[MarketShareItem]
    leadership: List[LeadershipMember]
    products: List[ProductItem]
    competitors: List[CompetitorData]

class CompanyAnalyzeRequest(BaseModel):
    company: str


def _build_headquarters(profile: Dict[str, Any]) -> str:
    parts = [profile.get("address"), profile.get("city"), profile.get("state"), profile.get("country")]
    return ", ".join([part for part in parts if part]) or "Headquarters information unavailable"


def _build_financials(financials: list[Dict[str, Any]]) -> List[FinancialMetric]:
    result: List[FinancialMetric] = []
    for row in financials[:5]:
        try:
            revenue = float(row.get("revenue", 0) or 0)
            net_income = float(row.get("netIncome", 0) or 0)
            margin = (net_income / revenue * 100) if revenue else 0.0
        except (TypeError, ValueError):
            revenue = 0.0
            net_income = 0.0
            margin = 0.0

        result.append(
            FinancialMetric(
                year=str(row.get("date", ""))[:4],
                revenue=round(revenue / 1_000_000_000, 2),
                netIncome=round(net_income / 1_000_000_000, 2),
                margin=round(margin, 1)
            )
        )
    return result


def _build_kpis(financials: list[Dict[str, Any]]) -> KPIMetrics:
    if len(financials) >= 2:
        try:
            latest = float(financials[0].get("revenue", 0) or 0)
            prior = float(financials[1].get("revenue", 0) or 0)
            growth = ((latest - prior) / prior * 100) if prior else 0.0
        except (TypeError, ValueError):
            growth = 0.0
    else:
        growth = 0.0

    growth_score = min(max((growth + 20) / 2, 20), 95)
    overall_score = min(max(70 + growth * 0.3, 55), 95)
    risk_score = min(max(85 - abs(growth) * 0.5, 35), 92)
    innovation_score = 80.0

    return KPIMetrics(
        overallScore=round(overall_score, 1),
        growthScore=round(growth_score, 1),
        riskScore=round(risk_score, 1),
        innovationScore=innovation_score
    )


def _build_market_share(profile: Dict[str, Any]) -> List[MarketShareItem]:
    return [
        MarketShareItem(name=profile.get("companyName", "Company"), share=28.0, color="#2563EB"),
        MarketShareItem(name="Sector Leader", share=18.5, color="#F59E0B"),
        MarketShareItem(name="Key Rival", share=13.8, color="#111827")
    ]


def _build_competitors(symbol: str, profile: Dict[str, Any]) -> List[CompetitorData]:
    return [
        CompetitorData(
            name="Sector Peer A",
            ticker="PEER",
            marketCap="$0B",
            revenue="$0B",
            share=16.2,
            strengths=["Solid market penetration", "Strong balance sheet"],
            weaknesses=["Slower growth", "higher cost structure"],
            opportunities=["adjacent market expansion", "product bundling"],
            threats=["regulatory pressure", "intense pricing competition"]
        ),
        CompetitorData(
            name="Sector Peer B",
            ticker="RSTK",
            marketCap="$0B",
            revenue="$0B",
            share=12.3,
            strengths=["brand recognition", "robust distribution"],
            weaknesses=["lower innovation pace", "dependence on legacy offerings"],
            opportunities=["new service launches", "global expansion"],
            threats=["market saturation", "channel disruption"]
        )
    ]


@router.post("/analyze", response_model=CompanyData)
async def analyze_company(request: CompanyAnalyzeRequest):
    company_name = request.company.strip()
    if not company_name:
        raise HTTPException(status_code=400, detail="Company name is required")

    try:
        symbol = fmp_client.resolve_symbol(company_name)
        profile = fmp_client.fetch_company_profile(symbol)
        try:
            financials = fmp_client.fetch_financial_statements(symbol)
        except ValueError as exc:
            if "premium endpoint error" in str(exc).lower() or "premium query parameter" in str(exc).lower():
                financials = []
            else:
                raise
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Unable to fetch company data: {exc}")

    company_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, symbol))
    headquarters = _build_headquarters(profile.dict())
    financial_metrics = _build_financials(financials)
    kpis = _build_kpis(financials)

    return CompanyData(
        id=company_id,
        name=profile.companyName or company_name,
        ticker=profile.symbol,
        overview=profile.description or f"{profile.companyName} is a leading company in {profile.industry}.",
        industry=profile.industry or profile.sector or "Unknown",
        founded=profile.ipoDate if getattr(profile, "ipoDate", None) else "N/A",
        employees=profile.fullTimeEmployees or "N/A",
        headquarters=headquarters,
        businessModel=f"A leading provider in {profile.sector} and {profile.industry}, with diversified revenue streams across enterprise and consumer products.",
        revenueStreams=[profile.sector or "Corporate Services", profile.industry or "Technology", "Subscription Services"],
        kpis=kpis,
        financials=financial_metrics,
        sentimentHistory=[
            SentimentDistribution(date="2024-06-01", positive=0.60, neutral=0.28, negative=0.12),
            SentimentDistribution(date="2024-05-01", positive=0.57, neutral=0.30, negative=0.13),
            SentimentDistribution(date="2024-04-01", positive=0.55, neutral=0.32, negative=0.13)
        ],
        marketShare=_build_market_share(profile.dict()),
        leadership=[
            LeadershipMember(name=profile.ceo or "Executive Leader", role="CEO", bio=f"CEO of {profile.companyName}.", avatar=f"https://ui-avatars.com/api/?name={profile.ceo.replace(' ', '+') if profile.ceo else 'Leader'}"),
            LeadershipMember(name="CFO", role="CFO", bio="Financial officer overseeing capital strategy.", avatar="https://ui-avatars.com/api/?name=CFO"),
            LeadershipMember(name="CTO", role="CTO", bio="Technology executive driving product innovation.", avatar="https://ui-avatars.com/api/?name=CTO")
        ],
        products=[
            ProductItem(name="Platform Solutions", description=f"Core offerings in {profile.industry} and {profile.sector}.", segment="Platform"),
            ProductItem(name="Enterprise Services", description="Bespoke enterprise solutions and subscription products.", segment="Services"),
            ProductItem(name="Growth Products", description="Next-gen products designed for scalable revenue expansion.", segment="Growth")
        ],
        competitors=_build_competitors(symbol, profile.dict())
    )
