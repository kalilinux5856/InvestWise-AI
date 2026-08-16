from transformers import pipeline


class SentimentAnalyzer:

    def __init__(self):
        self.classifier = pipeline(
            "sentiment-analysis",
            model="ProsusAI/finbert",
            tokenizer="ProsusAI/finbert",
            top_k=None,  # Replaces the deprecated return_all_scores=True
        )

    def analyze(self, headline: str) -> dict:
        # Unwrap the nested list structure returned when top_k=None
        results = self.classifier(headline)[0]

        scores = {
            item["label"].lower(): item["score"]
            for item in results
        }

        positive = scores.get("positive", 0.0)
        negative = scores.get("negative", 0.0)
        neutral = scores.get("neutral", 0.0)

        sentiment_score = positive - negative

        if sentiment_score > 0.05:
            sentiment = "positive"
        elif sentiment_score < -0.05:
            sentiment = "negative"
        else:
            sentiment = "neutral"

        return {
            "headline": headline,
            "positive": positive,
            "negative": negative,
            "neutral": neutral,
            "sentiment": sentiment,
            "score": sentiment_score,
        }