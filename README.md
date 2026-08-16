# InvestWise AI

InvestWise AI is a full-stack investment-tracking workspace with portfolio holdings, transaction history, SIP schedules, watchlists, market research, technical indicators, and structured ML-assisted stock analysis.

## Features

- Email-verified registration, password login with email OTP, and Google OAuth followed by email OTP.
- Profile, password, phone-number update, and logout controls. Phone numbers are profile data only; OTP is email-based.
- One portfolio per user with same-symbol holdings merged by weighted average cost.
- Transactions, SIP schedules, watchlist, market explorer, technical indicators, calculators, dashboard line chart, and structured AI analysis.
- MongoDB ownership checks for portfolio resources and input/output contract regression tests.

## Architecture

```text
React + Vite (frontend) ── /api proxy ── FastAPI + Beanie ── MongoDB
                                           ├── yfinance market data
                                           └── LSTM + FinBERT analysis
```

## Quick start

Requirements: Node.js 22+, Python 3.12+, and MongoDB 7+.

```bash
cp backend/api/.env.example backend/api/.env
cd backend/api
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

In a second terminal:

```bash
cd frontend
npm ci
npm run dev -- --host 127.0.0.1
```

Open `http://127.0.0.1:5173`.

## Environment

Copy `backend/api/.env.example` to `backend/api/.env`; never commit that file. Required values include a MongoDB URI, a unique `JWT_SECRET_KEY`, and SMTP credentials for email verification/OTP. Google login additionally needs `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, and the exact callback registered in Google Cloud Console:

```text
http://127.0.0.1:5173/api/auth/google/callback
```

For Docker Compose, use `http://localhost:5173/api/auth/google/callback` instead and register that as a separate Google callback URI.

## Docker Compose

```bash
cp backend/api/.env.example backend/api/.env
docker compose up --build
```

The web app is served at `http://localhost:5173`; the API health endpoint is `http://localhost:8000/health/`.

## Validation

```bash
cd frontend && npm run lint && npm run build
cd ../backend/api && PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider app/tests
```

## Model artifacts

The lightweight, versioned LSTM checkpoint (`backend/api/lstm_model.pth`), selected feature list, and scaler are committed so a clone can run inference. FinBERT is downloaded by the Transformers runtime on its first use; see [docs/MODEL_ARTIFACTS.md](docs/MODEL_ARTIFACTS.md).

## Known limitations

- SIPs are schedules only. They do not execute trades or send reminders.
- Market data is sourced from Yahoo Finance and can be delayed or unavailable.
- AI output is research assistance, not investment advice.
- The in-process rate limiter is appropriate for a single instance; use a shared Redis-backed limiter when horizontally scaling.
