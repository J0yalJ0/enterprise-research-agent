import time
from typing import Any, Dict, Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from .company_api import CompanyProfile
from app.config import settings


class FMPClient:
    DEFAULT_COMPANY_MAP = {
        "tesla": "TSLA",
        "microsoft": "MSFT",
        "nvidia": "NVDA",
        "apple": "AAPL",
        "meta": "META",
        "facebook": "META",
        "amazon": "AMZN",
        "google": "GOOGL",
        "alphabet": "GOOGL"
    }

    def __init__(self):
        self.api_key = settings.fmp_api_key
        self.base_url = "https://financialmodelingprep.com/stable"
        self.timeout = settings.fmp_timeout_seconds
        self.session = requests.Session()
        retries = Retry(
            total=settings.fmp_max_retries,
            backoff_factor=settings.fmp_retry_backoff_seconds,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"],
            raise_on_status=False,
        )
        self.session.mount("https://", HTTPAdapter(max_retries=retries))

    def _is_premium_error(self, status_code: int, text: str) -> bool:
        if status_code == 402:
            return True
        if status_code == 403 and "Legacy Endpoint" in text:
            return True
        if "Premium Query Parameter" in text:
            return True
        return False

    def _get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        if not self.api_key:
            raise ValueError("FMP_API_KEY is not configured")

        url = f"{self.base_url}/{path}"
        request_params = {"apikey": self.api_key}
        if params:
            request_params.update(params)

        response = self.session.get(url, params=request_params, timeout=self.timeout)

        if response.status_code >= 400:
            text = response.text or ""
            if self._is_premium_error(response.status_code, text):
                raise ValueError(
                    f"FMP premium endpoint error ({response.status_code}): {text.strip()}"
                )
            raise ValueError(f"FMP request failed ({response.status_code}): {text}")

        return response.json()

    def _rank_search_result(self, result: Dict[str, Any], normalized: str) -> int:
        name = result.get("name", "").strip().lower()
        symbol = result.get("symbol", "").strip().upper()
        exchange = result.get("exchange", "").upper()
        currency = result.get("currency", "").upper()

        score = 0
        if name == normalized or symbol.lower() == normalized:
            score += 200
        if name.startswith(normalized):
            score += 75
        if normalized in name:
            score += 40
        if normalized in symbol.lower():
            score += 30
        if "motors" in name:
            score += 25
        if exchange in {"NSE", "BSE"}:
            score += 20
        if exchange in {"NASDAQ", "NYSE", "LSE"}:
            score += 10
        if currency == "INR":
            score += 5
        return score

    def resolve_symbol(self, company_name: str) -> str:
        normalized = company_name.strip().lower()
        if normalized in self.DEFAULT_COMPANY_MAP:
            return self.DEFAULT_COMPANY_MAP[normalized]

        search_payload = self._get("search-name", {"query": company_name, "limit": 20})
        if not isinstance(search_payload, list) or len(search_payload) == 0:
            raise ValueError(f"Unable to resolve company symbol for '{company_name}'")

        exact_match = next(
            (item for item in search_payload if item.get("name", "").strip().lower() == normalized or item.get("symbol", "").strip().upper() == normalized.upper()),
            None,
        )
        if exact_match:
            return exact_match.get("symbol", "")

        ranked = sorted(search_payload, key=lambda item: self._rank_search_result(item, normalized), reverse=True)
        return ranked[0].get("symbol", "")

    def fetch_company_profile(self, symbol: str) -> CompanyProfile:
        payload = self._get("profile", {"symbol": symbol})
        if not isinstance(payload, list) or len(payload) == 0:
            raise ValueError(f"No profile data found for symbol: {symbol}")

        profile = payload[0]
        return CompanyProfile(
            symbol=profile.get("symbol", ""),
            companyName=profile.get("companyName", ""),
            industry=profile.get("industry", ""),
            sector=profile.get("sector", ""),
            fullTimeEmployees=str(profile.get("fullTimeEmployees", "")),
            ceo=profile.get("ceo", ""),
            website=profile.get("website", ""),
            description=profile.get("description", ""),
            image=profile.get("image", ""),
            city=profile.get("city", ""),
            state=profile.get("state", ""),
            country=profile.get("country", ""),
            address=profile.get("address", ""),
            mktCap=str(profile.get("mktCap", "")),
            ipoDate=profile.get("ipoDate", ""),
            beta=profile.get("beta"),
            price=profile.get("price"),
            volAvg=profile.get("volAvg"),
            lastDiv=profile.get("lastDiv"),
            range=profile.get("range"),
        )

    def fetch_financial_statements(self, symbol: str) -> Dict[str, Any]:
        payload = self._get("income-statement", {"symbol": symbol, "limit": 5})
        if not isinstance(payload, list) or len(payload) == 0:
            raise ValueError(f"No financial statements found for symbol: {symbol}")
        return payload


fmp_client = FMPClient()
