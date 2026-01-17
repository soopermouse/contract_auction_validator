import httpx
from typing import Dict, Optional
import asyncio
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)


class GovernmentAPIService:
    def __init__(self):
        self.base_url = settings.GOVERNMENT_API_URL
        self.api_key = settings.GOVERNMENT_API_KEY
        self.client = httpx.AsyncClient(timeout=30.0)

    async def verify_company(self, company_id: str) -> Dict:
        """Verify company with government registry"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            } if self.api_key else {}

            # Mock response for development
            if not self.api_key or "localhost" in self.base_url:
                logger.info(f"Mock verification for company: {company_id}")
                return self._mock_verification(company_id)

            response = await self.client.get(
                f"{self.base_url}/companies/{company_id}/verify",
                headers=headers
            )

            if response.status_code == 200:
                data = response.json()
                return {
                    "status": "verified",
                    "details": data,
                    "reputation_score": self._calculate_reputation_score(data)
                }
            else:
                return {
                    "status": "rejected",
                    "details": {"error": "Company not found in registry"},
                    "reputation_score": 0
                }

        except Exception as e:
            logger.error(f"Government API error: {e}")
            return {
                "status": "error",
                "details": {"error": str(e)},
                "reputation_score": 0
            }

    def _mock_verification(self, company_id: str) -> Dict:
        """Mock verification for development"""
        import random

        # Generate mock company data
        mock_data = {
            "company_id": company_id,
            "company_name": f"Company {company_id}",
            "registration_date": "2018-06-15",
            "status": "active",
            "address": "123 Business St, City, Country",
            "years_in_business": random.randint(2, 25),
            "certifications": random.sample(["ISO9001", "ISO27001", "AWS Partner"], random.randint(0, 3)),
            "violations": [] if random.random() > 0.1 else ["Late filing 2022"],
            "financial_rating": random.choice(["A", "B", "C"])
        }

        return {
            "status": "verified",
            "details": mock_data,
            "reputation_score": self._calculate_reputation_score(mock_data)
        }

    def _calculate_reputation_score(self, company_data: Dict) -> float:
        """Calculate reputation score from company data"""
        score = 5.0

        if "years_in_business" in company_data:
            years = company_data["years_in_business"]
            if years > 20:
                score += 3
            elif years > 10:
                score += 2
            elif years > 5:
                score += 1

        if "certifications" in company_data:
            certs = company_data["certifications"]
            if isinstance(certs, list):
                score += min(len(certs) * 0.5, 2)

        if "violations" in company_data:
            violations = company_data["violations"]
            if isinstance(violations, list):
                score -= min(len(violations) * 1, 3)

        if "financial_rating" in company_data:
            rating = company_data["financial_rating"]
            if rating == "A":
                score += 2
            elif rating == "B":
                score += 1
            elif rating == "D":
                score -= 2

        return max(0, min(10, score))

    async def close(self):
        """Close HTTP client"""
        await self.client.aclose()