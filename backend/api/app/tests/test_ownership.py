import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.repositories.investment_repository import InvestmentRepository
from app.repositories.portfolio_repository import PortfolioRepository
from app.services.investment_service import InvestmentService


def test_investment_must_belong_to_the_current_user(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    investment = SimpleNamespace(portfolio_id="portfolio-id")
    portfolio = SimpleNamespace(user_id="other-user")
    monkeypatch.setattr(
        InvestmentRepository,
        "get_by_id",
        AsyncMock(return_value=investment),
    )
    monkeypatch.setattr(
        PortfolioRepository,
        "get_by_id",
        AsyncMock(return_value=portfolio),
    )

    with pytest.raises(ValueError, match="Investment not found"):
        asyncio.run(
            InvestmentService.get_owned_investment(
                "current-user",
                "investment-id",
            )
        )
