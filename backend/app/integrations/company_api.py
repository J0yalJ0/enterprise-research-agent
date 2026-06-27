from typing import Optional

from pydantic import BaseModel


class CompanyProfile(BaseModel):
    symbol: str
    companyName: str
    industry: str
    sector: str
    fullTimeEmployees: str
    ceo: str
    website: str
    description: str
    image: str
    city: str
    state: str
    country: str
    address: str
    mktCap: str
    beta: Optional[float] = None
    price: Optional[float] = None
    volAvg: Optional[int] = None
    lastDiv: Optional[float] = None
    range: Optional[str] = None
