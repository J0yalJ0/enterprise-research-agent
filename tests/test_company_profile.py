import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "backend"))

from app.integrations.company_api import CompanyProfile


def test_company_profile_allows_null_price_and_range():
    profile = CompanyProfile(
        symbol="AAPL",
        companyName="Apple Inc",
        industry="Consumer Electronics",
        sector="Technology",
        fullTimeEmployees="164000",
        ceo="Tim Cook",
        website="https://www.apple.com",
        description="Apple designs consumer electronics",
        image="https://example.com/apple.png",
        city="Cupertino",
        state="CA",
        country="US",
        address="1 Apple Park Way",
        mktCap="2.8T",
        beta=1.25,
        price=None,
        volAvg=1000000,
        lastDiv=0.52,
        range=None,
    )

    assert profile.price is None
    assert profile.range is None
