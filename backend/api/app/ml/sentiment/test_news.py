from app.ml.news_sentiment import NewsSentiment
from app.ml.sentiment.news_fetcher import NewsFetcher

def main():

    sentiment = NewsSentiment()

    result = sentiment.analyze_stock(
        "AAPL",
        limit=10,
    )

    print("\n" + "=" * 70)
    print("AAPL NEWS SENTIMENT")
    print("=" * 70)

    print(
        f"\nNews count: "
        f"{result['news_count']}"
    )

    print(
        f"Positive: "
        f"{result['positive']:.4f}"
    )

    print(
        f"Negative: "
        f"{result['negative']:.4f}"
    )

    print(
        f"Neutral: "
        f"{result['neutral']:.4f}"
    )

    print(
        f"Sentiment score: "
        f"{result['sentiment_score']:.4f}"
    )

    print(
        f"Sentiment: "
        f"{result['sentiment']}"
    )

    print("\nArticles:")

    for article in result["articles"]:

        print(
            f"\n[{article['sentiment']}] "
            f"{article['headline']}"
        )

        print(
            f"Score: "
            f"{article['sentiment_score']:.4f}"
        )


if __name__ == "__main__":
    main()