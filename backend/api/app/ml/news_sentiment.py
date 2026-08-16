from statistics import mean

from app.ml.sentiment.model import FinBERTModel
from app.ml.sentiment.cache import SentimentCache
from app.ml.sentiment.news_fetcher import NewsFetcher


class NewsSentiment:
    """
    Complete news sentiment pipeline.

    Flow:

        Stock symbol
            ↓
        NewsFetcher
            ↓
        FinBERT
            ↓
        Article-level sentiment
            ↓
        Stock-level aggregation
    """

    def __init__(self):

        self.fetcher = NewsFetcher()

        self.model = FinBERTModel()

        self.cache = SentimentCache(
            ttl_seconds=900
        )

    # --------------------------------------------------
    # Analyze raw headlines
    # --------------------------------------------------

    def analyze_headlines(
        self,
        headlines: list[str],
    ) -> list[dict]:

        if not headlines:
            return []

        return self.model.predict(
            headlines
        )

    # --------------------------------------------------
    # Analyze stock news
    # --------------------------------------------------

    def analyze_stock(
        self,
        symbol: str,
        limit: int = 10,
    ) -> dict:

        symbol = symbol.upper().strip()

        cache_key = (
            f"sentiment:{symbol}"
        )

        cached = self.cache.get(
            cache_key
        )

        if cached is not None:
            return cached

        # --------------------------------------------------
        # Fetch news
        # --------------------------------------------------

        news = self.fetcher.fetch(
            symbol=symbol,
            limit=limit,
        )

        # --------------------------------------------------
        # No news
        # --------------------------------------------------

        if not news:

            result = {
                "symbol": symbol,
                "news_count": 0,
                "positive": 0.0,
                "negative": 0.0,
                "neutral": 1.0,
                "sentiment_score": 0.0,
                "sentiment": "neutral",
                "latest_news_time": None,
                "articles": [],
            }

            self.cache.set(
                cache_key,
                result,
            )

            return result

        # --------------------------------------------------
        # Extract headlines
        # --------------------------------------------------

        headlines = [
            article["headline"]
            for article in news
        ]

        # --------------------------------------------------
        # FinBERT inference
        # --------------------------------------------------

        sentiments = self.model.predict(
            headlines
        )

        # --------------------------------------------------
        # Attach sentiment to articles
        # --------------------------------------------------

        for article, sentiment in zip(
            news,
            sentiments,
        ):

            article.update(
                {
                    "positive": sentiment[
                        "positive"
                    ],
                    "negative": sentiment[
                        "negative"
                    ],
                    "neutral": sentiment[
                        "neutral"
                    ],
                    "sentiment": sentiment[
                        "sentiment"
                    ],
                    "sentiment_score": sentiment[
                        "sentiment_score"
                    ],
                }
            )

        # --------------------------------------------------
        # Aggregate probabilities
        # --------------------------------------------------

        positive = mean(
            article["positive"]
            for article in news
        )

        negative = mean(
            article["negative"]
            for article in news
        )

        neutral = mean(
            article["neutral"]
            for article in news
        )

        # --------------------------------------------------
        # Overall sentiment score
        # --------------------------------------------------

        sentiment_score = (
            positive - negative
        )

        if sentiment_score > 0.05:

            sentiment = "positive"

        elif sentiment_score < -0.05:

            sentiment = "negative"

        else:

            sentiment = "neutral"

        # --------------------------------------------------
        # Latest article timestamp
        # --------------------------------------------------

        published_dates = [
            article.get("published_at")
            for article in news
            if article.get("published_at")
            is not None
        ]

        latest_news_time = None

        if published_dates:

            latest_news_time = max(
                published_dates
            )

        # --------------------------------------------------
        # Final result
        # --------------------------------------------------

        result = {
            "symbol": symbol,
            "news_count": len(news),
            "positive": positive,
            "negative": negative,
            "neutral": neutral,
            "sentiment_score": sentiment_score,
            "sentiment": sentiment,
            "latest_news_time": latest_news_time,
            "articles": news,
        }

        # --------------------------------------------------
        # Cache
        # --------------------------------------------------

        self.cache.set(
            cache_key,
            result,
        )

        return result