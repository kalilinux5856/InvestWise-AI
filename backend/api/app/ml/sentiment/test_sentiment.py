from app.ml.sentiment.analyzer import SentimentAnalyzer


def main():

    analyzer = SentimentAnalyzer()

    headlines = [
        "Apple reports record quarterly revenue",
        "Microsoft shares fall after weak earnings outlook",
        "NVIDIA announces strong growth in AI demand",
        "Markets remain unchanged amid cautious trading",
    ]

    for headline in headlines:

        result = analyzer.analyze(headline)

        print("\nHeadline:", headline)
        print("Positive:", round(result["positive"], 4))
        print("Negative:", round(result["negative"], 4))
        print("Neutral:", round(result["neutral"], 4))
        print("Sentiment:", result["sentiment"])
        print("Score:", round(result["score"], 4))


if __name__ == "__main__":
    main()