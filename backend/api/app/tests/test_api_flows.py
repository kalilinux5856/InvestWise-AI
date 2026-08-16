from fastapi.testclient import TestClient

from app.main import app
from app.services.email_otp_service import EmailOTPService
from app.services.market_service import MarketService


OTP_CODE = "123456"


async def _send_test_otp(email: str, purpose: str = "verification") -> str:
    return EmailOTPService.hash_otp(OTP_CODE)


async def _test_quote(symbol: str) -> dict:
    return {
        "symbol": symbol,
        "company_name": f"{symbol} Incorporated",
        "current_price": 125.0,
        "previous_close": 120.0,
        "change": 5.0,
        "change_percent": 4.1667,
        "currency": "USD",
    }


def test_authenticated_portfolio_flow(monkeypatch) -> None:
    monkeypatch.setattr(
        EmailOTPService,
        "send_otp",
        staticmethod(_send_test_otp),
    )
    monkeypatch.setattr(
        MarketService,
        "get_quote",
        staticmethod(_test_quote),
    )

    with TestClient(app) as client:
        assert client.get("/health/").status_code == 200

        registration = {
            "full_name": "Flow Test Investor",
            "email": "flow-test@example.com",
            "phone_number": "+919876543210",
            "password": "initial-test-password",
        }
        assert client.post("/auth/register", json=registration).status_code == 201
        assert client.post(
            "/auth/verify-email",
            json={"email": registration["email"], "code": OTP_CODE},
        ).status_code == 200

        login = client.post(
            "/auth/login",
            json={"email": registration["email"], "password": registration["password"]},
        )
        assert login.status_code == 200
        ticket = login.json()["login_ticket"]
        assert client.post(
            "/auth/login/send-otp",
            json={"login_ticket": ticket},
        ).status_code == 200
        verified_login = client.post(
            "/auth/login/verify-otp",
            json={"login_ticket": ticket, "code": OTP_CODE},
        )
        assert verified_login.status_code == 200
        headers = {
            "Authorization": f"Bearer {verified_login.json()['access_token']}"
        }

        profile = client.get("/auth/me", headers=headers)
        assert profile.status_code == 200
        assert profile.json()["phone_number"] == registration["phone_number"]

        assert client.post(
            "/auth/change-password/send-otp", headers=headers
        ).status_code == 200
        assert client.post(
            "/auth/change-password",
            headers=headers,
            json={"code": OTP_CODE, "new_password": "updated-test-password"},
        ).status_code == 200

        assert client.post(
            "/auth/change-phone/send-otp", headers=headers
        ).status_code == 200
        assert client.post(
            "/auth/change-phone",
            headers=headers,
            json={"code": OTP_CODE, "phone_number": "+919876543211"},
        ).status_code == 200

        portfolio = client.post("/portfolio", headers=headers)
        assert portfolio.status_code == 201
        portfolio_id = portfolio.json()["id"]

        investment_payload = {
            "symbol": "AAPL",
            "company_name": "Apple Inc.",
            "quantity": 2,
            "average_buy_price": 100,
            "current_price": 125,
            "sector": "Technology",
        }
        investment = client.post(
            "/investments", headers=headers, json=investment_payload
        )
        assert investment.status_code == 201
        investment_id = investment.json()["id"]

        second_purchase = client.post(
            "/investments",
            headers=headers,
            json={**investment_payload, "quantity": 1, "average_buy_price": 110},
        )
        assert second_purchase.status_code == 201
        assert second_purchase.json()["quantity"] == 3

        transaction = client.post(
            f"/transactions/{investment_id}",
            headers=headers,
            json={
                "transaction_type": "BUY",
                "quantity": 1,
                "price_per_share": 120,
                "brokerage_fee": 0,
                "notes": "Test purchase",
            },
        )
        assert transaction.status_code == 201
        assert client.get(
            f"/transactions/{investment_id}", headers=headers
        ).status_code == 200

        sip = client.post(
            f"/sip/{investment_id}",
            headers=headers,
            json={
                "amount": 500,
                "frequency": "MONTHLY",
                "next_execution_date": "2026-09-01T00:00:00Z",
            },
        )
        assert sip.status_code == 201
        assert client.get(f"/sip/{investment_id}", headers=headers).status_code == 200

        watchlist = client.post(
            "/watchlist",
            headers=headers,
            json={
                "symbol": "MSFT",
                "company_name": "Microsoft Corporation",
                "target_price": 500,
                "alert_enabled": True,
            },
        )
        assert watchlist.status_code == 201
        assert client.get("/watchlist", headers=headers).status_code == 200

        analytics = client.get(f"/analytics/{portfolio_id}", headers=headers)
        assert analytics.status_code == 200
        assert analytics.json()["number_of_holdings"] == 1
