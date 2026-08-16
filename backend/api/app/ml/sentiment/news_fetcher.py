from datetime import datetime
from typing import Any

import yfinance as yf


class NewsFetcher:
    """
    Fetch recent and relevant financial news for a stock.

    Uses Yahoo Finance through yfinance and filters out
    unrelated market-wide articles.
    """

    # ------------------------------------------------------
    # Company aliases
    # ------------------------------------------------------

    COMPANY_KEYWORDS = {
        "AAPL": [
            "apple",
            "iphone",
            "ipad",
            "macbook",
            "mac",
            "ios",
            "tim cook",
            "app store",
            "airpods",
            "apple watch",
        ],
        "MSFT": [
            "microsoft",
            "windows",
            "azure",
            "office",
            "copilot",
            "xbox",
            "satya nadella",
            "linkedin",
        ],
        "GOOGL": [
            "google",
            "alphabet",
            "youtube",
            "android",
            "gemini",
            "google cloud",
            "sundar pichai",
        ],
        "AMZN": [
            "amazon",
            "aws",
            "prime",
            "alexa",
            "andy jassy",
            "amazon web services",
        ],
        "META": [
            "meta",
            "facebook",
            "instagram",
            "whatsapp",
            "threads",
            "zuckerberg",
        ],
        "NVDA": [
            "nvidia",
            "nvda",
            "geforce",
            "cuda",
            "blackwell",
            "jensen huang",
        ],
        "AMD": [
            "amd",
            "advanced micro devices",
            "ryzen",
            "radeon",
            "epyc",
            "lisa su",
        ],
        "TSLA": [
            "tesla",
            "tsla",
            "elon musk",
            "model 3",
            "model y",
            "cybertruck",
            "full self driving",
        ],
        "NFLX": [
            "netflix",
            "streaming",
            "ted sarandos",
        ],
        "JPM": [
            "jpmorgan",
            "jp morgan",
            "jpm",
            "jamie dimon",
        ],
        "BAC": [
            "bank of america",
            "bofa",
            "bankofamerica",
            "brian moynihan",
        ],
        "GS": [
            "goldman sachs",
            "goldman",
            "gs",
        ],
        "V": [
            "visa",
            "visa inc",
        ],
        "MA": [
            "mastercard",
            "master card",
        ],
        "UNH": [
            "unitedhealth",
            "united health",
            "unh",
        ],
        "XOM": [
            "exxon",
            "exxonmobil",
            "exxon mobil",
        ],
        "CVX": [
            "chevron",
        ],
        "PEP": [
            "pepsi",
            "pepsico",
        ],
        "KO": [
            "coca-cola",
            "coca cola",
            "coke",
        ],
        "MCD": [
            "mcdonald",
            "mcdonald's",
        ],
    }

    # ------------------------------------------------------
    # Fetch news
    # ------------------------------------------------------

    def fetch(
        self,
        symbol: str,
        limit: int = 10,
    ) -> list[dict[str, Any]]:

        symbol = symbol.upper().strip()

        if not symbol:
            raise ValueError(
                "Stock symbol cannot be empty."
            )

        if limit <= 0:
            raise ValueError(
                "Limit must be greater than 0."
            )

        ticker = yf.Ticker(symbol)

        try:
            news = ticker.news

        except Exception as exc:

            print(
                f"Failed to fetch news for "
                f"{symbol}: {exc}"
            )

            return []

        if not news:
            return []

        # --------------------------------------------------
        # Get company-specific keywords
        # --------------------------------------------------

        keywords = self.COMPANY_KEYWORDS.get(
            symbol,
            [symbol.lower()],
        )

        relevant_articles = []

        # --------------------------------------------------
        # Process Yahoo Finance articles
        # --------------------------------------------------

        for item in news:

            content = item.get(
                "content",
                {},
            )

            headline = (
                content.get("title")
                or item.get("title")
            )

            if not headline:
                continue

            # --------------------------------------------------
            # Relevance filtering
            # --------------------------------------------------

            text = headline.lower()

            is_relevant = any(
                keyword in text
                for keyword in keywords
            )

            if not is_relevant:
                continue

            # --------------------------------------------------
            # Publisher
            # --------------------------------------------------

            provider = content.get(
                "provider",
                {},
            )

            publisher = provider.get(
                "displayName"
            )

            # --------------------------------------------------
            # Publication time
            # --------------------------------------------------

            published_at = content.get(
                "pubDate"
            )

            if published_at:

                try:
                    published_at = (
                        datetime.fromisoformat(
                            published_at.replace(
                                "Z",
                                "+00:00",
                            )
                        )
                    )

                except (
                    ValueError,
                    TypeError,
                ):
                    published_at = None

            # --------------------------------------------------
            # Article URL
            # --------------------------------------------------

            canonical_url = content.get(
                "canonicalUrl",
                {},
            )

            if isinstance(canonical_url, dict):
                url = canonical_url.get("url")
            else:
                url = canonical_url

            # --------------------------------------------------
            # Store article
            # --------------------------------------------------

            relevant_articles.append(
                {
                    "symbol": symbol,
                    "headline": headline,
                    "publisher": publisher,
                    "published_at": published_at,
                    "url": url,
                }
            )

            # Stop once we have enough
            if len(relevant_articles) >= limit:
                break

        return relevant_articles