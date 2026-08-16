import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.models.transaction import TransactionType
from app.repositories.investment_repository import InvestmentRepository
from app.repositories.transaction_repository import TransactionRepository
from app.services.portfolio_service import PortfolioService
from app.services.transaction_service import TransactionService
import app.services.transaction_service as transaction_service_module


class StubTransaction:
    def __init__(
        self,
        investment_id: str,
        transaction_type: TransactionType,
        quantity: float,
        price_per_share: float,
        brokerage_fee: float,
        notes: str | None,
    ) -> None:
        self.id = "transaction-id"
        self.investment_id = investment_id
        self.transaction_type = transaction_type
        self.quantity = quantity
        self.price_per_share = price_per_share
        self.brokerage_fee = brokerage_fee
        self.notes = notes
        self.realized_profit = 0.0


def test_buy_transaction_updates_the_owned_holding(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    investment = SimpleNamespace(
        id="investment-id",
        portfolio_id="portfolio-id",
        quantity=2.0,
        average_buy_price=100.0,
        realized_profit=0.0,
    )

    monkeypatch.setattr(
        TransactionService,
        "_get_owned_investment",
        AsyncMock(return_value=investment),
    )
    monkeypatch.setattr(
        transaction_service_module,
        "Transaction",
        StubTransaction,
    )
    monkeypatch.setattr(
        TransactionRepository,
        "create",
        AsyncMock(side_effect=lambda transaction: transaction),
    )
    monkeypatch.setattr(InvestmentRepository, "update", AsyncMock())
    monkeypatch.setattr(
        PortfolioService,
        "recalculate_portfolio",
        AsyncMock(),
    )

    transaction = asyncio.run(
        TransactionService.create_transaction(
            "owner-id",
            "investment-id",
            TransactionType.BUY,
            3.0,
            120.0,
            0.0,
            "Additional purchase",
        )
    )

    assert transaction.transaction_type is TransactionType.BUY
    assert investment.quantity == 5.0
    assert investment.average_buy_price == 112.0
